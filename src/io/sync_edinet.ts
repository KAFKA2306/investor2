import type { DatabaseRegistry } from "../schemas";
import { fetchWithCache, readHttpCache, sleep, writeHttpCache } from "./http";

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
	for (const url of documentListUrls(365, apiKey)) {
		const cached = readHttpCache(db, url);
		if (cached === undefined) continue;
		const metadata = JSON.parse(cached);
		if (!metadata.results?.length) continue;
		for (const doc of metadata.results) {
			const xbrlUrl = `https://api.edinet-fsa.go.jp/api/v2/documents/${doc.docID}?type=1&Subscription-Key=${apiKey}`;
			if (db.query("SELECT key FROM http_cache WHERE key = ?").get(xbrlUrl)) continue;
			const response = await fetch(xbrlUrl);
			if (!response.ok) continue;
			const content = await response.text();
			writeHttpCache(db, xbrlUrl, JSON.stringify({ content }));
			await sleep(300);
		}
	}
}
