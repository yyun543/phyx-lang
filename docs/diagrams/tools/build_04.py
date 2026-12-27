#!/usr/bin/env python3
"""Generate diagram 04 (Chinese and English): UML class diagram + UML activity diagram."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 1050

TEXT = {
    "zh": {
        "title": "检查器：类型系统与声明",
        "subtitle": "UML class diagram（State / Tys / Tir / 类型定义） + UML activity diagram（Decls 阶段顺序）",
        "legend": ["UML class diagram", "UML activity diagram"],
        "a": "A. 类型系统与状态：UML class diagram",
        "state": "State.State\nstrs: Strs.Strs · ast: Ast.Ast\ntys: Tys.Tys · tir: Tir.Tir\nmods: [*]ModInfo · items: [*]ItemInfo\ntypeAsts: [*]TypeAst · decls: [*]Decl\nctxs: [*]Ctx · fnCtx: [*]i32 · resolved: [*]Resolved",
        "strs": "Strs.Strs\nsymbols: bytes → i32\nintern · copy · eq",
        "ast": "Ast.Ast\nmodules · items · exprs\nstmts · types · patterns\nlists · args · arms",
        "tys": "Tys.Tys\ntys: [*]Ty · lists: [*]i32\nstructs/enums/variants\nfieldNames/fieldTys: [*]i32\nkeys: StrMap(i32)",
        "tir": "Tir.Tir\nexprs · pats · stmts · args · arms\nfns · globals · cvals · lists\nstrings · strBase · dataEnd\ntable · pages · stackTop · maxPages",
        "state_methods": "new · newCtx · pushScope / popScope · err",
        "tys_methods": "new · array · slice · struct · enum · fn\nkind · elem · fieldTy · variantFieldTy",
        "ty": "Ty\nk: i32 · a: i32\nb: i32 · n: i32",
        "structdef": "StructDef\nname · start · n\ndefined",
        "enumdef": "EnumDef\nname · start · n\ndefined",
        "variantdef": "VariantDef\nname · start · n",
        "noteA": "Tys 的类型表 intern：同一个类型只存一份，类型号相等 ⇔ 结构相同；State 聚合全部 pool；类型定义先声明后填字段，所以支持互递归引用。",
        "b": "B. 声明/检查顺序：UML activity diagram",
        "start": "start",
        "actions": [
            "1–2 Register\nregister modules · items · Tir.Fn shells",
            "3–4 Define\ntypes / fields / variants · signatures",
            "5–6 Populate\nmodule vars · constants",
            "7 Check bodies\nCheckStmt → CheckExpr / CheckCall",
            "8–9 Finalize\naddress rules · memory layout",
        ],
        "end": "end",
        "noteB": "declare = 1–6 · check = 1–9 · stub skips function bodies. 顺序固定，决定诊断先后与分配顺序（函数体最多收集一条错误）。",
        "footer": "Tys / Tir / Ast / Strs 均由 State 聚合；Decls 编排声明阶段，CheckExpr / CheckStmt / CheckCall 构造 Tir，Flow / Cover / ConstEval 做纯分析。",
    },
    "en": {
        "title": "Checker: Type System and Declarations",
        "subtitle": "UML class diagram (State / Tys / Tir / type definitions) + UML activity diagram (Decls phase order)",
        "legend": ["UML class diagram", "UML activity diagram"],
        "a": "A. Type system and state: UML class diagram",
        "state": "State.State\nstrs: Strs.Strs · ast: Ast.Ast\ntys: Tys.Tys · tir: Tir.Tir\nmods: [*]ModInfo · items: [*]ItemInfo\ntypeAsts: [*]TypeAst · decls: [*]Decl\nctxs: [*]Ctx · fnCtx: [*]i32 · resolved: [*]Resolved",
        "strs": "Strs.Strs\nsymbols: bytes → i32\nintern · copy · eq",
        "ast": "Ast.Ast\nmodules · items · exprs\nstmts · types · patterns\nlists · args · arms",
        "tys": "Tys.Tys\ntys: [*]Ty · lists: [*]i32\nstructs/enums/variants\nfieldNames/fieldTys: [*]i32\nkeys: StrMap(i32)",
        "tir": "Tir.Tir\nexprs · pats · stmts · args · arms\nfns · globals · cvals · lists\nstrings · strBase · dataEnd\ntable · pages · stackTop · maxPages",
        "state_methods": "new · newCtx · pushScope / popScope · err",
        "tys_methods": "new · array · slice · struct · enum · fn\nkind · elem · fieldTy · variantFieldTy",
        "ty": "Ty\nk: i32 · a: i32\nb: i32 · n: i32",
        "structdef": "StructDef\nname · start · n\ndefined",
        "enumdef": "EnumDef\nname · start · n\ndefined",
        "variantdef": "VariantDef\nname · start · n",
        "noteA": "Tys interns the type table: one representation per type, and equal type ids ⇔ equal structure. State aggregates all pools; declarations create type shells before filling fields, enabling mutual references.",
        "b": "B. Declaration/check order: UML activity diagram",
        "start": "start",
        "actions": [
            "1–2 Register\nregister modules · items · Tir.Fn shells",
            "3–4 Define\ntypes / fields / variants · signatures",
            "5–6 Populate\nmodule vars · constants",
            "7 Check bodies\nCheckStmt → CheckExpr / CheckCall",
            "8–9 Finalize\naddress rules · memory layout",
        ],
        "end": "end",
        "noteB": "declare = 1–6 · check = 1–9 · stub skips function bodies. Order is fixed and determines diagnostic order and allocation order (at most one error per function body).",
        "footer": "State aggregates Tys / Tir / Ast / Strs; Decls orchestrates declaration phases, CheckExpr / CheckStmt / CheckCall build Tir, Flow / Cover / ConstEval do pure analysis.",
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

    def uml_class(cid, name, attrs, methods, x, y, w, h, parent="bA"):
        # UML class: name compartment / attributes / operations, with separator lines.
        if attrs.startswith(name + "\n"):
            attrs = attrs[len(name) + 1:]
        header = 26
        attr_h = int(h * 0.60)
        method_y = header + attr_h + 2
        method_h = h - method_y - 2
        style = (
            f"swimlane;startSize={header};rounded=0;whiteSpace=wrap;html=1;fillColor={GOLD_FILL};strokeColor={GOLD};"
            f"fontFamily={FONT};fontSize=9.4;fontStyle=1;align=center;verticalAlign=top;container=1;collapsible=0;pointerEvents=0;"
        )
        vertex(cid, name, style, x, y, w, h, parent)
        vertex(f"{cid}_attrs", attrs, text_style + "fontSize=8.1;", 6, header + 2, w - 12, attr_h - 3, cid)
        vertex(f"{cid}_sep", "", f"line;strokeWidth=1;strokeColor={GOLD};fillColor=none;", 1, header + attr_h, w - 2, 1, cid)
        vertex(f"{cid}_methods", methods, text_style + "fontSize=8.1;", 6, method_y, w - 12, method_h, cid)

    def action(cid, value, x, y, w, h, parent="bB"):
        style = (
            f"rounded=1;arcSize=24;whiteSpace=wrap;html=1;fillColor={BLUE_FILL};strokeColor={BLUE};"
            f"fontFamily={FONT};fontSize=8.9;fontColor={INK};align=center;verticalAlign=middle;spacing=5;strokeWidth=1.5;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    # header
    vertex("title", t["title"], title_style, 60, 20, 1280, 48)
    vertex("subtitle", t["subtitle"], sub_style, 60, 70, 1280, 24)
    for i, (fill, stroke) in enumerate([(GOLD_FILL, GOLD), (BLUE_FILL, BLUE)]):
        yy = 34 + i * 18
        vertex(f"lg{i}s", "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;", 1360, yy, 20, 10)
        vertex(f"lg{i}t", t["legend"][i], small_style, 1388, yy - 4, 360, 18)

    # A: class diagram
    container("bA", t["a"], 60, 115, 1120, 800, stroke=GOLD)
    uml_class("state", "State.State", t["state"], t["state_methods"], 300, 42, 520, 165)
    # pools
    pools = [("strs", "Strs.Strs", t["strs"], "new"), ("ast", "Ast.Ast", t["ast"], "new"), ("tys", "Tys.Tys", t["tys"], t["tys_methods"]), ("tir", "Tir.Tir", t["tir"], "new · tyOf")]
    for i, (cid, name, attrs, methods) in enumerate(pools):
        uml_class(cid, name, attrs, methods, 24 + i * 274, 260, 250, 160)
    # Tys definitions row
    defs = [("ty", "Ty", t["ty"], "—"), ("structdef", "StructDef", t["structdef"], "—"), ("enumdef", "EnumDef", t["enumdef"], "—"), ("variantdef", "VariantDef", t["variantdef"], "—")]
    for i, (cid, name, attrs, methods) in enumerate(defs):
        uml_class(cid, name, attrs, methods, 24 + i * 274, 510, 250, 130)
    # composition: pools -> State (diamond at State)
    ag = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=diamondThin;endFill=1;strokeColor={GOLD};strokeWidth=1.5;"
    for i, (cid, _, _, _) in enumerate(pools):
        edge(f"e_own_{cid}", cid, "state", ag + f"exitX=0.5;exitY=0;exitDx=0;exitDy=0;entryX={0.15 + i * 0.233};entryY=1;entryDx=0;entryDy=0;")
    # composition: definitions -> Tys
    for i, (cid, _, _, _) in enumerate(defs):
        edge(f"e_def_{cid}", cid, "tys", ag + f"exitX=0.5;exitY=0;exitDx=0;exitDy=0;entryX={0.15 + i * 0.233};entryY=1;entryDx=0;entryDy=0;")
    vertex("noteA", t["noteA"], text_style + "fontSize=9.4;", 34, 675, 1040, 80, "bA")

    # B: activity diagram
    container("bB", t["b"], 1210, 115, 530, 800, stroke=BLUE)
    # start node
    vertex("start", "", f"ellipse;html=1;fillColor={INK};strokeColor={INK};", 390, 46, 20, 20, "bB")
    # action nodes
    for i, txt in enumerate(t["actions"]):
        action(f"act{i}", txt, 24, 100 + i * 105, 482, 78, "bB")
    # end node
    vertex("end", "", f"ellipse;html=1;fillColor={INK};strokeColor={INK};", 390, 650, 20, 20, "bB")
    ae = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={BLUE};strokeWidth=1.7;exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;"
    edge("e_start", "start", "act0", ae)
    for i in range(4):
        edge(f"e_act{i}", f"act{i}", f"act{i+1}", ae)
    edge("e_end", "act4", "end", ae)
    vertex("noteB", t["noteB"], text_style + "fontSize=9.4;", 34, 690, 462, 90, "bB")

    vertex("footer", t["footer"], text_style + "fontSize=9.6;", 60, 950, 1680, 24)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-04-checker-types-{lang}" name="04 Checker Type System and Declarations ({lang})">
    <mxGraphModel dx="1800" dy="1050" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0" background="{SAND_FILL}">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{chr(10).join("        " + c for c in cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    out = SRC / f"04-checker-type-system-and-declarations.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
