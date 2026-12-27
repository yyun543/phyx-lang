#!/usr/bin/env python3
"""Generate diagram 07 (Chinese and English): UML component diagram + allocator state machine."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 1035

TEXT = {
    "zh": {
        "title": "Wasm 生成与运行时",
        "subtitle": "UML component/artifact diagram（gen / wasm） + allocator state machine（gen/Heap）",
        "legend": ["UML component", "Wasm artifact", "allocator state machine"],
        "a": "A. 生成、验证、编码与执行：UML component diagram",
        "tir": "«artifact»\nTir\nchecked IR",
        "gen": "«component»\ngen/Gen\nTir → Wasm",
        "module": "«artifact»\nWasm.Module\nfunctions + memory",
        "validate": "«component»\nwasm/Validate\nstack/type check",
        "encode": "«component»\nwasm/Encode\nencode bytes",
        "wasm": "«artifact»\n.wasm\nbinary",
        "heap": "«component»\ngen/Heap\nallocator runtime",
        "interp": "«component»\nwasm/Interp\nexecute module",
        "trap": "«component»\nwasm/Trap\ncodes 1..8",
        "decode": "«component»\nwasm/Decode\nbytes → Module",
        "noteA": "Wasm.Module 是共同 artifact；Validate 检查 operand/control stack 后，Encode 生成 .wasm；Decode round-trip 回 Module；Interp 读取 Module，Trap 提供共享 trap codes。",
        "b": "B. gen/Heap：allocator state machine",
        "bump": "Bump\nHEAP = stackTop+128\nnew 2^k bytes",
        "grow": "MemoryGrow\nmemory.grow\n≥ current pages / 4",
        "oom": "OutOfMemory\ntrap: out of memory",
        "free": "FreeList[k]\n32 lists at stackTop+4*k\nbuffer = 2^k · k ≥ 4",
        "allocated": "Allocated\nbuffer in use\nno split · no coalesce",
        "noteB": "释放只挂回自己的 size-class list；分配先 pop free list，空则 bump HEAP；越过 memory.size 时 memory.grow；失败即 trap。SP 向下、HEAP 向上，栈堆以 dataEnd 为界。",
        "footer": "Tir + Layout 决定帧和内存；Gen 生成 flat Wasm；Heap 注入运行时函数与 globals；Trap codes 与 native backend / rv32/Run / ref 共用。规范见 lang/spec/abi.md、memory.md。",
    },
    "en": {
        "title": "Wasm Generation and Runtime",
        "subtitle": "UML component/artifact diagram (gen / wasm) + allocator state machine (gen/Heap)",
        "legend": ["UML component", "Wasm artifact", "allocator state machine"],
        "a": "A. Generation, validation, encoding, and execution: UML component diagram",
        "tir": "«artifact»\nTir\nchecked IR",
        "gen": "«component»\ngen/Gen\nTir → Wasm",
        "module": "«artifact»\nWasm.Module\nfunctions + memory",
        "validate": "«component»\nwasm/Validate\nstack/type check",
        "encode": "«component»\nwasm/Encode\nencode bytes",
        "wasm": "«artifact»\n.wasm\nbinary",
        "heap": "«component»\ngen/Heap\nallocator runtime",
        "interp": "«component»\nwasm/Interp\nexecute module",
        "trap": "«component»\nwasm/Trap\ncodes 1..8",
        "decode": "«component»\nwasm/Decode\nbytes → Module",
        "noteA": "Wasm.Module is the shared artifact; Validate checks operand/control stacks, then Encode emits .wasm; Decode round-trips to Module; Interp executes Module; Trap provides shared trap codes.",
        "b": "B. gen/Heap: allocator state machine",
        "bump": "Bump\nHEAP = stackTop+128\nnew 2^k bytes",
        "grow": "MemoryGrow\nmemory.grow\n≥ current pages / 4",
        "oom": "OutOfMemory\ntrap: out of memory",
        "free": "FreeList[k]\n32 lists at stackTop+4*k\nbuffer = 2^k · k ≥ 4",
        "allocated": "Allocated\nbuffer in use\nno split · no coalesce",
        "noteB": "Free returns a buffer to its own size-class list; allocation pops a free list first, otherwise bumps HEAP; crossing memory.size triggers memory.grow; failure traps. SP grows down, HEAP grows up, and the stack/heap boundary is dataEnd.",
        "footer": "Tir + Layout decide frames and memory; Gen emits flat Wasm; Heap injects runtime functions and globals; Trap codes are shared by native backends, rv32/Run, and ref. Rules in lang/spec/abi.md, memory.md.",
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

    def component(cid, value, x, y, w, h, parent):
        style = (
            f"shape=component;whiteSpace=wrap;html=1;fillColor={GREEN_FILL};strokeColor={GREEN};"
            f"fontFamily={FONT};fontSize=9;fontColor={INK};align=center;verticalAlign=middle;spacing=5;strokeWidth=1.5;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    def artifact(cid, value, x, y, w, h, parent):
        style = (
            f"shape=document;whiteSpace=wrap;html=1;fillColor={GOLD_FILL};strokeColor={GOLD};"
            f"fontFamily={FONT};fontSize=9;fontColor={INK};align=center;verticalAlign=middle;spacing=5;strokeWidth=1.5;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    def state(cid, value, x, y, w, h, parent):
        style = (
            f"rounded=1;arcSize=18;whiteSpace=wrap;html=1;fillColor={BLUE_FILL};strokeColor={BLUE};"
            f"fontFamily={FONT};fontSize=9;fontColor={INK};align=center;verticalAlign=middle;spacing=5;strokeWidth=1.6;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    # header
    vertex("title", t["title"], title_style, 60, 20, 1280, 48)
    vertex("subtitle", t["subtitle"], sub_style, 60, 70, 1280, 24)
    for i, (fill, stroke) in enumerate([(GREEN_FILL, GREEN), (GOLD_FILL, GOLD), (BLUE_FILL, BLUE)]):
        yy = 34 + i * 18
        vertex(f"lg{i}s", "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;", 1360, yy, 20, 10)
        vertex(f"lg{i}t", t["legend"][i], small_style, 1388, yy - 4, 360, 18)

    # A: component diagram
    container("bA", t["a"], 60, 115, 1680, 430, stroke=GREEN)
    # row 1 chain
    artifact("tir", t["tir"], 160, 62, 160, 95, "bA")
    component("gen", t["gen"], 360, 62, 200, 95, "bA")
    artifact("module", t["module"], 600, 62, 220, 95, "bA")
    component("validate", t["validate"], 860, 62, 200, 95, "bA")
    component("encode", t["encode"], 1100, 62, 190, 95, "bA")
    artifact("wasm", t["wasm"], 1330, 62, 190, 95, "bA")
    ce = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={GREEN};strokeWidth=1.7;exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;"
    for a, b in [("tir", "gen"), ("gen", "module"), ("module", "validate"), ("validate", "encode"), ("encode", "wasm")]:
        edge(f"e_{a}_{b}", a, b, ce)
    # row 2
    component("heap", t["heap"], 360, 240, 200, 90, "bA")
    component("interp", t["interp"], 600, 240, 200, 90, "bA")
    component("trap", t["trap"], 860, 240, 200, 90, "bA")
    component("decode", t["decode"], 1330, 240, 190, 90, "bA")
    de = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={MUTED};strokeWidth=1.6;exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;"
    # Gen depends on Heap (downward arrow)
    edge("e_gen_heap", "gen", "heap", de)
    # Module -> Interp (downward)
    edge("e_mod_interp", "module", "interp", de)
    # .wasm -> Decode (downward)
    edge("e_wasm_decode", "wasm", "decode", de)
    # Interp -> Trap (horizontal, trap codes)
    he = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={MUTED};strokeWidth=1.6;exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;"
    edge("e_interp_trap", "interp", "trap", he, "trap codes")
    vertex("noteA", t["noteA"], text_style + "fontSize=9.4;", 34, 350, 1600, 60, "bA")

    # B: allocator state machine
    container("bB", t["b"], 60, 565, 1680, 420, stroke=BLUE)
    vertex("init", "", f"ellipse;html=1;fillColor={INK};strokeColor={INK};", 355, 42, 20, 20, "bB")
    state("bump", t["bump"], 260, 95, 230, 90, "bB")
    state("grow", t["grow"], 640, 95, 230, 90, "bB")
    state("oom", t["oom"], 1010, 95, 260, 90, "bB")
    state("free", t["free"], 80, 280, 260, 90, "bB")
    state("allocated", t["allocated"], 620, 280, 260, 90, "bB")
    se = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={BLUE};strokeWidth=1.6;fontSize=8.6;fontColor={MUTED};labelBackgroundColor=#f3f0e8;"
    edge("e_init_bump", "init", "bump", se + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;")
    edge("e_bump_grow", "bump", "grow", se + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "past memory.size")
    edge("e_grow_oom", "grow", "oom", se + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "grow fails")
    edge("e_bump_alloc", "bump", "allocated", se + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.3;entryY=0;entryDx=0;entryDy=0;", "new 2^k")
    edge("e_grow_alloc", "grow", "allocated", se + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.7;entryY=0;entryDx=0;entryDy=0;", "grow succeeds")
    edge("e_free_alloc", "free", "allocated", se + "exitX=1;exitY=0.35;exitDx=0;exitDy=0;entryX=0;entryY=0.35;entryDx=0;entryDy=0;", "pop head")
    edge("e_alloc_free", "allocated", "free", se + "exitX=0;exitY=0.65;exitDx=0;exitDy=0;entryX=1;entryY=0.65;entryDx=0;entryDy=0;", "$free(p)")
    vertex("noteB", t["noteB"], text_style + "fontSize=9.5;", 34, 380, 1600, 30, "bB")

    vertex("footer", t["footer"], text_style + "fontSize=9.5;", 60, 1005, 1680, 22)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-07-wasm-generation-{lang}" name="07 Wasm Generation and Runtime ({lang})">
    <mxGraphModel dx="1800" dy="1035" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0" background="{SAND_FILL}">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{chr(10).join("        " + c for c in cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    out = SRC / f"07-wasm-generation-and-runtime.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
