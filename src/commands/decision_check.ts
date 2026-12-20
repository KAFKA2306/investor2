import { readFileSync } from "node:fs";
import { evaluateEntryEligibility } from "../decision/decision_snapshot";

const path = Bun.argv[2];

if (!path) {
  console.error("usage: bun src/commands/decision_check.ts <snapshot.json>");
  process.exit(1);
}

try {
  const result = evaluateEntryEligibility(
    JSON.parse(readFileSync(path, "utf8")),
  );
  console.log(JSON.stringify(result, null, 2));

  if (
    (result.proposed_action === "buy" || result.proposed_action === "add") &&
    !result.eligible_for_human_review
  ) {
    process.exitCode = 2;
  }
} catch (error) {
  console.error(error instanceof Error ? error.message : String(error));
  process.exitCode = 1;
}
