#!/usr/bin/env npx tsx
/**
 * JARVIS QuickBase "Proceed" workflow: parse URL, get table schema, get record if r= present.
 * Run from jarvis-mcp-server: npx tsx scripts/quickbase-proceed.ts <url>
 * Credentials: QUICKBASE_* from env, or from JARVIS_ROOT/.env (framework-first: same source as MCP server).
 */

import { readFileSync, existsSync } from "fs";
import { resolve, dirname } from "path";
import { fileURLToPath } from "url";
import { QuickBaseClient } from "../quickbase-client.js";

// Load QuickBase credentials from JARVIS Framework credential store (jarvis-credentials/credentials.env)
// Per JARVIS rules: framework-wide secrets live in JARVIS_ROOT/jarvis-credentials/credentials.env
function loadQuickBaseEnv(): void {
  const jarvisRoot =
    process.env.JARVIS_ROOT ||
    resolve(dirname(fileURLToPath(import.meta.url)), "../..");
  const credStore = resolve(jarvisRoot, "jarvis-credentials", "credentials.env");
  const fallbackEnv = resolve(jarvisRoot, ".env");
  for (const envPath of [credStore, fallbackEnv]) {
    if (!existsSync(envPath)) continue;
    const content = readFileSync(envPath, "utf8");
    for (const line of content.split("\n")) {
      const m = line.match(/^\s*(QUICKBASE_\w+)\s*=\s*(.*)\s*$/);
      if (m && process.env[m[1]] === undefined) {
        process.env[m[1]] = m[2].replace(/^["']|["']$/g, "").trim();
      }
    }
    break; // first found wins
  }
}
loadQuickBaseEnv();

const QB_URL =
  process.argv[2] ||
  "https://candescent.quickbase.com/nav/app/bfd7gf8wa/table/bfd7g2jar/action/dr?r=hky";

async function main() {
  console.log("JARVIS QuickBase Proceed Workflow\n");
  console.log("URL:", QB_URL);

  const parsed = QuickBaseClient.parseUrl(QB_URL);
  console.log("\n1. Parsed URL:", JSON.stringify(parsed, null, 2));

  if (!parsed.appId || !parsed.tableId) {
    console.log("Missing appId or tableId; stopping.");
    process.exit(1);
  }

  const client = new QuickBaseClient();
  const hasToken = !!(
    process.env.QUICKBASE_USER_TOKEN || process.env.QUICKBASE_APP_TOKEN
  );

  if (!hasToken) {
    console.log(
      "\n2. Schema/Record: Skipped (set QUICKBASE_USER_TOKEN or QUICKBASE_APP_TOKEN to fetch)."
    );
    process.exit(0);
  }

  const schemaResult = await client.getTableSchema(parsed.appId, parsed.tableId);
  if (!schemaResult.success) {
    console.log("\n2. Get table schema: Failed:", schemaResult.error);
  } else {
    const schema = schemaResult.schema as { name?: string; fields?: unknown[] };
    console.log(
      "\n2. Table schema:",
      schema?.name ?? parsed.tableId,
      "| fields:",
      Array.isArray(schema?.fields) ? schema.fields.length : 0
    );
    if (schema?.fields?.length) {
      console.log(
        "   Field IDs:",
        (schema.fields as { id: number }[])
          .slice(0, 15)
          .map((f) => f.id)
          .join(", ") + (schema.fields.length > 15 ? "..." : "")
      );
    }
  }

  if (parsed.recordId) {
    const recordResult = await client.getRecord(
      parsed.appId,
      parsed.tableId,
      parsed.recordId
    );
    if (!recordResult.success) {
      console.log("\n3. Get record (r=" + parsed.recordId + "): Failed:", recordResult.error);
    } else {
      console.log("\n3. Get record (r=" + parsed.recordId + "): Success");
      console.log("   Data keys:", Object.keys(recordResult.record || {}).join(", "));
    }
  } else {
    console.log("\n3. Get record: Skipped (no record ID in URL).");
  }

  console.log("\nDone.");
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
