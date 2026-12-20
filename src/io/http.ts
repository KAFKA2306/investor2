import { Database } from "bun:sqlite";
import { mkdirSync } from "node:fs";
import { dirname } from "node:path";

export function openHttpCache(path: string): Database {
	mkdirSync(dirname(path), { recursive: true });
	const db = new Database(path);
	db.run(
		"CREATE TABLE IF NOT EXISTS http_cache (key TEXT PRIMARY KEY, value TEXT NOT NULL, created_at INTEGER NOT NULL)",
	);
	return db;
}

export function readHttpCache(db: Database, key: string): string | undefined {
	return db.query<{ value: string }, [string]>(
		"SELECT value FROM http_cache WHERE key = ?",
	).get(key)?.value;
}

export function writeHttpCache(db: Database, key: string, value: string): number {
	const now = Date.now();
	db.run(
		"INSERT OR REPLACE INTO http_cache (key, value, created_at) VALUES (?, ?, ?)",
		[key, value, now],
	);
	return now;
}

export const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

export async function fetchWithCache(
	db: Database,
	url: string,
	options: RequestInit = {},
): Promise<unknown> {
	const cached = readHttpCache(db, url);
	if (cached !== undefined) return JSON.parse(cached);
	const response = await fetch(url, options);
	if (!response.ok) {
		if ([404, 400, 403].includes(response.status)) return null;
		throw new Error(`HTTP ${response.status}: ${url}`);
	}
	const data: unknown = await response.json();
	writeHttpCache(db, url, JSON.stringify(data));
	return data;
}
