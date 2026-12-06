import type { DatabaseRegistry } from "../schemas";
import { fetchWithCache, sleep } from "./http";

function documentListUrls(days: number, apiKey: string | undefined): string[] {
	return Array.from({ length: days }, (_, offset) => {
		const date = new Date();
		date.setDate(date.getDate() - offset);
		return `https://api.edinet-fsa.go.jp/api/v2/documents.json?date=${date.toISOString().split("T")[0]}&type=2&Subscription-Key=${apiKey}`;
	});
}

export async function syncEdinet(dbs: DatabaseRegistry) {
	const db = dbs.fundamentalEdinet;
	for (const url of documentListUrls(1095, process.env.EDINET_API_KEY)) {
		await fetchWithCache(db, url);
		await sleep(50);
	}
}

export async function syncEdinetXbrl(dbs: DatabaseRegistry) {
	const apiKey = process.env.EDINET_API_KEY;
	const db = dbs.fundamentalEdinet;
	const documentList = db.query<{ value: string }, [string]>(
		"SELECT value FROM http_cache WHERE key = ?",
	);
	for (const url of documentListUrls(365, apiKey)) {
		const row = documentList.get(url);
		if (!row) continue;
		const metadata = JSON.parse(row.value);
		if (!metadata.results?.length) continue;
		for (const doc of metadata.results) {
			const xbrlUrl = `https://api.edinet-fsa.go.jp/api/v2/documents/${doc.docID}?type=1&Subscription-Key=${apiKey}`;
			const existing = db
				.query("SELECT key FROM http_cache WHERE key = ?")
				.get(xbrlUrl);
			if (existing) continue;
			const response = await fetch(xbrlUrl);
			if (!response.ok) continue;
			const content = await response.text();
			db.run(
				"INSERT OR REPLACE INTO http_cache (key, value, created_at) VALUES (?, ?, ?)",
				[xbrlUrl, JSON.stringify({ content }), Date.now()],
			);
			await sleep(300);
		}
	}
}
