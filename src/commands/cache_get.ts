import { cachePaths } from "../io/cache_paths";
import { openHttpCache, readHttpCache } from "../io/http";
import { config } from "../shared/config";

const key = Bun.argv[2];
if (!key) {
  console.error("Usage: cache_get.ts KEY");
  process.exit(1);
}

const db = openHttpCache(cachePaths(config.paths.cache).marketsJquants);

const value = readHttpCache(db, key);
if (value === undefined) {
  console.log(JSON.stringify({ error: `Key not found: ${key}` }));
  process.exit(1);
}

console.log(value);
