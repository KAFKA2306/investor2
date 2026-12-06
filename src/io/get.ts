import { readFileSync } from "node:fs";
import yaml from "js-yaml";
import { ConfigSchema, type DatabaseRegistry } from "../schemas";
import { cachePaths } from "./cache_paths";
import { openHttpCache } from "./http";
import { syncEdinet, syncEdinetXbrl } from "./sync_edinet";
import { syncJquants } from "./sync_jquants";
import { syncMacro } from "./sync_macro";
import { syncPolymarket } from "./sync_polymarket";

const config = ConfigSchema.parse(
  yaml.load(readFileSync("config/default.yaml", "utf-8")),
);

const paths = cachePaths(config.paths.cache);
const dbs: DatabaseRegistry = {
  marketsPolymarket: openHttpCache(paths.marketsPolymarket),
  marketsJquants: openHttpCache(paths.marketsJquants),
  marketsYahoo: openHttpCache(paths.marketsYahoo),
  fundamentalJquants: openHttpCache(paths.fundamentalJquants),
  fundamentalEdinet: openHttpCache(paths.fundamentalEdinet),
  macroEstat: openHttpCache(paths.macroEstat),
  macroFred: openHttpCache(paths.macroFred),
};

async function main() {
  const mode = process.env.GET_MODE || "all";
  if (mode === "edinet") {
    await syncEdinet(dbs);
    await syncEdinetXbrl(dbs);
    return;
  }
  if (mode === "jquants") {
    await syncJquants("markets", dbs, config);
    await syncJquants("fundamental", dbs, config);
    return;
  }
  await Promise.all([
    syncPolymarket(dbs),
    syncMacro(dbs),
    syncJquants("markets", dbs, config),
    syncJquants("fundamental", dbs, config),
    syncEdinet(dbs),
  ]);
  if (mode !== "skip-xbrl") await syncEdinetXbrl(dbs);
}

main();
