# Phyx architecture diagrams

Editable diagrams for the Phyx language, compiler, standard library, runtime,
toolchain, verification system, and Agent Skill. Every diagram is produced with
`drawio-skill` and checked with its structural validator and visual review:
zero edge crossings, no edges through vertices, no overlapping labels.

## Layout

```text
lang/docs/diagrams/
  README.md       index and conventions
  src/            editable .drawio sources
  svg/            final vector exports
  png/            final raster previews (2000 px wide)
```

Naming: every file name contains the diagram number and its full title slug
from the 1–14 plan, plus a language suffix: `NN-phyx-<full-title-slug>.zh.drawio`
and `NN-phyx-<full-title-slug>.en.drawio`. Exports use the same stems under
`svg/` and `png/`. Examples:

```text
01-phyx-language-architecture-semantics-compilation-assurance.zh.drawio
01-phyx-language-architecture-semantics-compilation-assurance.en.svg
02-phyx-compiler-dataflow-and-layered-dependencies.zh.png
```

## Diagrams

| No. | Title | Source | Exports | Status |
| --- | --- | --- | --- | --- |
| 01 | Phyx 语言架构：语义、编译与保证（C4 Container）/ Phyx Language Architecture: Semantics, Compilation, and Assurance (C4 Container) | [ZH source](src/01-phyx-language-architecture-semantics-compilation-assurance.zh.drawio) · [EN source](src/01-phyx-language-architecture-semantics-compilation-assurance.en.drawio) | [ZH SVG](svg/01-phyx-language-architecture-semantics-compilation-assurance.zh.svg) · [ZH PNG](png/01-phyx-language-architecture-semantics-compilation-assurance.zh.png) · [EN SVG](svg/01-phyx-language-architecture-semantics-compilation-assurance.en.svg) · [EN PNG](png/01-phyx-language-architecture-semantics-compilation-assurance.en.png) | confirmed (C4 redesign) |
| 02 | Phyx 编译器：数据流与分层依赖 / Phyx Compiler: Dataflow and Layered Dependencies | [ZH source](src/02-phyx-compiler-dataflow-and-layered-dependencies.zh.drawio) · [EN source](src/02-phyx-compiler-dataflow-and-layered-dependencies.en.drawio) | [ZH SVG](svg/02-phyx-compiler-dataflow-and-layered-dependencies.zh.svg) · [ZH PNG](png/02-phyx-compiler-dataflow-and-layered-dependencies.zh.png) · [EN SVG](svg/02-phyx-compiler-dataflow-and-layered-dependencies.en.svg) · [EN PNG](png/02-phyx-compiler-dataflow-and-layered-dependencies.en.png) | confirmed (DAG/package redesign) |
| 03 | 前端：语法与模块展开 / Frontend: Syntax and Module Expansion | [ZH source](src/03-frontend-syntax-and-module-expansion.zh.drawio) · [EN source](src/03-frontend-syntax-and-module-expansion.en.drawio) | [ZH SVG](svg/03-frontend-syntax-and-module-expansion.zh.svg) · [ZH PNG](png/03-frontend-syntax-and-module-expansion.zh.png) · [EN SVG](svg/03-frontend-syntax-and-module-expansion.en.svg) · [EN PNG](png/03-frontend-syntax-and-module-expansion.en.png) | confirmed (object graph redesign) |
| 04 | 检查器：类型系统与声明 / Checker: Type System and Declarations | [ZH source](src/04-checker-type-system-and-declarations.zh.drawio) · [EN source](src/04-checker-type-system-and-declarations.en.drawio) | [ZH SVG](svg/04-checker-type-system-and-declarations.zh.svg) · [ZH PNG](png/04-checker-type-system-and-declarations.zh.png) · [EN SVG](svg/04-checker-type-system-and-declarations.en.svg) · [EN PNG](png/04-checker-type-system-and-declarations.en.png) | confirmed (UML redesign) |
| 05 | 检查器：所有权、独占访问与纯函数 / Checker: Ownership, Exclusive Access, and Pure Functions | [ZH source](src/05-checker-ownership-exclusive-access-and-pure-functions.zh.drawio) · [EN source](src/05-checker-ownership-exclusive-access-and-pure-functions.en.drawio) | [ZH SVG](svg/05-checker-ownership-exclusive-access-and-pure-functions.zh.svg) · [ZH PNG](png/05-checker-ownership-exclusive-access-and-pure-functions.zh.png) · [EN SVG](svg/05-checker-ownership-exclusive-access-and-pure-functions.en.svg) · [EN PNG](png/05-checker-ownership-exclusive-access-and-pure-functions.en.png) | confirmed (state machine / decision tables) |
| 06 | IR、内存布局与 ABI / IR, Memory Layout, and ABI | [ZH source](src/06-ir-memory-layout-and-abi.zh.drawio) · [EN source](src/06-ir-memory-layout-and-abi.en.drawio) | [ZH SVG](svg/06-ir-memory-layout-and-abi.zh.svg) · [ZH PNG](png/06-ir-memory-layout-and-abi.zh.png) · [EN SVG](svg/06-ir-memory-layout-and-abi.en.svg) · [EN PNG](png/06-ir-memory-layout-and-abi.en.png) | confirmed (byte layout redesign) |
| 07 | Wasm 生成与运行时 / Wasm Generation and Runtime | [ZH source](src/07-wasm-generation-and-runtime.zh.drawio) · [EN source](src/07-wasm-generation-and-runtime.en.drawio) | [ZH SVG](svg/07-wasm-generation-and-runtime.zh.svg) · [ZH PNG](png/07-wasm-generation-and-runtime.zh.png) · [EN SVG](svg/07-wasm-generation-and-runtime.en.svg) · [EN PNG](png/07-wasm-generation-and-runtime.en.png) | confirmed (component/state redesign) |
| 08 | 原生后端共享骨架与 RV32 机器 / Native Backend Skeleton and RV32 Machine | [ZH source](src/08-native-backend-skeleton-and-rv32-machine.zh.drawio) · [EN source](src/08-native-backend-skeleton-and-rv32-machine.en.drawio) | [ZH SVG](svg/08-native-backend-skeleton-and-rv32-machine.zh.svg) · [ZH PNG](png/08-native-backend-skeleton-and-rv32-machine.zh.png) · [EN SVG](svg/08-native-backend-skeleton-and-rv32-machine.en.svg) · [EN PNG](png/08-native-backend-skeleton-and-rv32-machine.en.png) | confirmed (component/CPU block redesign) |
| 09 | AArch64 / RV64 / x86-64 后端与镜像容器 / AArch64 / RV64 / x86-64 Backends and Image Containers | [ZH source](src/09-aarch64-rv64-x86-64-backends-and-image-containers.zh.drawio) · [EN source](src/09-aarch64-rv64-x86-64-backends-and-image-containers.en.drawio) | [ZH SVG](svg/09-aarch64-rv64-x86-64-backends-and-image-containers.zh.svg) · [ZH PNG](png/09-aarch64-rv64-x86-64-backends-and-image-containers.zh.png) · [EN SVG](svg/09-aarch64-rv64-x86-64-backends-and-image-containers.en.svg) · [EN PNG](png/09-aarch64-rv64-x86-64-backends-and-image-containers.en.png) | confirmed (target matrix/container layout) |
| 10 | 参考解释器与可观测性 / Reference Interpreter and Observability | [ZH source](src/10-reference-interpreter-and-observability.zh.drawio) · [EN source](src/10-reference-interpreter-and-observability.en.drawio) | [ZH SVG](svg/10-reference-interpreter-and-observability.zh.svg) · [ZH PNG](png/10-reference-interpreter-and-observability.zh.png) · [EN SVG](svg/10-reference-interpreter-and-observability.en.svg) · [EN PNG](png/10-reference-interpreter-and-observability.en.png) | confirmed (sequence/trace redesign) |
| 11 | 工具链驱动与宿主边界 / Toolchain Driver and Host Boundary | [ZH source](src/11-toolchain-driver-and-host-boundary.zh.drawio) · [EN source](src/11-toolchain-driver-and-host-boundary.en.drawio) | [ZH SVG](svg/11-toolchain-driver-and-host-boundary.zh.svg) · [ZH PNG](png/11-toolchain-driver-and-host-boundary.zh.png) · [EN SVG](svg/11-toolchain-driver-and-host-boundary.en.svg) · [EN PNG](png/11-toolchain-driver-and-host-boundary.en.png) | confirmed |
| 12 | 标准库与可选库 / Standard Library and Optional Libraries | [ZH source](src/12-standard-library-and-optional-libraries.zh.drawio) · [EN source](src/12-standard-library-and-optional-libraries.en.drawio) | [ZH SVG](svg/12-standard-library-and-optional-libraries.zh.svg) · [ZH PNG](png/12-standard-library-and-optional-libraries.zh.png) · [EN SVG](svg/12-standard-library-and-optional-libraries.en.svg) · [EN PNG](png/12-standard-library-and-optional-libraries.en.png) | confirmed |
| 13 | 自举种子与发布流水线 / Bootstrap Seed and Release Pipeline | [ZH source](src/13-bootstrap-seed-and-release-pipeline.zh.drawio) · [EN source](src/13-bootstrap-seed-and-release-pipeline.en.drawio) | [ZH SVG](svg/13-bootstrap-seed-and-release-pipeline.zh.svg) · [ZH PNG](png/13-bootstrap-seed-and-release-pipeline.zh.png) · [EN SVG](svg/13-bootstrap-seed-and-release-pipeline.en.svg) · [EN PNG](png/13-bootstrap-seed-and-release-pipeline.en.png) | confirmed |
| 14 | 验证体系与 Agent Skill 架构 / Verification System and Agent Skill Architecture | [ZH source](src/14-verification-system-and-agent-skill-architecture.zh.drawio) · [EN source](src/14-verification-system-and-agent-skill-architecture.en.drawio) | [ZH SVG](svg/14-verification-system-and-agent-skill-architecture.zh.svg) · [ZH PNG](png/14-verification-system-and-agent-skill-architecture.zh.png) · [EN SVG](svg/14-verification-system-and-agent-skill-architecture.en.svg) · [EN PNG](png/14-verification-system-and-agent-skill-architecture.en.png) | confirmed |

Each is added as a Chinese/English pair, one diagram at a time after
confirmation.

The Chinese and English variants share the same layout, geometry, and semantic
IDs; only labels are translated. This keeps the two versions directly
comparable and prevents layout drift.

## Terminology

Use established PL/compiler terminology in both languages; do not invent literal
translations. Keep English terms where that is the industry convention:
`token`, `AST`, `IR`, `TIR`, `ABI`, `TCB`, `side table`, `trap`, `intern`,
`pure fn` / `pure function` (纯函数), `exclusive access`, `ownership`,
`borrow checker`, `lifetime`, `effect discipline`, `confluence`. Avoid forms such
as 记号, 纯度, 旁路表, 符号驻留表, 校验门.

## Style

- The drawing structure is chosen per subject: layered flow for pipelines,
  object graphs for data structures, class diagrams for type/IR models, sequence
  diagrams for protocols, state diagrams for machine/execution behavior. Do not
  reuse one banded template for every diagram.
- Paper/ink/green palette matching the website: core implementation in green,
  verification/delivery in sand, host/external boundary in blue-grey.
- Layers flow top to bottom; within a layer, left-to-right data/ownership flow.
- Edges are orthogonal and live in dedicated corridors; no edge crosses another
  edge or passes through a node.
- Chinese labels with code identifiers in English; code paths use monospace-like
  spacing and full relative paths where they identify a directory.

## Export

From the repository root, with draw.io CLI (unset `ELECTRON_RUN_AS_NODE` if it is
set in the environment):

```sh
python3 lang/docs/diagrams/tools/build_02.py   # regenerates both .zh and .en sources
stem=02-phyx-compiler-dataflow-and-layered-dependencies

for l in zh en; do
  env -u ELECTRON_RUN_AS_NODE "/Applications/draw.io.app/Contents/MacOS/draw.io" \
    -x -f png --width 2000 -o "lang/docs/diagrams/png/$stem.$l.png" \
    "lang/docs/diagrams/src/$stem.$l.drawio"
  env -u ELECTRON_RUN_AS_NODE "/Applications/draw.io.app/Contents/MacOS/draw.io" \
    -x -f svg -e --embed-svg-images -o "lang/docs/diagrams/svg/$stem.$l.svg" \
    "lang/docs/diagrams/src/$stem.$l.drawio"
done
```

Validation uses `drawio-skill`'s `validate.py <file> --score` and the visual
inspection of the exported PNG.

After exporting, refresh the copies embedded by the documentation:

```sh
scripts/sync-diagram-assets.sh
```

This copies the SVGs into `lang/docs/assets/diagrams/`. The website build
(`web/scripts/sync-docs.mjs`) then copies those assets into the site and serves
the images from the bilingual documentation pages and the architecture index.
The diagram sources remain the single source of truth; update both sites by
re-exporting and running the sync script.
