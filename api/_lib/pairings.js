// Looks up a phone pairing by the hash of its token. Read-only: Flask is the only thing that changes pairings.
import { neon } from "@neondatabase/serverless";

/** @param {string} tokenHash @returns {Promise<{status: string, expires_at: number} | null>} */
export async function lookupPairing(tokenHash) {
  const sql = neon(process.env.DATABASE_URL ?? "");
  const rows = await sql`SELECT status, expires_at FROM pairings WHERE token_hash = ${tokenHash}`;
  return rows.length === 1 ? { status: rows[0].status, expires_at: Number(rows[0].expires_at) } : null;
}
