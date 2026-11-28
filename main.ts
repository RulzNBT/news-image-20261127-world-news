import { chmodSync, copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const source = fileURLToPath(new URL("./entry.png", import.meta.url));
const outputDirectory = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const destination = join(outputDirectory, "entry.png");

mkdirSync(outputDirectory, { recursive: true });
copyFileSync(source, destination);
chmodSync(destination, 0o644);
