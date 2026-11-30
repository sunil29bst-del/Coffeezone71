// Admin session: the cookie holds an HMAC of the admin password, so changing
// ADMIN_PASSWORD or SESSION_SECRET signs everyone out. Works in Node and Edge.
export const SESSION_COOKIE = "cz71_admin";

export function adminPassword(): string | null {
  if (process.env.ADMIN_PASSWORD) return process.env.ADMIN_PASSWORD;
  return process.env.NODE_ENV === "production" ? null : "coffeezone71";
}

export async function sessionToken(): Promise<string | null> {
  const pw = adminPassword();
  if (!pw) return null;
  const secret = process.env.SESSION_SECRET || "coffeezone71-dev-secret";
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey("raw", enc.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, enc.encode(`cz71-admin:${pw}`));
  return Array.from(new Uint8Array(sig), (b) => b.toString(16).padStart(2, "0")).join("");
}

export async function isValidSession(cookie: string | undefined) {
  const t = await sessionToken();
  if (!t || !cookie || cookie.length !== t.length) return false;
  let diff = 0;
  for (let i = 0; i < t.length; i++) diff |= t.charCodeAt(i) ^ cookie.charCodeAt(i);
  return diff === 0;
}
