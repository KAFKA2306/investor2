import { readFileSync } from "node:fs";
import yaml from "js-yaml";
import { cachePaths } from "../io/cache_paths";
import { openHttpCache } from "../io/http";
import { ConfigSchema } from "../shared/schema";

const config = ConfigSchema.parse(
  yaml.load(readFileSync("config/default.yaml", "utf-8")),
);

const key = Bun.argv[2];
if (!key) {
  console.error("Usage: cache_get.ts KEY");
  process.exit(1);
}

const db = openHttpCache(cachePaths(config.paths.cache).marketsJquants);

const row = db.query("SELECT value FROM http_cache WHERE key = ?").get(key) as
  | { value: string }
  | undefined;

if (!row) {
  console.log(JSON.stringify({ error: `Key not found: ${key}` }));
  process.exit(1);
}

console.log(row.value);
