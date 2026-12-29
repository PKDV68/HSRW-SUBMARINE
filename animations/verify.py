"""Independent check of the numbers in the videos. build.py runs it before rendering and stops if something disagrees.

Nothing here uses sim/engine.js: the formulas are written again from the textbook, with other numerical methods where possible
(Lamb's integrals instead of the closed form, an adaptive ODE solver instead of RK4). It also checks a few physical rules that
a copied formula would not catch, e.g. that a turn uses the forward (surge) mass."""
import json
import sys
from math import asin, degrees, exp, log10, pi, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

H = Path(__file__).resolve().parent
J = {n: json.load(open(H / f"{n}.json")) for n in ("data", "data2", "data5", "data7", "data8", "data9", "data11", "data12", "ledger6")}
P, C, R = J["data"]["p"], J["data"]["c"], J["data"]["r"]
bad, n_ok = [], 0


def check(name, mine, theirs, tol=0.004):
    global n_ok
    if abs(mine - theirs) <= tol * max(abs(mine), 1e-9):
        n_ok += 1
    else:
        bad.append(f"  {name}: independent {mine:.5g}, videos {theirs:.5g}")


# water and geometry
T = P["T"]
rho = 999.974950 * (1 - (T - 3.983035) ** 2 * (T + 301.797) / (522528.9 * (T + 69.34881)))
nu = 2.414e-5 * 10 ** (247.8 / (T + 133.15)) / rho
a, b = P["L"] / 2, sqrt(P["W"] * P["H"]) / 2
V = 4 / 3 * pi * a * b * b
S = 4 * pi * quad(lambda x: b * sqrt(1 - (x / a) ** 2) * sqrt(1 + (b * x / a ** 2) ** 2 / (1 - (x / a) ** 2)), 0, a)[0]


def lamb(q, *ax):   # added-mass coefficient of an ellipsoid along the semi-axis q
    al = np.prod(ax) * quad(lambda s: 1 / ((q * q + s) * sqrt(np.prod([x * x + s for x in ax]))), 0, np.inf)[0]
    return al / (2 - al)


k1, k2 = lamb(a, a, b, b), lamb(b, a, b, b)
check("water density", rho, C["rho"]); check("wetted area", S, C["Sw"]); check("hull volume", V, C["Venv"])
check("k1", k1, C["k1"]); check("k2", k2, C["k2"])
for q, m in zip((P["L"], P["W"], P["H"]), J["data7"]["ell"]["m"]):
    check(f"ellipsoid added mass, axis {q}", lamb(q / 2, a, P["W"] / 2, P["H"] / 2) * rho * V, m)

# masses, and the rule that a turn uses the forward mass
flood = P["entrain"] * (rho * V - P["mDry"])
m_fwd, m_side = P["mDry"] + flood + k1 * rho * V, P["mDry"] + flood + k2 * rho * V
check("forward mass", m_fwd, C["mLong"]); check("sideways mass", m_side, C["mLat"])
check("mass in a turn = forward mass", m_fwd, C["mTurn"])
A = 2 * P["finSpan"] / P["finChord"]
slope = 2 * pi * A / (2 + sqrt(A * A + 4))
CL = min(P["finClMax"], slope * P["finDelta"] * pi / 180)
Sf = P["finSpan"] * P["finChord"]
Rmin = 2 * m_fwd / (rho * P["turnGain"] * P["nRud"] * Sf * CL)
check("tightest turn", Rmin, C["Rmin"]); check("tightest turn, no hull help", Rmin * P["turnGain"], J["data"]["g1"]["Rmin"])
amp = P["poleClear"] + P["W"] / 2
check("turn the slalom needs", (P["poleGap"] / pi) ** 2 / amp, R["Rreq"])

# drag, propeller, pilot
cf = lambda Re: 0.075 / (log10(Re) - 2) ** 2
d = 2 * b / P["L"]
form = 1 + 1.5 * d ** 1.5 + 7 * d ** 3
Af = pi / 4 * P["W"] * P["H"]


def drag(v):
    q = 0.5 * rho * v * v
    return q * (S * cf(v * P["L"] / nu) * form + 2 * P["nFin"] * Sf * cf(v * P["finChord"] / nu) * (1 + 2 * P["finTc"] + 60 * P["finTc"] ** 4)
                + P["holes"] * pi / 4 * P["holeD"] ** 2 * P["holeCd"] + 0.0045 + P["dCd"] * Af)


def meet(power, v):  # cadence where the pilot's power equals what the propeller absorbs
    def prop(c):
        n = P["gear"] * c
        j = v * (1 - P["wake"]) / (n * P["Dp"])
        return n, C["KT0"] * (1 - j / C["J0T"]) * rho * n ** 2 * P["Dp"] ** 4, C["KQ0"] * (1 - j / (1.12 * C["J0T"])) * rho * n ** 2 * P["Dp"] ** 5
    x = lambda c: c / (2 * P["cad"] / 60)
    f = lambda c: P["etaD"] * power * 4 * x(c) * (1 - x(c)) - 2 * pi * prop(c)[0] * prop(c)[2]
    cs = np.linspace(2 * P["cad"] / 60 * 0.9995, 0.05, 500)
    i = next(i for i, c in enumerate(cs) if f(c) > 0)
    c = brentq(f, cs[i], cs[i - 1])
    return (c, *prop(c))


net = lambda pw, v: (1 - P["thrDed"]) * meet(pw, v)[2]
v = brentq(lambda v: net(P["Psus"], v) - drag(v), 0.5, 3)
c, n, Tg, Q = meet(P["Psus"], v)
c0, n0, T0, Q0 = meet(P["Ppeak"], 0)
check("cruise speed", v, R["vSus"]); check("cruise drag", drag(v), R["drag"]["total"]); check("cruise cadence", c * 60, R["op"]["cr"] * 60)
check("bollard pull, net", (1 - P["thrDed"]) * T0, R["boll"]); check("bollard pull, gross", T0, J["data9"]["boll"]["Tgross"])
disk = pi * P["Dp"] ** 2 / 4
check("figure of merit", T0 ** 1.5 / sqrt(2 * rho * disk) / (2 * pi * n0 * Q0), J["data9"]["boll"]["FM"])
check("ideal efficiency", 2 / (1 + sqrt(1 + Tg / (0.5 * rho * (v * (1 - P["wake"])) ** 2 * disk))), J["data9"]["cruise"]["etaIdeal"])
pw = lambda t: P["Psus"] + (P["Ppeak"] - P["Psus"]) * exp(-t / P["tau"])
sol = solve_ivp(lambda t, y: [y[1], (net(pw(t), max(y[1], 0)) - (drag(y[1]) if y[1] > 1e-3 else 0)) / m_fwd], (0, 90), [0, 0], rtol=1e-6, events=lambda t, y: y[0] - P["accDist"])
check("50 m time", sol.t_events[0][0], R["acc"])

# roll, rudders and the Munk moment
RL, led = J["data2"]["roll"], J["ledger6"]["ledger"]
check("propeller torque, cruise", Q, RL["Qcruise"]); check("propeller torque, bollard", Q0, RL["Qboll"])
check("heel at cruise", degrees(asin(Q / (P["mDry"] * 9.81 * led["bg_full"] / 1000))), J["data5"]["phi"])
q = 0.5 * rho * v * v
lift = q * P["nRud"] * Sf * CL
check("rudder lift", lift, J["data5"]["Lr"])
check("vertical part of the rudder force", lift * Q / (P["mDry"] * 9.81 * led["bg_full"] / 1000), J["data5"]["Fv"])
check("Munk moment", q * 2 * V * (k2 - k1), J["data5"]["munk"])

# ---- parts added with the eight-episode series (data12.json)
X, led6, G = J["data12"], J["ledger6"], 9.81
# parts table: total, and the centre of gravity of the mass-properties document (148.9 cm, +2.40 kg)
pm, pv = sum(p[2] for p in led6["parts"]), sum(p[1] for p in led6["parts"])
check("parts table, net in water", pm - 0.998 * pv, led6["fusion_total"]); check("parts table, G from the nose", sum(p[2] * p[3] for p in led6["parts"]) / pm, 148.9, 0.001)
check("number of parts", len(led6["parts"]), led6["n_parts"])


def lamb_rot(A1, B1, C1):   # rotation in the plane of A1 and B1, from Lamb's integrals of a general ellipsoid
    al = lambda q: A1 * B1 * C1 * quad(lambda s: 1 / ((q * q + s) * sqrt((A1 * A1 + s) * (B1 * B1 + s) * (C1 * C1 + s))), 0, np.inf)[0]
    d_, s_, x = A1 ** 2 - B1 ** 2, A1 ** 2 + B1 ** 2, al(B1) - al(A1)
    return d_ ** 2 * x / ((2 * d_ - s_ * x) * s_)


ro = X["rot"]
check("k' rotation", lamb_rot(a, b, b), ro["k"]); check("k' curve at b/a = 0.5", lamb_rot(1, .5, .5), np.interp(.5, *zip(*ro["curve"])))
check("inertia of the water outside", lamb_rot(a, b, b) * rho * V / 5 * (a * a + b * b), ro["Iw"])
xr = 0.45 * P["L"]
sol = solve_ivp(lambda t, y: [y[1], lift * xr / (ro["Ib"] + ro["Iw"])], (0, 5), [0, 0], max_step=0.01, events=lambda t, y: y[0] - 10 * pi / 180)
check("first 10 degrees", sol.t_events[0][0], ro["t10"])
# blade formula, integrated numerically along the blade
bl = X["blade"]
for nm, T_, n_, u_ in (("cruise", Tg, n, v * (1 - P["wake"])), ("bollard", T0, n0, 0.0)):
    k = "cruise" if nm == "cruise" else "boll"
    per = quad(lambda r: 0.5 * (u_ ** 2 + (2 * pi * n_ * r) ** 2), 0, P["Dp"] / 2)[0] / (P["Dp"] / 2)
    check(f"blade lift coefficient, {nm}", T_ / (rho * per * 0.5 * disk), bl[k]["CL"])
# hydroplanes against weight and buoyancy
pl, mb = X["plane"], P["mDry"] * G * led["bg_full"] / 1000
Lp = q * 2 * Sf * slope * pi / 180
check("tilt per degree of plane", degrees(asin(Lp * xr / mb)), pl["pitch1"]); check("largest plane angle that balances", mb / (Lp * xr), pl["dMax"])
check("tilt from 1 kg half a metre off", degrees(brentq(lambda t: 0.5 * np.cos(t) - P["mDry"] * led["bg_full"] / 1000 * np.sin(t), 0, 1.5)), pl["tilt"])
# hull lift and moment: ideal cross-flow integrated from the nose to 90.5 % of the length (NACA RM A51C14)
hl, xe = X["lift"], a * (2 * (0.378 + 0.527) - 1)
dS = lambda x: -2 * pi * b * b * x / a ** 2
check("hull lift per rad", 2 * q * (k2 - k1) * quad(dS, -a, xe)[0], hl["Lh"])
check("hull moment with separation", -2 * q * (k2 - k1) * quad(lambda x: x * dS(x), -a, xe)[0], hl["Mreal"])
check("hull moment, ideal", -2 * q * (k2 - k1) * quad(lambda x: x * dS(x), -a, a)[0], hl["munk"])
ks = [lamb(s_ / 2, a, P["W"] / 2, P["H"] / 2) for s_ in (P["L"], P["W"], P["H"])]
check("wide side against narrow side", (ks[2] - ks[0]) / (ks[1] - ks[0]), hl["flatRatio"])
an = 2 * hl["spanNeutral"] / P["finChord"]
check("fin span that holds the course", q * 2 * hl["spanNeutral"] * P["finChord"] * 2 * pi * an / (2 + sqrt(an * an + 4)) * xr, hl["Mreal"])
check("sinking with 1 kg too much", 0.5 * G / (P["mDry"] + flood + ks[2] * rho * V) * 100, X["sink"]["z10"])

# bonus 11 only works if the table of guesses is a staircase: zeros above the diagonal
g = J["data11"]["guess"]
for i, ev in enumerate(("boll", "t200", "t50", "R")):
    for k in ("prop", "dCd", "f", "gain")[i + 1:]:
        if g[k]["swing"][ev] >= 1.0:
            bad.append(f"  staircase broken: {k} moves {ev} by {g[k]['swing'][ev]:.1f} %")
        else:
            n_ok += 1

if bad:
    print("verify.py: these numbers do not agree, fix them before rendering:\n" + "\n".join(bad))
    sys.exit(1)
print(f"verify.py: {n_ok} independent checks agree with the simulator")
