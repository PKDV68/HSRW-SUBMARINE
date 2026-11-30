// Shared storage for the buoyancy & trim calculator at /trim.
// Each team code maps to its own private folder in a Netlify Blobs store,
// so the code works like a shared password: without it you can't list or change anything.
import { getStore } from "@netlify/blobs";

const ID = /^[A-Za-z0-9_-]{8,64}$/;
const MAX_BYTES = 500_000;

// The site is also served from the team domain on IONOS, which calls this function cross-origin.
const ORIGINS = ["https://hsrwsubmarine.de", "https://www.hsrwsubmarine.de"];
let cors = {};

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { "content-type": "application/json", "cache-control": "no-store", ...cors },
  });

async function folder(code) {
  const hash = await crypto.subtle.digest("SHA-256", new TextEncoder().encode("hsrw-trim:" + code));
  return [...new Uint8Array(hash)].map((b) => b.toString(16).padStart(2, "0")).join("").slice(0, 40);
}

export default async (req) => {
  const origin = req.headers.get("origin") || "";
  cors = ORIGINS.includes(origin)
    ? {
        "access-control-allow-origin": origin,
        "access-control-allow-methods": "GET, PUT, DELETE, OPTIONS",
        "access-control-allow-headers": "content-type, x-team-code",
        "access-control-max-age": "86400",
        vary: "Origin",
      }
    : {};
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });

  const code = req.headers.get("x-team-code") || "";
  if (code.length < 8 || code.length > 80) return json({ error: "Team code must be 8–80 characters" }, 401);

  const store = getStore({ name: "trim-configs", consistency: "strong" });
  const prefix = (await folder(code)) + "/";

  try {
    if (req.method === "GET") {
      const { blobs } = await store.list({ prefix });
      const rows = await Promise.all(blobs.map((b) => store.get(b.key, { type: "json", consistency: "strong" })));
      return json(rows.filter(Boolean));
    }

    if (req.method === "PUT") {
      const text = await req.text();
      if (text.length > MAX_BYTES) return json({ error: "Configuration too large" }, 413);
      let row;
      try { row = JSON.parse(text); } catch { return json({ error: "Invalid JSON" }, 400); }
      if (!row || typeof row !== "object" || !ID.test(String(row.id))) return json({ error: "Invalid id" }, 400);
      const clean = {
        id: row.id,
        name: String(row.name || "Untitled").slice(0, 120),
        data: row.data && typeof row.data === "object" ? row.data : {},
        updated_by: String(row.updated_by || "").slice(0, 40),
        updated_at: new Date().toISOString(),
      };
      await store.setJSON(prefix + clean.id, clean);
      return json({ ok: true, updated_at: clean.updated_at });
    }

    if (req.method === "DELETE") {
      const id = new URL(req.url).searchParams.get("id") || "";
      if (!ID.test(id)) return json({ error: "Invalid id" }, 400);
      await store.delete(prefix + id);
      return json({ ok: true });
    }

    return json({ error: "Method not allowed" }, 405);
  } catch (err) {
    return json({ error: "Storage error: " + (err && err.message ? err.message : "unknown") }, 500);
  }
};

export const config = { path: "/api/trim" };
