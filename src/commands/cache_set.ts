import { cachePaths } from "../io/cache_paths";
import { openHttpCache, writeHttpCache } from "../io/http";
import { config } from "../shared/config";

const key = Bun.argv[2];
const value = Bun.argv[3];
const ttlArg = Bun.argv[4];

if (!key || !value) {
  console.error("Usage: cache_set.ts KEY VALUE [TTL]");
  process.exit(1);
}

const ttl = ttlArg ? Number.parseInt(ttlArg, 10) : undefined;

const db = openHttpCache(cachePaths(config.paths.cache).marketsJquants);

const now = writeHttpCache(db, key, value);

const output: Record<string, unknown> = {
  key,
  stored_at: new Date(now).toISOString(),
};
if (ttl !== undefined) {
  output.ttl = ttl;
}

console.log(JSON.stringify(output));
