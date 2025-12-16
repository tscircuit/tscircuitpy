import { writeFileSync } from "fs";
import path from "path";
import { zodToJsonSchema } from "zod-to-json-schema";
import * as props from "@tscircuit/props";
import type { ZodTypeAny } from "zod";

function isZodSchema(value: unknown): value is ZodTypeAny {
  return typeof value === "object" && value !== null && "safeParse" in value;
}

const components = Object.entries(props)
  .filter(([key, value]) => key.endsWith("Props") && isZodSchema(value))
  .map(([key, schema]) => {
    const tag = key.replace(/Props$/, "");
    return {
      tag,
      exportName: key,
      // @ts-expect-error props exports are valid Zod schemas but are typed loosely.
      schema: zodToJsonSchema(schema as unknown as ZodTypeAny, key),
    };
  });

const output = {
  generatedAt: new Date().toISOString(),
  components,
};

const outPath = path.join(process.cwd(), "props_schema.json");
writeFileSync(outPath, JSON.stringify(output, null, 2));
console.log(`Wrote ${components.length} component schemas to ${outPath}`);
