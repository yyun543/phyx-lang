#!/usr/bin/env python3
"""Generate diagram 12 (Chinese and English): standard library component dependency diagram."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 900

TEXT = {
    "zh": {
        "title": "标准库与可选库",
        "subtitle": "UML component dependency diagram：std/ 模块依赖 + library/ root modules",
        "legend": ["std/ component", "library/ optional root module", "dependency"],
        "a": "std/ 与 library/：组件依赖与 API",
        "std": "«package» std/（复制到项目的 std/）",
        "text": "«component»\nText\nappend · concat · eq · split\nparseInt · fromInt · valid",
        "result": "«component»\nResult(T, E)\nR { Ok(T), Err(E) }",
        "bytes": "«component»\nBytes\nread32 · put* · uleb/sleb\nhex · hex0x",
        "json": "«component»\nJson\nparse · item · field · int\nunescape · quote · canon",
        "intmap": "«component»\nIntMap(V)\nnew · put · get · has · remove\nsize · iteration",
        "strmap": "«component»\nStrMap(V)\nnew · put · get · has · remove\nsize · iteration",
        "blake2s": "«component»\nBlake2s\nHasher · init/initKeyed\nupdate · final · hash",
        "sha256": "«component»\nSha256\nhash(data, from, to) → [32]u8",
        "std_note": "std/ 不自动搜索：把所用模块复制到项目 std/，再 use Text = std/Text；模块间只用实际的 use 依赖（当前 Bytes/Json → Text）。",
        "lib": "«package» library/（project root）",
        "int64": "«component»\nInt64.phx\ni64 / u64 operations",
        "float64": "«component»\nFloat64.phx\nf64 operations",
        "lib_note": "i64/u64/f64 运算由编译器展开为对项目根模块 Int64.phx / Float64.phx 的调用；使用时复制到项目根目录，保持文件名不变。",
        "footer": "没有 package manager，也没有自动 std 搜索路径；依赖通过复制文件和显式 use 表达。库函数 API 以 lang/compiler/std/*.phx 与 lang/library/*.phx 为准。",
    },
    "en": {
        "title": "Standard Library and Optional Libraries",
        "subtitle": "UML component dependency diagram: std/ module dependencies + library/ root modules",
        "legend": ["std/ component", "library/ optional root module", "dependency"],
        "a": "std/ and library/: component dependencies and APIs",
        "std": "«package» std/ (copy into project std/)",
        "text": "«component»\nText\nappend · concat · eq · split\nparseInt · fromInt · valid",
        "result": "«component»\nResult(T, E)\nR { Ok(T), Err(E) }",
        "bytes": "«component»\nBytes\nread32 · put* · uleb/sleb\nhex · hex0x",
        "json": "«component»\nJson\nparse · item · field · int\nunescape · quote · canon",
        "intmap": "«component»\nIntMap(V)\nnew · put · get · has · remove\nsize · iteration",
        "strmap": "«component»\nStrMap(V)\nnew · put · get · has · remove\nsize · iteration",
        "blake2s": "«component»\nBlake2s\nHasher · init/initKeyed\nupdate · final · hash",
        "sha256": "«component»\nSha256\nhash(data, from, to) → [32]u8",
        "std_note": "std/ is not searched automatically: copy the modules you use into project std/ and import with use Text = std/Text; module edges are the actual use dependencies (currently Bytes/Json → Text).",
        "lib": "«package» library/ (project root)",
        "int64": "«component»\nInt64.phx\ni64 / u64 operations",
        "float64": "«component»\nFloat64.phx\nf64 operations",
        "lib_note": "i64/u64/f64 operators are expanded by the compiler into calls to root modules Int64.phx / Float64.phx; copy them to the project root with the same file names.",
        "footer": "No package manager and no automatic std search path; dependencies are expressed by copying files and explicit use. The authoritative APIs are lang/compiler/std/*.phx and lang/library/*.phx.",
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

    def container(cid, title, x, y, w, h, stroke, fill=SAND, parent="1"):
        style = (
            f"swimlane;startSize=30;rounded=1;arcSize=6;whiteSpace=wrap;html=1;"
            f"fillColor={fill};strokeColor={stroke};fontFamily={FONT};fontSize=13;fontStyle=1;"
            f"fontColor={INK};verticalAlign=top;align=left;spacingLeft=14;container=1;collapsible=0;pointerEvents=0;"
        )
        vertex(cid, title, style, x, y, w, h, parent)

    def component(cid, key, x, y, w, h, parent, fill=GREEN_FILL, stroke=GREEN):
        style = (
            f"shape=component;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize=8.8;fontColor={INK};align=center;verticalAlign=middle;spacing=4;strokeWidth=1.4;"
        )
        vertex(cid, t[key], style, x, y, w, h, parent)

    # header
    vertex("title", t["title"], title_style, 60, 20, 1280, 48)
    vertex("subtitle", t["subtitle"], sub_style, 60, 70, 1280, 24)
    for i, (fill, stroke) in enumerate([(GREEN_FILL, GREEN), (GOLD_FILL, GOLD), (BLUE_FILL, BLUE)]):
        yy = 34 + i * 18
        vertex(f"lg{i}s", "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;", 1360, yy, 20, 10)
        vertex(f"lg{i}t", t["legend"][i], small_style, 1388, yy - 4, 360, 18)

    container("bA", t["a"], 60, 115, 1680, 700, stroke=GREEN)
    container("stdG", t["std"], 24, 45, 1180, 600, stroke=GREEN, fill="#fbfaf6", parent="bA")
    # std modules
    component("text", "text", 36, 48, 270, 82, "stdG")
    component("result", "result", 340, 48, 240, 82, "stdG")
    component("bytes", "bytes", 36, 158, 270, 82, "stdG")
    component("json", "json", 340, 158, 270, 82, "stdG")
    component("intmap", "intmap", 36, 270, 270, 82, "stdG")
    component("strmap", "strmap", 340, 270, 270, 82, "stdG")
    component("blake2s", "blake2s", 36, 382, 270, 82, "stdG")
    component("sha256", "sha256", 340, 382, 270, 82, "stdG")
    # dependency edges: Bytes/Json -> Text
    de = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={BLUE};strokeWidth=1.6;fontSize=8.5;fontColor={MUTED};labelBackgroundColor=#f3f0e8;"
    edge("e_bytes_text", "bytes", "text", de + "exitX=0.5;exitY=0;exitDx=0;exitDy=0;entryX=0.5;entryY=1;entryDx=0;entryDy=0;", "Text")
    edge("e_json_text", "json", "text", de + "exitX=0;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;", "Text.Parsed")
    vertex("std_note", t["std_note"], text_style + "fontSize=9.4;", 36, 505, 1100, 70, "stdG")
    container("libG", t["lib"], 1220, 45, 440, 160, stroke=GOLD, fill="#fbfaf6", parent="bA")
    component("int64", "int64", 20, 45, 200, 75, "libG", fill=GOLD_FILL, stroke=GOLD)
    component("float64", "float64", 240, 45, 180, 75, "libG", fill=GOLD_FILL, stroke=GOLD)
    vertex("lib_note", t["lib_note"], text_style + "fontSize=9.3;", 1220, 235, 410, 90, "bA")
    vertex("footer", t["footer"], text_style + "fontSize=9.5;", 60, 848, 1680, 26)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-12-standard-library-{lang}" name="12 Standard Library and Optional Libraries ({lang})">
    <mxGraphModel dx="1800" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0" background="{SAND_FILL}">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{chr(10).join("        " + c for c in cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    out = SRC / f"12-standard-library-and-optional-libraries.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
