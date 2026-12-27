#!/usr/bin/env python3
"""Generate diagram 02 (Chinese and English): artifact DAG + UML package diagram."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 960

TEXT = {
    "zh": {
        "title": "编译器流水线与分层依赖",
        "subtitle": "上方 artifact DAG（节点 = 产物，边 = 阶段） · 下方 UML package diagram（层间单向依赖）",
        "legend": ["artifact DAG", "UML package layers", "native target branch"],
        "a": "A. 编译数据流：artifact DAG（节点 = 产物；边 = 阶段）",
        "nodes": [
            "Source\n.phx files\nphx.json",
            "Tokens[]\ntokens\nline info",
            "ParsedModule\nAST pools\nitems · stmts",
            "ModuleAst\nExpanded\n+ aliases",
            "Typed Tir\ntypes resolved\nTIR pools",
            "Wasm module\nflat functions\nmemory + data",
            "Valid Wasm\nvalidated\nmodule",
            ".wasm\nencoded\nbinary",
        ],
        "edges": ["Lex", "Parse", "Expand", "Check", "Gen", "Validate", "Encode"],
        "branch": "Native backends\nbackend / a64 / rv64 / x64 / rv32 / image\nconsume Valid Wasm; details in 08/09",
        "noteA": "节点是 artifact，边上的标签是产生该 artifact 的阶段。Valid Wasm 是 Encode 与 native backends 的共同输入；所有阶段只依赖前序 artifact，不读取源码行。",
        "b": "B. 分层依赖：UML package diagram（上层 package 依赖下层；箭头 = depends on）",
        "layers": [
            "«entry» cli/ · Main.phx · Host.phx",
            "«tools / host» tool/ · driver/ · sys/",
            "«observe / exec» observe/ · ref/",
            "«targets» codegen/ · backend/ · a64/ · rv64/ · x64/ · rv32/ · image/",
            "«gen» gen/",
            "«wasm» wasm/",
            "«front end» syntax/ · module/ · ir/ · sema/",
            "«base» base/",
            "«std» std/（library/ 可选）",
        ],
        "noteB": "分层由编译器自测检查；同目录内可互联；image/ 仅依赖 std；跨层依赖只允许上层 → 下层；细节见 lang/compiler/README.md。",
        "footer": "数据流与分层是两个正交视图：artifact DAG 回答“什么被产出”，package diagram 回答“谁会依赖谁”。所有实现仍位于 lang/compiler/。",
    },
    "en": {
        "title": "Compiler Pipeline and Layered Dependencies",
        "subtitle": "Top: artifact DAG (nodes = artifacts, edges = phases) · Bottom: UML package diagram (one-way layer dependencies)",
        "legend": ["artifact DAG", "UML package layers", "native target branch"],
        "a": "A. Compilation dataflow: artifact DAG (nodes = artifacts; edges = phases)",
        "nodes": [
            "Source\n.phx files\nphx.json",
            "Tokens[]\ntokens\nline info",
            "ParsedModule\nAST pools\nitems · stmts",
            "ModuleAst\nExpanded\n+ aliases",
            "Typed Tir\ntypes resolved\nTIR pools",
            "Wasm module\nflat functions\nmemory + data",
            "Valid Wasm\nvalidated\nmodule",
            ".wasm\nencoded\nbinary",
        ],
        "edges": ["Lex", "Parse", "Expand", "Check", "Gen", "Validate", "Encode"],
        "branch": "Native backends\nbackend / a64 / rv64 / x64 / rv32 / image\nconsume Valid Wasm; details in 08/09",
        "noteA": "Nodes are artifacts; edge labels are the phases that produce the artifact. Valid Wasm is the shared input to Encode and native backends; every stage depends only on prior artifacts and does not read source lines.",
        "b": "B. Layered dependencies: UML package diagram (upper packages depend on lower; arrows = depends on)",
        "layers": [
            "«entry» cli/ · Main.phx · Host.phx",
            "«tools / host» tool/ · driver/ · sys/",
            "«observe / exec» observe/ · ref/",
            "«targets» codegen/ · backend/ · a64/ · rv64/ · x64/ · rv32/ · image/",
            "«gen» gen/",
            "«wasm» wasm/",
            "«front end» syntax/ · module/ · ir/ · sema/",
            "«base» base/",
            "«std» std/ (library/ optional)",
        ],
        "noteB": "Layering is enforced by the compiler's own tests; same-directory modules may reference each other; image/ depends only on std; cross-layer dependencies only go from upper to lower. Details in lang/compiler/README.md.",
        "footer": "Dataflow and layering are two orthogonal views: the artifact DAG answers what is produced; the package diagram answers who depends on whom. All implementations remain under lang/compiler/.",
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

    title_size = 36 if lang == "zh" else 31
    title_style = f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;fontFamily={FONT};fontSize={title_size};fontStyle=1;fontColor={INK};"
    sub_style = f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;fontFamily={FONT};fontSize=14;fontColor={MUTED};"
    text_style = f"text;html=1;whiteSpace=wrap;strokeColor=none;fillColor=none;align=left;verticalAlign=top;fontFamily={FONT};fontColor={MUTED};"
    small_style = text_style + "fontSize=11;"

    def container(cid, title, x, y, w, h, stroke, fill=SAND):
        style = (
            f"swimlane;startSize=30;rounded=1;arcSize=6;whiteSpace=wrap;html=1;"
            f"fillColor={fill};strokeColor={stroke};fontFamily={FONT};fontSize=13;fontStyle=1;"
            f"fontColor={INK};verticalAlign=top;align=left;spacingLeft=14;container=1;collapsible=0;pointerEvents=0;"
        )
        vertex(cid, title, style, x, y, w, h)

    def box(cid, value, x, y, w, h, parent, stroke, fill="#ffffff", font=9, align="center", rounded=True):
        style = (
            f"rounded={1 if rounded else 0};whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align={align};verticalAlign=middle;spacing=5;strokeWidth=1.5;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    # header
    vertex("title", t["title"], title_style, 60, 20, 1280, 48)
    vertex("subtitle", t["subtitle"], sub_style, 60, 70, 1280, 24)
    for i, (fill, stroke) in enumerate([(GREEN_FILL, GREEN), (GOLD_FILL, GOLD), (BLUE_FILL, BLUE)]):
        yy = 34 + i * 18
        vertex(f"lg{i}s", "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;", 1360, yy, 20, 10)
        vertex(f"lg{i}t", t["legend"][i], small_style, 1388, yy - 4, 360, 18)

    # A: artifact DAG
    container("bA", t["a"], 60, 115, 1680, 300, stroke=GREEN)
    for i, txt in enumerate(t["nodes"]):
        box(f"n{i}", txt, 24 + i * 204, 42, 160, 85, "bA", stroke=GREEN, fill=GREEN_FILL, font=9.2)
    ae = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={GREEN};strokeWidth=1.8;exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;fontSize=9.2;fontColor={MUTED};labelBackgroundColor=#f3f0e8;"
    for i, label in enumerate(t["edges"]):
        edge(f"e_n{i}", f"n{i}", f"n{i+1}", ae, label)
    box("branch", t["branch"], 1100, 160, 460, 62, "bA", stroke=BLUE, fill=BLUE_FILL, font=9.1)
    edge("e_native", "n6", "branch", f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={BLUE};strokeWidth=1.8;exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;")
    vertex("noteA", t["noteA"], text_style + "fontSize=9.6;", 34, 238, 1600, 42, "bA")

    # B: UML packages (tab + body with nested module chips), compact 3x3 snake
    container("bB", t["b"], 60, 440, 1680, 470, stroke=GOLD)
    titles = ["«entry»", "«tools / host»", "«observe / exec»", "«targets»", "«gen»", "«wasm»", "«front end»", "«base»", "«std»"]
    chips = [
        ["cli", "Main.phx", "Host.phx"],
        ["tool", "driver", "sys"],
        ["observe", "ref"],
        ["codegen", "backend", "a64", "rv64", "x64", "rv32", "image"],
        ["gen"], ["wasm"],
        ["syntax", "module", "ir", "sema"],
        ["base"],
        ["std", "library"],
    ]
    pos = [
        (24, 42), (580, 42), (1136, 42),
        (1136, 174), (580, 174), (24, 174),
        (24, 306), (580, 306), (1136, 306),
    ]
    for i, title in enumerate(titles):
        px, py = pos[i]
        vertex(f"pt{i}", "", f"rounded=0;html=1;fillColor={GOLD_FILL};strokeColor={GOLD};strokeWidth=1.5;", px, py, 110, 12, "bB")
        body_style = (
            f"swimlane;startSize=20;rounded=0;arcSize=3;whiteSpace=wrap;html=1;fillColor={GOLD_FILL};strokeColor={GOLD};"
            f"fontFamily={FONT};fontSize=9.4;fontStyle=1;fontColor={INK};verticalAlign=top;align=left;spacingLeft=8;"
            f"container=1;collapsible=0;pointerEvents=0;"
        )
        vertex(f"pkg{i}", title, body_style, px, py + 12, 500, 78, "bB")
        names = chips[i]
        gap = 6 if len(names) >= 6 else 8
        avail = 464
        cw = (avail - gap * (len(names) - 1)) // len(names)
        total = cw * len(names) + gap * (len(names) - 1)
        start = 10 + (avail - total) // 2
        for j, name in enumerate(names):
            chip_style = (
                f"rounded=1;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor={GOLD};fontFamily={FONT};"
                f"fontSize={8.6 if len(names) > 5 else 9.2};fontColor={INK};align=center;verticalAlign=middle;spacing=3;strokeWidth=1.2;"
            )
            vertex(f"chip{i}_{j}", name, chip_style, start + j * (cw + gap), 30, cw, 34, f"pkg{i}")
    pe = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={GOLD};strokeWidth=1.6;"
    conns = [
        ("e_pkg0", 0, 1, "exitX=1;exitY=0.5;entryX=0;entryY=0.5;"),
        ("e_pkg1", 1, 2, "exitX=1;exitY=0.5;entryX=0;entryY=0.5;"),
        ("e_pkg2", 2, 3, "exitX=0.5;exitY=1;entryX=0.5;entryY=0;"),
        ("e_pkg3", 3, 4, "exitX=0;exitY=0.5;entryX=1;entryY=0.5;"),
        ("e_pkg4", 4, 5, "exitX=0;exitY=0.5;entryX=1;entryY=0.5;"),
        ("e_pkg5", 5, 6, "exitX=0.5;exitY=1;entryX=0.5;entryY=0;"),
        ("e_pkg6", 6, 7, "exitX=1;exitY=0.5;entryX=0;entryY=0.5;"),
        ("e_pkg7", 7, 8, "exitX=1;exitY=0.5;entryX=0;entryY=0.5;"),
    ]
    for cid, a, b, ports in conns:
        edge(cid, f"pkg{a}", f"pkg{b}", pe + ports + "exitDx=0;exitDy=0;entryDx=0;entryDy=0;")
    vertex("noteB", t["noteB"], text_style + "fontSize=9.6;", 34, 400, 1600, 30, "bB")

    vertex("footer", t["footer"], text_style + "fontSize=9.8;", 60, 930, 1680, 22)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-02-compiler-pipeline-{lang}" name="02 Compiler Pipeline and Layers ({lang})">
    <mxGraphModel dx="1800" dy="960" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0" background="{SAND_FILL}">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{chr(10).join("        " + c for c in cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    out = SRC / f"02-phyx-compiler-dataflow-and-layered-dependencies.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
