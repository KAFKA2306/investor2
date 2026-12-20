import { readFileSync } from "node:fs";
import yaml from "js-yaml";
import { ConfigSchema } from "../schemas";

export const config = ConfigSchema.parse(
	yaml.load(readFileSync("config/default.yaml", "utf-8")),
);
