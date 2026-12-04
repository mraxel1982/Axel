// Construye el add-on:
//   node tools/build.mjs            -> empaqueta los scripts y sincroniza versiones de los manifests
//   node tools/build.mjs --package  -> además crea dist/<nombre>.mcaddon
import { build } from "esbuild";
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const pkg = JSON.parse(readFileSync(join(root, "package.json"), "utf8"));
const version = pkg.version.split(".").map((n) => Number.parseInt(n, 10));
if (version.length !== 3 || version.some((n) => !Number.isInteger(n) || n < 0)) {
  throw new Error(`Versión inválida en package.json: ${pkg.version}`);
}

const BP = join(root, "packs", "BP");
const RP = join(root, "packs", "RP");

/** Escribe la versión de package.json en ambos manifests y en sus dependencias mutuas. */
function syncManifests() {
  const bp = JSON.parse(readFileSync(join(BP, "manifest.json"), "utf8"));
  const rp = JSON.parse(readFileSync(join(RP, "manifest.json"), "utf8"));
  for (const m of [bp, rp]) {
    m.header.version = version;
    for (const mod of m.modules) mod.version = version;
  }
  for (const dep of bp.dependencies) if (dep.uuid === rp.header.uuid) dep.version = version;
  for (const dep of rp.dependencies) if (dep.uuid === bp.header.uuid) dep.version = version;
  writeFileSync(join(BP, "manifest.json"), JSON.stringify(bp, null, 2) + "\n");
  writeFileSync(join(RP, "manifest.json"), JSON.stringify(rp, null, 2) + "\n");
}

async function bundleScripts() {
  await build({
    entryPoints: [join(root, "src", "mc", "main.ts")],
    outfile: join(BP, "scripts", "main.js"),
    bundle: true,
    format: "esm",
    target: "es2020",
    platform: "neutral",
    external: ["@minecraft/server", "@minecraft/server-ui"],
    define: { __VERSION__: JSON.stringify(pkg.version) },
    banner: { js: `// Desastres Naturales - Tormenta Eléctrica v${pkg.version} (generado, no editar)` },
    legalComments: "none",
    logLevel: "warning",
  });
}

function packageAddon() {
  const dist = join(root, "dist");
  mkdirSync(dist, { recursive: true });
  const name = `Desastres Naturales - Tormenta Electrica v${pkg.version}.mcaddon`;
  const out = join(dist, name);
  if (existsSync(out)) rmSync(out);
  const stage = join(root, "build", "stage");
  rmSync(stage, { recursive: true, force: true });
  mkdirSync(stage, { recursive: true });
  execFileSync("cp", ["-r", BP, join(stage, "Tormenta Electrica BP")]);
  execFileSync("cp", ["-r", RP, join(stage, "Tormenta Electrica RP")]);
  execFileSync("zip", ["-q", "-r", "-X", out, "Tormenta Electrica BP", "Tormenta Electrica RP"], { cwd: stage });
  console.log(`Paquete: ${out}`);
}

syncManifests();
await bundleScripts();
console.log(`Scripts listos (v${pkg.version}).`);
if (process.argv.includes("--package")) packageAddon();
