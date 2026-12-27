#!/usr/bin/env python3
"""Generate diagram 05 (Chinese and English): UML state machine + decision tables."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 940

TEXT = {
    "zh": {
        "title": "检查器：所有权、独占访问与纯函数",
        "subtitle": "UML state machine（[*]T 所有权生命周期） + decision tables（exclusive access / pure functions）",
        "legend": ["UML state machine", "decision tables"],
        "a": "A. [*]T 所有权：UML state machine",
        "owned": "Owned\n变量拥有 buffer\nuse · move · vec.copy → new owner",
        "moved": "Moved\n已 move，无所有权\nuse → reject: was moved",
        "released": "Released\nbuffer 已释放\noverwrite / scope exit",
        "copy_note": "vec.copy(a) →\nnew independent owner",
        "moved_note": "use while Moved\n→ reject: was moved",
        "loop_note": "循环流：Ctx.moved · Ctx.frames(entry / firstInner / breaks) · carried()\n进入循环保存 moved 快照；循环内新增的 move 必须在下一轮前重新赋值；break 合并 moved。\nfor / try / match 使用同一套 move-flow 规则。",
        "b": "B. 决策表：exclusive access / pure functions",
        "t1": "B1. exclusive access — CheckCall.args / Flow.overlaps",
        "h1": ["Case", "mut arg?", "same root", "overlap", "result"],
        "r1": [
            ["bump(mut p.a, mut p.b)", "yes / yes", "yes", "no", "allow"],
            ["bump(mut p.a, mut p.a)", "yes / yes", "yes", "yes", "reject: exclusive access"],
            ["scale(mut v, v.x)", "yes / read-only scalar", "yes", "no (copied)", "allow"],
            ["bump(mut a[i], mut a[j])", "yes / yes", "yes", "yes (STEP_ANY)", "reject"],
            ["global passed by address", "yes / by address", "yes", "byAddr call graph", "Decls address rule"],
        ],
        "t2": "B2. pure functions / par — context decision table",
        "h2": ["Context", "module var", "extern fn", "non-pure fn", "pure fn"],
        "r2": [
            ["pure fn", "forbid", "forbid", "forbid", "allow"],
            ["par body", "forbid", "forbid", "forbid", "allow"],
            ["normal fn", "allow", "allow", "allow", "allow"],
        ],
        "note": "exclusive access：同一调用中 mut 实参的路径不得与其它按地址传入的实参重叠；只读标量先复制；变量下标/切片记为 STEP_ANY。纯函数规则由 CheckCall.resolvePath / call、CheckExpr 与 Decls 执行。",
        "footer": "[*]T 只有一个 owner；move 转移所有权，vec.copy 创建独立 owner，重新赋值回到 Owned，退出/覆盖释放（Moved 不释放）；未知使用在编译期拒绝。",
    },
    "en": {
        "title": "Checker: Ownership, Exclusive Access, and Pure Functions",
        "subtitle": "UML state machine of [*]T ownership + decision tables for exclusive access and pure functions",
        "legend": ["UML state machine", "decision tables"],
        "a": "A. [*]T ownership: UML state machine",
        "owned": "Owned\nvariable owns the buffer\nuse · move · vec.copy → new owner",
        "moved": "Moved\nafter move, no ownership\nuse → reject: was moved",
        "released": "Released\nbuffer released\noverwrite / scope exit",
        "copy_note": "vec.copy(a) →\nnew independent owner",
        "moved_note": "use while Moved\n→ reject: was moved",
        "loop_note": "Loop flow: Ctx.moved · Ctx.frames (entry / firstInner / breaks) · carried()\nEntering a loop saves a moved snapshot; a variable moved in the loop must be reassigned before the next iteration; break branches merge moved.\nfor / try / match use the same move-flow rules.",
        "b": "B. Decision tables: exclusive access / pure functions",
        "t1": "B1. exclusive access — CheckCall.args / Flow.overlaps",
        "h1": ["Case", "mut arg?", "same root", "overlap", "result"],
        "r1": [
            ["bump(mut p.a, mut p.b)", "yes / yes", "yes", "no", "allow"],
            ["bump(mut p.a, mut p.a)", "yes / yes", "yes", "yes", "reject: exclusive access"],
            ["scale(mut v, v.x)", "yes / read-only scalar", "yes", "no (copied)", "allow"],
            ["bump(mut a[i], mut a[j])", "yes / yes", "yes", "yes (STEP_ANY)", "reject"],
            ["global passed by address", "yes / by address", "yes", "byAddr call graph", "Decls address rule"],
        ],
        "t2": "B2. pure functions / par — context decision table",
        "h2": ["Context", "module var", "extern fn", "non-pure fn", "pure fn"],
        "r2": [
            ["pure fn", "forbid", "forbid", "forbid", "allow"],
            ["par body", "forbid", "forbid", "forbid", "allow"],
            ["normal fn", "allow", "allow", "allow", "allow"],
        ],
        "note": "Exclusive access: in one call a mut argument's path must not overlap any other argument passed by address; read-only scalars are copied; variable index/slice is STEP_ANY. Pure-function rules are enforced by CheckCall.resolvePath / call, CheckExpr, and Decls.",
        "footer": "[*]T has one owner; move transfers ownership, vec.copy creates an independent owner, reassignment returns to Owned, exit/overwrite releases (Moved does not release); invalid use is rejected at compile time.",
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
RED = "#a13d2d"
RED_FILL = "#f8e7e2"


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

    title_size = 35 if lang == "zh" else 30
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
            f"rounded={1 if rounded else 0};arcSize=22;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align={align};verticalAlign=middle;spacing=5;strokeWidth=1.5;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    def state(cid, value, x, y, w, h, parent, stroke=GREEN, fill=GREEN_FILL, font=9.4):
        style = (
            f"rounded=1;arcSize=18;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align=center;verticalAlign=middle;spacing=5;strokeWidth=1.8;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    # header
    vertex("title", t["title"], title_style, 60, 20, 1280, 48)
    vertex("subtitle", t["subtitle"], sub_style, 60, 70, 1280, 24)
    for i, (fill, stroke) in enumerate([(GREEN_FILL, GREEN), (BLUE_FILL, BLUE)]):
        yy = 34 + i * 18
        vertex(f"lg{i}s", "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;", 1360, yy, 20, 10)
        vertex(f"lg{i}t", t["legend"][i], small_style, 1388, yy - 4, 360, 18)

    # A: state machine
    container("bA", t["a"], 60, 115, 760, 760, stroke=GREEN)
    # initial / final
    vertex("init", "", f"ellipse;html=1;fillColor={INK};strokeColor={INK};", 170, 48, 20, 20, "bA")
    vertex("final", "", f"ellipse;html=1;fillColor={INK};strokeColor={INK};", 322, 680, 28, 28, "bA")
    # states
    state("owned", t["owned"], 60, 140, 230, 98, "bA")
    state("moved", t["moved"], 460, 140, 230, 98, "bA")
    state("released", t["released"], 220, 390, 230, 90, "bA")
    # transitions
    se = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={GREEN};strokeWidth=1.7;fontSize=8.8;fontColor={MUTED};labelBackgroundColor=#f3f0e8;"
    edge("e_init_owned", "init", "owned", se + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;")
    edge("e_owned_moved", "owned", "moved", se + "exitX=1;exitY=0.35;exitDx=0;exitDy=0;entryX=0;entryY=0.35;entryDx=0;entryDy=0;", "move a")
    edge("e_moved_owned", "moved", "owned", se + "exitX=0;exitY=0.65;exitDx=0;exitDy=0;entryX=1;entryY=0.65;entryDx=0;entryDy=0;", "a = ...")
    edge("e_owned_rel", "owned", "released", se + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.25;entryY=0;entryDx=0;entryDy=0;", "overwrite / exit")
    edge("e_moved_rel", "moved", "released", se + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.75;entryY=0;entryDx=0;entryDy=0;", "scope exit")
    edge("e_rel_final", "released", "final", se + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;", "release")
    # loop note
    box("loop", t["loop_note"], 24, 540, 280, 125, "bA", stroke=GOLD, fill=GOLD_FILL, font=8.8, align="left")

    # B: decision tables
    container("bB", t["b"], 850, 115, 890, 760, stroke=BLUE)
    # B1 table
    vertex("t1", t["t1"], text_style + "fontSize=9.8;", 24, 42, 842, 22, "bB")
    widths = [218, 116, 100, 150, 222]
    xs = [24, 250, 374, 482, 640]
    for j, htxt in enumerate(t["h1"]):
        box(f"h1_{j}", htxt, xs[j], 70, widths[j], 32, "bB", stroke=BLUE, fill=BLUE_FILL, font=8.6, rounded=False)
    for i, row in enumerate(t["r1"]):
        y = 108 + i * 38
        for j, text in enumerate(row):
            fill = GREEN_FILL if j == 4 and text.startswith("allow") else (RED_FILL if j == 4 and text.startswith("reject") else "#ffffff")
            stroke = GREEN if j == 4 and text.startswith("allow") else (RED if j == 4 and text.startswith("reject") else "#b8b3a6")
            box(f"r1_{i}_{j}", text, xs[j], y, widths[j], 32, "bB", stroke=stroke, fill=fill, font=8.3, rounded=False, align="left" if j == 0 else "center")
    # B2 table
    vertex("t2", t["t2"], text_style + "fontSize=9.8;", 24, 318, 842, 22, "bB")
    for j, htxt in enumerate(t["h2"]):
        box(f"h2_{j}", htxt, xs[j], 346, widths[j], 32, "bB", stroke=BLUE, fill=BLUE_FILL, font=8.6, rounded=False)
    for i, row in enumerate(t["r2"]):
        y = 384 + i * 38
        for j, text in enumerate(row):
            fill = GREEN_FILL if text.startswith("allow") else (RED_FILL if text.startswith("forbid") else (GOLD_FILL if j == 0 else "#ffffff"))
            stroke = GREEN if text.startswith("allow") else (RED if text.startswith("forbid") else (GOLD if j == 0 else "#b8b3a6"))
            box(f"r2_{i}_{j}", text, xs[j], y, widths[j], 32, "bB", stroke=stroke, fill=fill, font=8.5, rounded=False, align="center")
    vertex("note", t["note"], text_style + "fontSize=9.3;", 24, 535, 842, 90, "bB")
    vertex("footer", t["footer"], text_style + "fontSize=9.5;", 60, 905, 1680, 26)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-05-checker-ownership-{lang}" name="05 Checker Ownership Exclusive Access Pure Functions ({lang})">
    <mxGraphModel dx="1800" dy="940" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0" background="{SAND_FILL}">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{chr(10).join("        " + c for c in cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    out = SRC / f"05-checker-ownership-exclusive-access-and-pure-functions.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
