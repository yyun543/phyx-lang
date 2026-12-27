#!/usr/bin/env python3
"""Generate diagram 01 (Chinese and English) as a C4 Container view."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 950

TEXT = {
    "zh": {
        "title": "Phyx 语言架构：语义、编译与保证",
        "subtitle": "C4 Container 视图：People → interface → containers → external systems · 同一语义、多实现、证据驱动",
        "legend": ["[Person]", "[Container]", "[Supporting container]", "[Software System]"],
        "boundary": "Phyx language & toolchain（系统边界）",
        "human": "[Person]\nHuman developer\n编写 .phx · 运行 phx · 阅读文档",
        "ai": "[Person]\nAI coding agent\n读取 skills/phyx · 调用 phx",
        "human_to_iface": "write .phx · invoke phx",
        "ai_to_iface": "skills/phyx · CLI",
        "interface": "[Container: Interface]\nphx CLI · VS Code extension · Web playground · skills/phyx · docs/en+zh\ntext/byte interface — humans and AI use the same one",
        "compiler": "[Container: self-hosted compiler]\nlang/compiler\nLex → Parse → Expand → Check → TIR → Wasm → native\nseed/phx.bin → native phx → stage 1 → 2 → 3",
        "std": "[Container: standard library]\nstd/ · library/\nText · Result · IntMap · StrMap · Json · Bytes · Blake2s · Sha256\ncopied into projects; no package manager",
        "spec": "[Container: specification & assurance]\nlang/spec · lang/formal\ntests · tests-reject · CI\nnormative rules · obligations · conformance",
        "runtime": "[Container: runtime & targets]\nWasm module · RV32 seed · native images (ELF / Mach-O / Multiboot)\nreference interpreter · Wasm interpreter · RV32 emulator\nhost boundary: Host / Sys",
        "host": "[Software System]\nHost OS / QEMU\nsemihosting · syscalls · Linux / macOS / bare metal",
        "browser": "[Software System]\nBrowser / Wasm host\nruns WebAssembly / web playground",
        "iface_compiler": "compile / run / test",
        "spec_compiler": "normative rules",
        "spec_runtime": "conformance · differential · bootstrap",
        "compiler_std": "imports std/",
        "compiler_runtime": "emit .wasm / native image",
        "runtime_host": "execute native",
        "runtime_browser": "execute Wasm",
        "footer": "设计契约：值语义 · second-class references · exclusive access · single-owner [*]T · pure fn · deterministic par · explicit host boundary；人保留最终决定权。内部模块细节见 02–10。",
    },
    "en": {
        "title": "Phyx Language Architecture: Semantics, Compilation, and Assurance",
        "subtitle": "C4 Container view: People → interface → containers → external systems · one semantics, multiple implementations, evidence-driven",
        "legend": ["[Person]", "[Container]", "[Supporting container]", "[Software System]"],
        "boundary": "Phyx language & toolchain (system boundary)",
        "human": "[Person]\nHuman developer\nwrites .phx · runs phx · reads docs",
        "ai": "[Person]\nAI coding agent\nreads skills/phyx · invokes phx",
        "human_to_iface": "write .phx · invoke phx",
        "ai_to_iface": "skills/phyx · CLI",
        "interface": "[Container: Interface]\nphx CLI · VS Code extension · Web playground · skills/phyx · docs/en+zh\ntext/byte interface — humans and AI use the same one",
        "compiler": "[Container: self-hosted compiler]\nlang/compiler\nLex → Parse → Expand → Check → TIR → Wasm → native\nseed/phx.bin → native phx → stage 1 → 2 → 3",
        "std": "[Container: standard library]\nstd/ · library/\nText · Result · IntMap · StrMap · Json · Bytes · Blake2s · Sha256\ncopied into projects; no package manager",
        "spec": "[Container: specification & assurance]\nlang/spec · lang/formal\ntests · tests-reject · CI\nnormative rules · obligations · conformance",
        "runtime": "[Container: runtime & targets]\nWasm module · RV32 seed · native images (ELF / Mach-O / Multiboot)\nreference interpreter · Wasm interpreter · RV32 emulator\nhost boundary: Host / Sys",
        "host": "[Software System]\nHost OS / QEMU\nsemihosting · syscalls · Linux / macOS / bare metal",
        "browser": "[Software System]\nBrowser / Wasm host\nruns WebAssembly / web playground",
        "iface_compiler": "compile / run / test",
        "spec_compiler": "normative rules",
        "spec_runtime": "conformance · differential · bootstrap",
        "compiler_std": "imports std/",
        "compiler_runtime": "emit .wasm / native image",
        "runtime_host": "execute native",
        "runtime_browser": "execute Wasm",
        "footer": "Design contract: value semantics · second-class references · exclusive access · single-owner [*]T · pure fn · deterministic par · explicit host boundary; humans keep the final decision. Internal module details are in 02–10.",
    },
}

FONT = "Helvetica"
INK = "#161a17"
MUTED = "#454b46"
GREEN = "#0f5a43"
GREEN_FILL = "#e7f4ee"
SAND = "#f3f0e8"
SAND_FILL = "#fbfaf6"
BLUE = "#274a63"
BLUE_FILL = "#e9eef3"
GOLD = "#b49a62"
GOLD_FILL = "#f6ecdb"
LINE = "#9d988c"


def build(lang):
    t = TEXT[lang]
    cells = []
    uid = 2

    def vertex(cid, value, style, x, y, w, h, parent="1"):
        nonlocal uid
        uid += 1
        v = escape(value, {'"': "&quot;"}).replace("\n", "&#xa;")
        cells.append(
            f'<mxCell id="{cid}" value="{v}" style="{escape(style)}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>'
        )

    def edge(cid, source, target, style, label=""):
        cells.append(
            f'<mxCell id="{cid}" value="{escape(label)}" style="{escape(style)}" edge="1" parent="1" source="{source}" target="{target}">'
            f'<mxGeometry relative="1" as="geometry" /></mxCell>'
        )

    title_size = 34 if lang == "zh" else 29
    title_style = f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;fontFamily={FONT};fontSize={title_size};fontStyle=1;fontColor={INK};"
    sub_style = f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;fontFamily={FONT};fontSize=14;fontColor={MUTED};"
    text_style = f"text;html=1;whiteSpace=wrap;strokeColor=none;fillColor=none;align=left;verticalAlign=top;fontFamily={FONT};fontColor={MUTED};"
    small_style = text_style + "fontSize=11;"

    def c4box(cid, value, x, y, w, h, fill, stroke, font_color=INK, align="left", dashed=False, parent="1"):
        style = (
            f"rounded=1;arcSize=8;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize=10.2;fontColor={font_color};align={align};verticalAlign=middle;spacing=8;strokeWidth=1.5;"
            + ("dashed=1;" if dashed else "")
        )
        vertex(cid, value, style, x, y, w, h, parent)

    # header
    vertex("title", t["title"], title_style, 60, 18, 1250, 46)
    vertex("subtitle", t["subtitle"], sub_style, 60, 66, 1250, 22)
    for i, (fill, stroke, color) in enumerate([(INK, INK, "#ffffff"), (GREEN_FILL, GREEN, INK), (GOLD_FILL, GOLD, INK), (BLUE_FILL, BLUE, INK)]):
        yy = 28 + i * 19
        vertex(f"lg{i}s", "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;", 1350, yy, 20, 10)
        vertex(f"lg{i}t", t["legend"][i], small_style, 1378, yy - 4, 360, 18)

    # system boundary (container; children use relative coordinates)
    vertex("boundary", t["boundary"],
           f"swimlane;startSize=30;rounded=1;arcSize=4;dashed=1;whiteSpace=wrap;html=1;fillColor=none;strokeColor={LINE};fontFamily={FONT};fontSize=13;fontStyle=1;fontColor={INK};align=left;verticalAlign=top;spacingLeft=14;container=1;collapsible=0;pointerEvents=0;",
           60, 195, 1680, 560)

    # actors
    c4box("human", t["human"], 330, 108, 260, 72, INK, INK, "#ffffff", "center")
    c4box("ai", t["ai"], 1080, 108, 260, 72, INK, INK, "#ffffff", "center")

    # containers
    c4box("iface", t["interface"], 480, 45, 720, 86, GREEN_FILL, GREEN, parent="boundary")
    c4box("compiler", t["compiler"], 480, 165, 720, 155, GREEN_FILL, GREEN, parent="boundary")
    c4box("std", t["std"], 1270, 165, 350, 155, GREEN_FILL, GREEN, parent="boundary")
    c4box("spec", t["spec"], 50, 165, 360, 155, GOLD_FILL, GOLD, parent="boundary")
    c4box("runtime", t["runtime"], 480, 365, 720, 150, GREEN_FILL, GREEN, parent="boundary")

    # external systems
    c4box("host", t["host"], 500, 785, 380, 70, BLUE_FILL, BLUE, INK, "center")
    c4box("browser", t["browser"], 920, 785, 380, 70, BLUE_FILL, BLUE, INK, "center")

    # edges
    e_style = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={MUTED};strokeWidth=1.5;fontFamily={FONT};fontSize=9;fontColor={MUTED};labelBackgroundColor=#f3f0e8;"
    # actors -> interface
    edge("e_human", "human", "iface", e_style + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.25;entryY=0;entryDx=0;entryDy=0;", t["human_to_iface"])
    edge("e_ai", "ai", "iface", e_style + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.75;entryY=0;entryDx=0;entryDy=0;", t["ai_to_iface"])
    # interface -> compiler
    edge("e_iface", "iface", "compiler", e_style + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;", t["iface_compiler"])
    # spec -> compiler, spec -> runtime
    edge("e_spec_comp", "spec", "compiler", e_style + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", t["spec_compiler"])
    edge("e_spec_run", "spec", "runtime", e_style + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", t["spec_runtime"])
    # compiler -> std, compiler -> runtime
    edge("e_comp_std", "compiler", "std", e_style + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", t["compiler_std"])
    edge("e_comp_run", "compiler", "runtime", e_style + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;", t["compiler_runtime"])
    # runtime -> external systems
    edge("e_run_host", "runtime", "host", e_style + "exitX=0.25;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;", t["runtime_host"])
    edge("e_run_browser", "runtime", "browser", e_style + "exitX=0.75;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;", t["runtime_browser"])

    vertex("footer", t["footer"], text_style + "fontSize=9.8;", 60, 895, 1680, 28)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-01-language-architecture-{lang}" name="01 Phyx Language Architecture ({lang})">
    <mxGraphModel dx="1800" dy="950" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0" background="{SAND_FILL}">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{chr(10).join("        " + c for c in cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    out = SRC / f"01-phyx-language-architecture-semantics-compilation-assurance.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
