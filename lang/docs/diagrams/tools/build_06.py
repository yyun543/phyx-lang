#!/usr/bin/env python3
"""Generate diagram 06 (Chinese and English): byte-level memory layout + ABI."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 980

TEXT = {
    "zh": {
        "title": "IR、内存布局与 ABI",
        "subtitle": "byte-level memory layout：linear memory 分区 · 类型字节布局 · Wasm ABI word layout",
        "legend": ["linear memory regions", "type byte layout", "Wasm ABI"],
        "a": "A. Wasm 线性内存地址空间（page = 64 KiB；maxPages 默认 256 = 16 MiB；stackBytes 默认 64 KiB）",
        "segments": [
            "0–8\nunused\nno valid address",
            "module vars / aggregate constants\n[8, strBase)\ndata segment",
            "string literals\n[strBase, dataEnd)\nUTF-8 bytes",
            "Stack\n[dataEnd, stackTop)\nfixed stackBytes\ngrows down → SP = global 0",
            "Heap free lists\n[stackTop, stackTop+128)\n32 × 4B · k ≥ 4",
            "Heap buffers\n[stackTop+128, heapTop)\ngrows up → memory.grow\nHEAP = global 1",
            "unused pages\n[heapTop, memory.size)\nup to maxPages",
        ],
        "addrnote": "addresses grow →    stack grows toward lower addresses (SP starts at stackTop)   |   HEAP starts at stackTop+128 and grows up   |   memory.grow extends pages to the right",
        "noteA": "Layout reads Tys/Tir; Gen/Heap writes these regions. Stack overflow is checked at entry/prologue (SP < dataEnd); heap buffers and free-list heads are managed by gen/Heap; free by size class, no split/coalesce.",
        "b": "B. 类型字节布局：ir/Layout byte cells",
        "l1": "scalar i32\n4 bytes, little-endian",
        "l2": "[4]u8\nstride 1 byte; align 4",
        "l3": "struct\n{a: i32, b: i32, c: i32}\nfields in order",
        "l4": "enum with payload\n4B tag + max payload\n(tag at +0, payload +4)",
        "l5": "[*]T header\n12 bytes in stack frame\n+0 addr · +4 count · +8 k",
        "l6": "[]T / str\n8 bytes = two i32\n(address, length)\nnot storable",
        "noteB": "sizeOf / strideOf / align4 are the Layout interface; fields are 4-byte aligned; a scalar or simple enum is 4 bytes; a [*]T buffer itself is in the heap, only its 12-byte header is in the stack frame.",
        "c": "C. Wasm ABI: word layout of a call",
        "call_sig": "example: f(a: i32, s: str, p: Point, mut x: i32) -> Point",
        "w0": "hidden\nresult ptr",
        "w1": "a\nscalar point",
        "w2": "s.addr",
        "w3": "s.len",
        "w4": "p.addr",
        "w5": "x.addr",
        "noteC": "规则：scalar by value · aggregate / mut scalar by address · []T / str = two i32 (address,length) · aggregate return = hidden first pointer to result location · evaluation left-to-right · extern fn imports from host named Module.fn · exported functions are Module.fn (Main.main also main).",
        "footer": "规范：lang/spec/memory.md、abi.md；实现：ir/Tys → ir/Layout → gen/Gen + gen/Heap → wasm/Model；trap kinds 与 target 复用规则见 07/08。",
    },
    "en": {
        "title": "IR, Memory Layout, and ABI",
        "subtitle": "Byte-level memory layout: linear memory regions · type byte layout · Wasm ABI word layout",
        "legend": ["linear memory regions", "type byte layout", "Wasm ABI"],
        "a": "A. Wasm linear memory address space (page = 64 KiB; maxPages default 256 = 16 MiB; stackBytes default 64 KiB)",
        "segments": [
            "0–8\nunused\nno valid address",
            "module vars / aggregate constants\n[8, strBase)\ndata segment",
            "string literals\n[strBase, dataEnd)\nUTF-8 bytes",
            "Stack\n[dataEnd, stackTop)\nfixed stackBytes\ngrows down → SP = global 0",
            "Heap free lists\n[stackTop, stackTop+128)\n32 × 4B · k ≥ 4",
            "Heap buffers\n[stackTop+128, heapTop)\ngrows up → memory.grow\nHEAP = global 1",
            "unused pages\n[heapTop, memory.size)\nup to maxPages",
        ],
        "addrnote": "Addresses grow →    stack grows toward lower addresses (SP starts at stackTop)   |   HEAP starts at stackTop+128 and grows up   |   memory.grow extends pages to the right",
        "noteA": "Layout reads Tys/Tir; Gen/Heap writes these regions. Stack overflow is checked at entry/prologue (SP < dataEnd); heap buffers and free-list heads are managed by gen/Heap; free by size class, no splitting or coalescing.",
        "b": "B. Type byte layout: ir/Layout byte cells",
        "l1": "scalar i32\n4 bytes, little-endian",
        "l2": "[4]u8\nstride 1 byte; align 4",
        "l3": "struct\n{a: i32, b: i32, c: i32}\nfields in order",
        "l4": "enum with payload\n4B tag + max payload\n(tag at +0, payload +4)",
        "l5": "[*]T header\n12 bytes in stack frame\n+0 addr · +4 count · +8 k",
        "l6": "[]T / str\n8 bytes = two i32\n(address, length)\nnot storable",
        "noteB": "sizeOf / strideOf / align4 are the Layout interface; fields are 4-byte aligned; a scalar or simple enum is 4 bytes; a [*]T buffer itself is in the heap, only its 12-byte header is in the stack frame.",
        "c": "C. Wasm ABI: word layout of a call",
        "call_sig": "example: f(a: i32, s: str, p: Point, mut x: i32) -> Point",
        "w0": "hidden\nresult ptr",
        "w1": "a\nscalar point",
        "w2": "s.addr",
        "w3": "s.len",
        "w4": "p.addr",
        "w5": "x.addr",
        "noteC": "Rules: scalar by value · aggregate / mut scalar by address · []T / str = two i32 (address, length) · aggregate return = hidden first pointer to result location · evaluation left-to-right · extern fn imports from host named Module.fn · exported functions are Module.fn (Main.main also main).",
        "footer": "Normative: lang/spec/memory.md, abi.md. Implementation: ir/Tys → ir/Layout → gen/Gen + gen/Heap → wasm/Model; trap kinds and target reuse are detailed in 07/08.",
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
NEUTRAL = "#b8b3a6"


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

    def box(cid, value, x, y, w, h, parent, stroke, fill="#ffffff", font=8.6, align="center", rounded=True):
        style = (
            f"rounded={1 if rounded else 0};whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align={align};verticalAlign=middle;spacing=4;strokeWidth=1.4;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    def byte_cells(prefix, x, y, n, parent, fill=GOLD_FILL, stroke=GOLD):
        for i in range(n):
            box(f"{prefix}_{i}", "", x + i * 28, y, 28, 28, parent, stroke=stroke, fill=fill, font=8, rounded=False)

    # header
    vertex("title", t["title"], title_style, 60, 20, 1280, 48)
    vertex("subtitle", t["subtitle"], sub_style, 60, 70, 1280, 24)
    for i, (fill, stroke) in enumerate([(GREEN_FILL, GREEN), (GOLD_FILL, GOLD), (BLUE_FILL, BLUE)]):
        yy = 34 + i * 18
        vertex(f"lg{i}s", "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;", 1360, yy, 20, 10)
        vertex(f"lg{i}t", t["legend"][i], small_style, 1388, yy - 4, 360, 18)

    # A: linear memory
    container("bA", t["a"], 60, 115, 1680, 260, stroke=GREEN)
    widths = [80, 210, 180, 430, 150, 280, 302]
    xs = []
    x = 24
    for w in widths:
        xs.append(x)
        x += w
    colors = [(SAND, NEUTRAL), (GREEN_FILL, GREEN), (GREEN_FILL, GREEN), (GREEN_FILL, GREEN), (GOLD_FILL, GOLD), (GOLD_FILL, GOLD), ("#ffffff", NEUTRAL)]
    for i, txt in enumerate(t["segments"]):
        box(f"seg{i}", txt, xs[i], 52, widths[i], 84, "bA", stroke=colors[i][1], fill=colors[i][0], font=8.3)
    vertex("addrnote", t["addrnote"], text_style + "fontSize=9.8;", 34, 148, 1620, 26, "bA")
    vertex("noteA", t["noteA"], text_style + "fontSize=9.5;", 34, 180, 1600, 60, "bA")

    # B: type byte layouts
    container("bB", t["b"], 60, 405, 830, 520, stroke=GOLD)
    rows = [
        ("l1", [("+0", 4)]),
        ("l2", [("+0", 4)]),
        ("l3", [("+0", 4), ("+4", 4), ("+8", 4)]),
        ("l4", [("+0", 4), ("+4", 4)]),
        ("l5", [("+0", 4), ("+4", 4), ("+8", 4)]),
        ("l6", [("+0", 4), ("+4", 4)]),
    ]
    for i, (key, groups) in enumerate(rows):
        ry = 55 + i * 70
        box(f"bl{i}", t[key], 24, ry + 4, 220, 44, "bB", stroke=GOLD, fill=GOLD_FILL, font=8.5, align="center")
        for g, (off, n) in enumerate(groups):
            gx = 270 + g * 128
            vertex(f"off_{i}_{g}", off, text_style + "fontSize=8.2;", gx, ry, 110, 14, "bB")
            byte_cells(f"byte_{i}_{g}", gx, ry + 18, n, "bB")
    vertex("noteB", t["noteB"], text_style + "fontSize=9.2;", 34, 475, 760, 38, "bB")

    # C: ABI word layout
    container("bC", t["c"], 910, 405, 830, 520, stroke=BLUE)
    vertex("sig", t["call_sig"], text_style + "fontSize=9.6;", 34, 55, 760, 30, "bC")
    ww = [116, 116, 116, 116, 116, 116]
    wx = [24, 150, 276, 402, 528, 654]
    for i, key in enumerate(["w0", "w1", "w2", "w3", "w4", "w5"]):
        box(f"word{i}", t[key], wx[i], 105, 116, 72, "bC", stroke=BLUE, fill=BLUE_FILL, font=9.2)
    vertex("noteC", t["noteC"], text_style + "fontSize=9.3;", 34, 220, 760, 190, "bC")
    vertex("footer", t["footer"], text_style + "fontSize=9.7;", 60, 948, 1680, 22)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-06-ir-memory-layout-abi-{lang}" name="06 IR Memory Layout and ABI ({lang})">
    <mxGraphModel dx="1800" dy="980" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0" background="{SAND_FILL}">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{chr(10).join("        " + c for c in cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    out = SRC / f"06-ir-memory-layout-and-abi.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
