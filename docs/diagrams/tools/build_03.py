#!/usr/bin/env python3
"""Generate diagram 03 (Chinese and English): artifact dataflow + AST object graph."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 950

TEXT = {
    "zh": {
        "title": "前端：语法与模块展开",
        "subtitle": "dataflow（Source → Expanded） + AST pool 的 UML object graph",
        "legend": ["artifact dataflow", "AST pool / object graph"],
        "a": "A. 前端数据流：Source → Tokens → ParsedModule → Expanded",
        "nodes": [
            "Source\n.phx files\nphx.json",
            "Tokens[]\nkind · code · text\nline number",
            "ParsedModule\nAst.Module\npool indices",
            "Expanded\nModuleAst\naliases · origin",
        ],
        "edges": ["Lex", "Parse", "Expand"],
        "noteA": "Expand: template module Vec(T, N) → each use clones + substitutes → Expanded (e.g. use IntVec = Vec(i32, 16)); aliases and origin are stored on the Expanded object.",
        "b": "B. AST pool 的对象图（UML object diagram）",
        "module": "m: Ast.Module\nname = \"main\" · file = \"Main.phx\"\nisTemplate = false\nitems = (start, n)",
        "fn": "fn: Item.Fn\nname = \"main\"\npub = true · pure = false\nbody = (start, n)",
        "let": "let: Stmt.Let\nname = \"x\"\ntype = ty_id\nexpr = expr_id",
        "call": "call: Expr.Call\ntype = ty_id\ncallee = expr_id\nargs = (start, n)",
        "name": "name: Expr.Name\nsym = \"main\"",
        "arg": "arg: Expr.Int\nbits = 1",
        "strs": "Strs.Strs（symbol interning）\nintern(bytes) → i32\nname / string / path segment\nequal bytes ⇒ equal symbol",
        "noteB": "Pools: ast.modules[] · ast.items[] · ast.stmts[] · ast.exprs[] · ast.lists[]。字段值是 i32 下标或 (start, n) 范围；缺失 = -1；没有递归类型或指针。",
        "footer": "ParsedModule = Ast.Module；Expand 产出的 Expanded 才是 ModuleAst；对象图中的下标都指向 Ast 的 pool。sema 从 Expanded 开始，前端不保存类型或所有权结论。",
    },
    "en": {
        "title": "Frontend: Syntax and Module Expansion",
        "subtitle": "Dataflow (Source → Expanded) + UML object graph of AST pools",
        "legend": ["artifact dataflow", "AST pool / object graph"],
        "a": "A. Frontend dataflow: Source → Tokens → ParsedModule → Expanded",
        "nodes": [
            "Source\n.phx files\nphx.json",
            "Tokens[]\nkind · code · text\nline number",
            "ParsedModule\nAst.Module\npool indices",
            "Expanded\nModuleAst\naliases · origin",
        ],
        "edges": ["Lex", "Parse", "Expand"],
        "noteA": "Expand: template module Vec(T, N) → each use clones + substitutes → Expanded (e.g. use IntVec = Vec(i32, 16)); aliases and origin are stored on the Expanded object.",
        "b": "B. Object graph of AST pools (UML object diagram)",
        "module": "m: Ast.Module\nname = \"main\" · file = \"Main.phx\"\nisTemplate = false\nitems = (start, n)",
        "fn": "fn: Item.Fn\nname = \"main\"\npub = true · pure = false\nbody = (start, n)",
        "let": "let: Stmt.Let\nname = \"x\"\ntype = ty_id\nexpr = expr_id",
        "call": "call: Expr.Call\ntype = ty_id\ncallee = expr_id\nargs = (start, n)",
        "name": "name: Expr.Name\nsym = \"main\"",
        "arg": "arg: Expr.Int\nbits = 1",
        "strs": "Strs.Strs (symbol interning)\nintern(bytes) → i32\nname / string / path segment\nequal bytes ⇒ equal symbol",
        "noteB": "Pools: ast.modules[] · ast.items[] · ast.stmts[] · ast.exprs[] · ast.lists[]. Fields are i32 indices or (start, n) ranges; absent = -1; no recursive types or pointers.",
        "footer": "ParsedModule = Ast.Module; Expanded is the ModuleAst consumed by sema; every index in the object graph points into Ast pools. The frontend does not store type or ownership conclusions.",
    },
}

FONT = "Helvetica"
INK = "#161a17"
MUTED = "#454b46"
GREEN = "#0f5a43"
GREEN_FILL = "#e7f4ee"
SAND = "#f3f0e8"
SAND_FILL = "#fbfaf6"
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

    def box(cid, value, x, y, w, h, parent, stroke, fill="#ffffff", font=9, align="left"):
        style = (
            f"rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align={align};verticalAlign=middle;spacing=5;strokeWidth=1.5;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    # header
    vertex("title", t["title"], title_style, 60, 20, 1280, 48)
    vertex("subtitle", t["subtitle"], sub_style, 60, 70, 1280, 24)
    for i, (fill, stroke) in enumerate([(GREEN_FILL, GREEN), (GOLD_FILL, GOLD)]):
        yy = 34 + i * 18
        vertex(f"lg{i}s", "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;", 1360, yy, 20, 10)
        vertex(f"lg{i}t", t["legend"][i], small_style, 1388, yy - 4, 360, 18)

    # A: dataflow
    container("bA", t["a"], 60, 115, 1680, 190, stroke=GREEN)
    for i, txt in enumerate(t["nodes"]):
        box(f"a{i}", txt, 170 + i * 360, 42, 260, 78, "bA", stroke=GREEN, fill=GREEN_FILL, font=8.8, align="center")
    ae = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={GREEN};strokeWidth=1.8;exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;fontSize=9;fontColor={MUTED};labelBackgroundColor=#f3f0e8;"
    for i, label in enumerate(t["edges"]):
        edge(f"e_a{i}", f"a{i}", f"a{i+1}", ae, label)
    vertex("noteA", t["noteA"], text_style + "fontSize=9.6;", 34, 136, 1600, 36, "bA")

    # B: object graph
    container("bB", t["b"], 60, 335, 1680, 560, stroke=GOLD)
    # row 1
    for i, key in enumerate(["module", "fn", "let", "call"]):
        box(key, t[key], 81 + i * 380, 65, 330, 130, "bB", stroke=GOLD, fill=GOLD_FILL, font=9.1, align="left")
    # row 2 leaves
    box("name", t["name"], 820, 250, 330, 110, "bB", stroke=GOLD, fill="#ffffff", font=9.2, align="center")
    box("arg", t["arg"], 1200, 250, 330, 110, "bB", stroke=GOLD, fill="#ffffff", font=9.2, align="center")
    og = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=open;endFill=0;strokeColor={GOLD};strokeWidth=1.6;fontSize=8.6;fontColor={MUTED};labelBackgroundColor=#f3f0e8;"
    edge("e_m_fn", "module", "fn", og + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "items")
    edge("e_fn_let", "fn", "let", og + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "body")
    edge("e_let_call", "let", "call", og + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "expr")
    edge("e_call_name", "call", "name", og + "exitX=0.25;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;", "callee")
    edge("e_call_arg", "call", "arg", og + "exitX=0.75;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;", "arg[0]")
    box("strs", t["strs"], 81, 405, 430, 95, "bB", stroke=GOLD, fill=GOLD_FILL, font=9, align="left")
    vertex("noteB", t["noteB"], text_style + "fontSize=9.4;", 550, 410, 1120, 70, "bB")

    vertex("footer", t["footer"], text_style + "fontSize=9.8;", 60, 920, 1680, 22)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-03-frontend-syntax-module-{lang}" name="03 Frontend Syntax and Module Expansion ({lang})">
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
    out = SRC / f"03-frontend-syntax-and-module-expansion.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
