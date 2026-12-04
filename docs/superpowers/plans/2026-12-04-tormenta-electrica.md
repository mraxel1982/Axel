# Tormenta Eléctrica v1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship `Desastres Naturales - Tormenta Electrica v1.0.0.mcaddon`: a Bedrock add-on with a realistic electric storm, a creative-only Storm Core block, and natural storms in survival.

**Architecture:** TypeScript sources split into pure logic (`src/core`, unit-tested in Node) and Minecraft glue (`src/mc`, type-checked against `@minecraft/server` 2.0.0, bundled by esbuild into `packs/BP/scripts/main.js`). All visuals live in a custom resource pack (particles, fog, block model, generated textures and OGG sounds). A Python validator checks pack consistency; the official Bedrock Dedicated Server loads the BP and runs debug commands as an integration test.

**Tech Stack:** TypeScript 5 + esbuild, Node 22 `node --test` (type stripping), `@minecraft/server` 2.0.0, `@minecraft/server-ui` 2.0.0, Python 3 + Pillow + numpy + ffmpeg (libvorbis), Bedrock Dedicated Server 1.26.66 (Linux).

**Spec:** `docs/superpowers/specs/2026-12-04-tormenta-electrica-design.md`

## Global Constraints

- Namespace `desastres:` for every id; storm block id `desastres:nucleo_tormenta`.
- `min_engine_version` `[1, 21, 90]`; script modules `@minecraft/server` `2.0.0`, `@minecraft/server-ui` `2.0.0`; no experiments.
- Version comes from `package.json` and is injected into both manifests and their mutual dependencies at build time (Bedrock refuses to update a pack whose version did not change).
- `src/core` must not import `@minecraft/*` and must use only erasable TypeScript (no enums/namespaces) so Node can run it directly.
- Every per-tick callback is wrapped in try/catch and logs with prefix `[Desastres]`.
- Player-facing text in Spanish; block name also in `en_US`.
- Particle billboard sizes are half-extents; `lookat_direction` aligns the particle X axis (size[0]) with the direction; direction comes from `derive_from_velocity` with a tiny initial speed (avoids the ambiguous custom-direction mode string).
- Glowing particles omit `minecraft:particle_appearance_lighting` (fullbright); smoke/rain include it.

## Review Focus

1. World closed mid-storm → on reload the storm resumes, or fog/weather are cleaned; never permanent fog. (Task 6: `parseStormState` rejects garbage; Task 8 BDS run restarts the server mid-storm and checks the resume log.)
2. Player in the Nether/End or underground during a storm → no fog, no rain particles, no strikes on them. (Task 6 `desiredFogLevel` test for non-overworld.)
3. Re-importing an updated `.mcaddon` → versions differ so Minecraft updates it. (Task 8 validator asserts manifest versions equal `package.json`.)
4. Settings JSON missing/corrupt in the world → defaults, no crash. (Task 2 `parseSettings` tests.)
5. Lightning rod variants that do not exist in older versions → filtered by `BlockTypes.get` before `getBlocks`. (Task 6, verified in BDS log: no "invalid block type" error.)

---

### Task 1: Project scaffold and build

**Files:** Create `package.json`, `tsconfig.json`, `.gitignore`, `tools/build.mjs`, `packs/BP/manifest.json`, `packs/RP/manifest.json`.

- [ ] Step 1: `package.json` (`"type": "module"`, version `1.0.0`, scripts `build`, `test`, `check`, `package`), devDeps `typescript`, `esbuild`, `@minecraft/server@2.0.0`, `@minecraft/server-ui@2.0.0`.
- [ ] Step 2: `tsconfig.json`: strict, `noEmit`, `allowImportingTsExtensions`, `erasableSyntaxOnly`, target ES2020, module ES2020, include `src`, `test`.
- [ ] Step 3: `tools/build.mjs`: esbuild bundle `src/mc/main.ts` → `packs/BP/scripts/main.js` (externals `@minecraft/server`, `@minecraft/server-ui`), then write manifest versions; `--package` zips `packs/BP` + `packs/RP` into `dist/*.mcaddon`.
- [ ] Step 4: `npm run build` produces `packs/BP/scripts/main.js`; commit.

### Task 2: Pure core logic (TDD)

**Files:** `src/core/{random,intensity,phases,bolt,targeting,scheduler,settings,stormState,hud}.ts`, tests `test/*.test.ts`.

**Interfaces (Produces):**
- `random.ts`: `interface Rng { next(): number }`, `createRng(seed: number): Rng`, `mathRng`, `range(rng,min,max)`, `int(rng,min,max)`, `chance(rng,p)`, `pick(rng,arr)`, `weighted(rng, Record<K,number>): K`.
- `intensity.ts`: `type Intensity = "debil"|"fuerte"|"extrema"`, `PROFILES: Record<Intensity, IntensityProfile>` with `{label, warningTicks: 600, peakTicks (2400/3600/4800), fadeTicks (600/600/700), strikeInterval:[60,120]/[30,70]/[12,36], directHitChance 0.04/0.07/0.11, cloudFlashInterval [40,100]/[25,70]/[12,40], ballPerMinute 0.15/0.35/0.7, maxBalls 1/2/3, strikeRadius [10,56]/[8,48]/[6,40]}`, `isIntensity(x)`.
- `phases.ts`: `type Phase = "aviso"|"tormenta"|"disipacion"|"terminada"`, `phaseAt(elapsed, profile): {phase, phaseProgress, totalProgress, strength}`, `totalTicks(profile)`, `fogLevelFor(info): 0|1|2|3`, `nextStrikeDelay(info, profile, rng): number|null`.
- `bolt.ts`: `generateBolt(start: Vec3, end: Vec3, rng, opts?): BoltSegment[]` (`{a,b,width,branch}`), main channel continuous from start to end, ≤ 120 segments.
- `targeting.ts`: `pickTallest(samples, rng)`, `thunderDelayTicks(d)` (= round(d/17.15), clamp 0..200), `thunderVolume(d)`, `strikeFeedback(d): {flash, shake, crack}`, `randomPointInRing(c, minR, maxR, rng)`, `shouldStrikePlayer(...)`.
- `scheduler.ts`: `type Frequency = "rara"|"normal"|"frecuente"`, `DAY_TICKS = 24000`, `FREQUENCY_DAYS = {rara:[5,9], normal:[2.5,5], frecuente:[1,2.5]}`, `nextNaturalStormTime(now,freq,rng)`, `pickNaturalIntensity(rng)` (weights 0.55/0.33/0.12), `isDue(now, scheduled)`.
- `settings.ts`: `Settings {naturales, frecuencia, danoTerreno, rayosAJugadores, calidad: "baja"|"normal"|"alta"}`, `DEFAULT_SETTINGS`, `parseSettings(raw: unknown)`, `serializeSettings`, `QUALITY_MULTIPLIER = {baja:0.4, normal:1, alta:1.6}`.
- `stormState.ts`: `StormState {intensity, elapsed, source: "natural"|"bloque"|"menu"|"debug"}`, `parseStormState(raw)`, `serializeStormState`.
- `hud.ts`: `progressBar(fraction, width)`, `formatDuration(ticks)` ("2:05"), `phaseLabel(phase)`.

- [ ] Step 1: Write tests: seeded rng determinism and bounds; phase boundaries at 0, 600, 600+peak, total; `strength` ramps; `fogLevelFor` sequence 1,2,3,2,1,0; bolt endpoints/continuity/segment cap/determinism; `thunderDelayTicks(343)==20`; `parseSettings("garbage")` equals defaults; `parseSettings('{"calidad":"alta","naturales":false}')` merges; `parseStormState('{"intensity":"x"}')` is undefined; scheduler range within `[now+1*24000, now+2.5*24000]` for `frecuente`.
- [ ] Step 2: Run `npm test` → fails (modules missing).
- [ ] Step 3: Implement modules.
- [ ] Step 4: `npm test` → all pass; `npx tsc` clean; commit.

### Task 3: Textures, icons and sounds (generated)

**Files:** `tools/gen_textures.py`, `tools/gen_sounds.py`; outputs under `packs/RP/textures/...`, `packs/RP/sounds/desastres/*.ogg`, `packs/*/pack_icon.png`.

- [ ] Step 1: Textures: block `nucleo_base` (64×64, dark basalt + copper), `nucleo_cristal` (16×16, 8-frame flipbook strip 16×128), particles `glow`, `bolt`, `spark`, `smoke` (8 frames), `ring`, `arc` (4 frames), `rain`, `debris` (4 variants), UI icons `debil/fuerte/extrema/detener/ajustes` (32×32), pack icons 256×256.
- [ ] Step 2: Sounds (mono 44.1 kHz OGG): `trueno_cercano1-3`, `trueno_lejano1-3`, `chispa1-3`, `zumbido`, `centella`, `viento1-2`.
- [ ] Step 3: Run both scripts; check file list and sizes; commit.

### Task 4: Resource pack definitions

**Files:** `packs/RP/{blocks.json, textures/terrain_texture.json, textures/flipbook_textures.json, models/blocks/nucleo_tormenta.geo.json, particles/*.json, fogs/tormenta_{1,2,3}.json, sounds/sound_definitions.json, texts/*}`.

- Particles: `desastres:rayo_nucleo`, `rayo_halo`, `chispas`, `humo`, `brasas`, `onda`, `destello`, `lluvia`, `viento`, `arco`, `centella_nucleo`, `centella_aura`, `carga`, `agua_electrica`. Script-set variables: `variable.dx/dy/dz` (unit dir), `variable.len` (half length), `variable.width`, `variable.alpha`, `variable.r/g/b`, `variable.size`.
- Fog air/weather colors: level 1 `#596070`, level 2 `#454b57`, level 3 `#30353e`.
- Sound ids: `desastres.trueno.cercano`, `desastres.trueno.lejano`, `desastres.chispa`, `desastres.zumbido`, `desastres.centella`, `desastres.viento` (category `weather` except `zumbido`/`chispa`/`centella` = `block`).

- [ ] Step 1: Write the files.
- [ ] Step 2: `python3 tools/check_packs.py` (Task 8 tool; write its RP checks now): every texture path, geometry id, particle texture, sound file and terrain key referenced exists; all JSON parses.
- [ ] Step 3: Commit.

### Task 5: Behavior pack block + Storm Core glue

**Files:** `packs/BP/blocks/nucleo_tormenta.json`, `packs/BP/texts/*`, `src/mc/{constants,stormCore,menu}.ts`.

- Block: format `1.21.90`, `menu_category: items`, components `desastres:nucleo_tormenta: {}`, geometry `geometry.desastres.nucleo_tormenta`, material instances `*` (`desastres_nucleo_base`, alpha_test) and `cristal` (`desastres_nucleo_cristal`, blend), light 10, tick `[10,10]`.
- `stormCore.ts`: `coreComponent: BlockCustomComponent` (`onTick` registers core + idle sparks, `onPlayerInteract` → `openCoreMenu`), `onCorePlaced(block, player)` (3 s charge, giant strike, start `fuerte`), `getActiveCores()`.
- `menu.ts`: `openCoreMenu(player)`; non-creative players get "Solo en modo creativo".

- [ ] Step 1: Write files; `npx tsc` clean; commit.

### Task 6: Storm engine

**Files:** `src/mc/{persist,fog,boltRender,strike,terrain,lightningRods,feedback,ambience,ballLightning,storm,natural,debug,main}.ts`.

**Interfaces:**
- `storm.ts`: `storm.start(intensity, source): boolean`, `storm.stop(reason: "fin"|"detenida")`, `storm.isActive()`, `storm.phaseInfo()`, `storm.remainingTicks()`, `storm.tick()`, `storm.resume()`.
- `strike.ts`: `performStrike(dim: Dimension, block: Vector3, opts: {big?: boolean; terrain: boolean})`.
- `boltRender.ts`: `drawBolt(dim, segments, style: "suelo"|"nube"|"gigante", quality)`.
- `fog.ts`: `desiredFogLevel(dimId: string, info?: PhaseInfo): 0|1|2|3`, `applyFog(player, level)`.
- `debug.ts`: script events `desastres:tormenta <debil|fuerte|extrema|detener|estado>`, `desastres:rayo [x y z]`, `desastres:centella`, `desastres:natural ahora`.

- [ ] Step 1: Implement; `npx tsc` clean; `npm run build` bundles.
- [ ] Step 2: Commit.

### Task 7: Docs

- [ ] `README.md` (Spanish): qué es, instalar, usar bloque, ajustes, comandos de prueba, problemas comunes. Commit.

### Task 8: Verification and delivery

**Files:** `tools/check_packs.py`, `tools/bds_test.py`.

- [ ] Step 1: `check_packs.py` full (BP+RP, manifest versions == package.json, UUIDs unique, dependencies consistent). Run → `OK`.
- [ ] Step 2: `bds_test.py`: copy packs into a fresh BDS world, enable content log to console, start server, run `scriptevent desastres:tormenta fuerte`, `scriptevent desastres:rayo 0 -60 0` (ticking area), `setblock` the core, `scriptevent desastres:centella`, restart mid-storm; assert no `[Scripting]` errors / content errors and the expected `[Desastres]` log lines.
- [ ] Step 3: `npm run package` → `dist/...mcaddon`; inspect zip listing.
- [ ] Step 4: Commit, push to `claude/amazing-ptolemy-a1bsys`, send the `.mcaddon` to the user.
