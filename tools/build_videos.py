"""Writes videos/ep1/ … videos/ep5/ from videos/index.html.

Each episode page is the same player with that episode preselected, plus its own title, description,
canonical URL and link preview (og:image = that episode's thumbnail), so a shared link shows the right
episode on WhatsApp, LinkedIn and others. Edit videos/index.html only, then run:  python3 tools/build_videos.py
Runs in the deploy too."""
import html, os, re

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://hsrwsubmarine.de'
EPS = {
    1: ('How the Isurus simulator works', 'Every formula in our human-powered submarine simulator, animated: drag, flooded mass, propeller, pilot and the STT 2027 events.'),
    2: ('Three design decisions for Isurus', 'Propeller pitch, tail hub and rudder size for our human-powered submarine, tested in the simulator.'),
    3: ('Why the submarine wants to roll', 'The propeller twists the hull. How much stability does Isurus need to stay upright at full bollard pull?'),
    4: ('The bollard-pull tow point', 'Holding a pulling submarine still: the self-righting top hat, strength at 1 kN and the danger of a slack line.'),
    5: ('Steering and depth', 'Rudder, hydroplanes, hull lift and coupling: how a human-powered submarine turns and holds its depth.'),
    6: ('Weight and buoyancy of a flooded submarine', 'Archimedes, foam and where the forces act on Isurus.'),
    7: ('Added mass', 'Pushing the hull also pushes the water: how much extra mass Isurus carries.'),
    8: ('Viscous drag', 'Drag grows almost with speed squared: what it costs Isurus and the pilot.'),
    9: ('Propeller thrust', 'A propeller is a water pump: thrust, bollard pull and the pilot’s cadence.'),
    10: ('The five events', 'One course, five events: how Isurus is predicted to do at STT 2027.'),
    11: ('Race day is a measurement', 'Each event measures one of the numbers we had to guess.'),
}


def build():
    src = open(os.path.join(root, 'videos/index.html'), encoding='utf-8').read()
    for n, (title, desc) in EPS.items():
        t, d, url = html.escape(title + ' · Isurus series'), html.escape(desc), f'{SITE}/videos/ep{n}/'
        p = src
        p = re.sub(r'<title>.*?</title>', f'<title>{t} · HSRW Submarine Team</title>', p, count=1)
        p = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{d}">', p, count=1)
        p = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', p, count=1)
        p = re.sub(r'<meta property="og:type" content="[^"]*">', '<meta property="og:type" content="video.other">', p, count=1)
        p = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{t}">', p, count=1)
        p = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{d}">', p, count=1)
        p = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', p, count=1)
        p = re.sub(r'<meta property="og:image" content="[^"]*">',
                   f'<meta property="og:image" content="{SITE}/videos/ep{n}.webp">\n<meta property="og:video" content="{SITE}/videos/ep{n}.mp4">\n<meta property="og:video:type" content="video/mp4">', p, count=1)
        p = p.replace('<body data-ep="">', f'<body data-ep="{n}">', 1)
        # first paint: show this episode's poster before the script runs
        p = p.replace('poster="/videos/ep1.webp"><source id="src" src="/videos/ep1.mp4"', f'poster="/videos/ep{n}.webp"><source id="src" src="/videos/ep{n}.mp4"', 1)
        d_ = os.path.join(root, 'videos', f'ep{n}')
        os.makedirs(d_, exist_ok=True)
        open(os.path.join(d_, 'index.html'), 'w', encoding='utf-8').write(p)
    print(f'videos: {len(EPS)} episode pages built')


if __name__ == '__main__':
    build()
