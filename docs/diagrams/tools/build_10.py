#!/usr/bin/env python3
"""Generate diagram 10 (Chinese and English): UML sequence diagram + trace diagram."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 1065

TEXT = {
    "zh": {
        "title": "参考解释器与可观测性",
        "subtitle": "UML sequence diagram（参考解释器执行） + trace diagram（side-table 定位）",
        "legend": ["UML sequence", "trace diagram"],
        "a": "A. 参考解释器执行：UML sequence diagram",
        "run": "Run",
        "vm": "Vm",
        "exec": "Exec",
        "eval": "Eval",
        "place": "Place",
        "m0": "run(fn, args, maxSteps)",
        "m1": "execList(stmts)",
        "m2": "evalS / evalInto",
        "m3": "read/write · raise(trap)",
        "m4": "ctl · trap",
        "m5": "Outcome (trap · value · steps · data)",
        "m6": "format(frames)",
        "m7": "location string",
        "noteA": "陷阱由 Vm.raise 记录第一处；Exec / Eval 通过 v.trap 提前返回；Run 收到 Outcome 后用 Place 格式化调用链。",
        "b": "B. 可观测性：trace diagram（side-table lookup）",
        "lane_ref": "ref",
        "lane_rv": "rv32 / native",
        "lane_prof": "phx prof",
        "r0": "trap",
        "r1": "Vm.fnStack / lineStack",
        "r2": "Place.format",
        "r3": "Main.f line 3 (called from Main.main line 9)",
        "v0": "PC",
        "v1": "Symbols.where",
        "v2": "Symbols.trapSite",
        "v3": "Place.format",
        "v4": "same location format",
        "p0": "sample(profile, pc)",
        "p1": "Symbols.sample",
        "p2": "per-function / per-line counts",
        "p3": "deterministic",
        "noteB": "side table：Translate.Out（funcAddr / frames / lineAddr / lineVal） + Wasm Func.name + ref/Vm 栈；debug 信息不进入 Wasm / image bytes，只在 trap 时还原。",
        "footer": "参考解释器与原生/仿真路径共享同一种 location 格式；Symbols 读 side table，Place 只格式化帧；phx prof 统计 instruction counts，结果可复现。",
    },
    "en": {
        "title": "Reference Interpreter and Observability",
        "subtitle": "UML sequence diagram (reference interpreter execution) + trace diagram (side-table lookup)",
        "legend": ["UML sequence", "trace diagram"],
        "a": "A. Reference interpreter execution: UML sequence diagram",
        "run": "Run",
        "vm": "Vm",
        "exec": "Exec",
        "eval": "Eval",
        "place": "Place",
        "m0": "run(fn, args, maxSteps)",
        "m1": "execList(stmts)",
        "m2": "evalS / evalInto",
        "m3": "read/write · raise(trap)",
        "m4": "ctl · trap",
        "m5": "Outcome (trap · value · steps · data)",
        "m6": "format(frames)",
        "m7": "location string",
        "noteA": "Vm.raise records the first trap; Exec / Eval return early when v.trap is set; after receiving Outcome, Run formats the call chain through Place.",
        "b": "B. Observability: trace diagram (side-table lookup)",
        "lane_ref": "ref",
        "lane_rv": "rv32 / native",
        "lane_prof": "phx prof",
        "r0": "trap",
        "r1": "Vm.fnStack / lineStack",
        "r2": "Place.format",
        "r3": "Main.f line 3 (called from Main.main line 9)",
        "v0": "PC",
        "v1": "Symbols.where",
        "v2": "Symbols.trapSite",
        "v3": "Place.format",
        "v4": "same location format",
        "p0": "sample(profile, pc)",
        "p1": "Symbols.sample",
        "p2": "per-function / per-line counts",
        "p3": "deterministic",
        "noteB": "Side tables: Translate.Out (funcAddr / frames / lineAddr / lineVal) + Wasm Func.name + ref/Vm stacks; debug information never enters Wasm / image bytes and is reconstructed only on a trap.",
        "footer": "The reference interpreter and native/emulated paths share one location format; Symbols reads side tables, Place only formats frames; phx prof counts instructions deterministically.",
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

    title_size = 35 if lang == "zh" else 31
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

    def box(cid, value, x, y, w, h, parent, stroke, fill="#ffffff", font=8.8, align="center"):
        style = (
            f"rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align={align};verticalAlign=middle;spacing=4;strokeWidth=1.4;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    def lifeline(cid, value, x, parent):
        style = (
            "shape=umlLifeline;perimeter=lifelinePerimeter;whiteSpace=wrap;html=1;container=1;dropTarget=0;"
            "collapsible=0;recursiveResize=0;outlineConnect=0;portConstraint=eastwest;size=40;"
            f"fillColor={GREEN_FILL};strokeColor={GREEN};fontFamily={FONT};fontSize=10;fontStyle=1;fontColor={INK};"
        )
        vertex(cid, value, style, x, 55, 100, 430, parent)

    # header
    vertex("title", t["title"], title_style, 60, 20, 1280, 48)
    vertex("subtitle", t["subtitle"], sub_style, 60, 70, 1280, 24)
    for i, (fill, stroke) in enumerate([(GREEN_FILL, GREEN), (BLUE_FILL, BLUE)]):
        yy = 34 + i * 18
        vertex(f"lg{i}s", "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;", 1360, yy, 20, 10)
        vertex(f"lg{i}t", t["legend"][i], small_style, 1388, yy - 4, 360, 18)

    # A: sequence
    container("bA", t["a"], 60, 115, 1680, 520, stroke=GREEN)
    lifeline("run", t["run"], 100, "bA")
    lifeline("vm", t["vm"], 420, "bA")
    lifeline("exec", t["exec"], 740, "bA")
    lifeline("eval", t["eval"], 1060, "bA")
    lifeline("place", t["place"], 1380, "bA")
    top, hh = 55, 430
    def frac(y): return round((y - top) / hh, 4)
    ms = [
        ("run", "vm", 115, t["m0"], False, 1, 0),
        ("vm", "exec", 165, t["m1"], False, 1, 0),
        ("exec", "eval", 215, t["m2"], False, 1, 0),
        ("eval", "vm", 265, t["m3"], False, 0, 1),
        ("exec", "vm", 315, t["m4"], False, 0, 1),
        ("vm", "run", 365, t["m5"], True, 0, 1),
        ("run", "place", 415, t["m6"], False, 1, 0),
        ("place", "run", 455, t["m7"], True, 0, 1),
    ]
    for i, (src, dst, y, label, ret, ex, en) in enumerate(ms):
        style = (
            "html=1;verticalAlign=bottom;endArrow=" + ("open" if ret else "block") + ";curved=0;rounded=0;"
            f"exitX={ex};exitY={frac(y)};entryX={en};entryY={frac(y)};"
            + ("dashed=1;strokeColor=#999999;fontColor=#999999;" if ret else f"strokeColor={GREEN};fontColor={INK};")
            + f"fontFamily={FONT};fontSize=8.7;labelBackgroundColor=#f3f0e8;"
        )
        edge(f"msg{i}", src, dst, style, label)
    vertex("noteA", t["noteA"], text_style + "fontSize=9.4;", 34, 490, 1600, 22, "bA")

    # B: trace
    container("bB", t["b"], 60, 660, 1680, 360, stroke=BLUE)
    lanes = [
        ("lane_ref", [("r0", 180), ("r1", 330), ("r2", 300), ("r3", 460)], BLUE),
        ("lane_rv", [("v0", 120), ("v1", 250), ("v2", 250), ("v3", 160), ("v4", 300)], BLUE),
        ("lane_prof", [("p0", 230), ("p1", 200), ("p2", 340), ("p3", 220)], BLUE),
    ]
    for li, (lane_key, nodes, stroke) in enumerate(lanes):
        y = 48 + li * 88
        box(f"lane{li}", t[lane_key], 24, y, 150, 62, "bB", stroke=stroke, fill=BLUE_FILL, font=8.8, align="left")
        x = 190
        for j, (key, w) in enumerate(nodes):
            box(f"n{li}_{j}", t[key], x, y, w, 62, "bB", stroke=stroke, fill="#ffffff", font=8.2)
            if j < len(nodes) - 1:
                # arrows are added after all nodes for this lane; store geometry in vertical order
                pass
            x += w + 16
    # arrows between adjacent nodes in each lane
    for li, (_, nodes, _) in enumerate(lanes):
        for j in range(len(nodes) - 1):
            edge(f"e_lane{li}_{j}", f"n{li}_{j}", f"n{li}_{j+1}",
                 f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={BLUE};strokeWidth=1.4;exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;")
    vertex("noteB", t["noteB"], text_style + "fontSize=9.3;", 34, 318, 1600, 26, "bB")

    vertex("footer", t["footer"], text_style + "fontSize=9.4;", 60, 1032, 1680, 24)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-10-reference-observability-{lang}" name="10 Reference Interpreter and Observability ({lang})">
    <mxGraphModel dx="1800" dy="1065" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0" background="{SAND_FILL}">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{chr(10).join("        " + c for c in cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    out = SRC / f"10-reference-interpreter-and-observability.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
