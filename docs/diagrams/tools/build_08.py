#!/usr/bin/env python3
"""Generate diagram 08 (Chinese and English): UML component diagram + RV32 CPU block diagram."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 1035

TEXT = {
    "zh": {
        "title": "原生后端共享骨架与 RV32 机器",
        "subtitle": "UML component diagram（codegen / backend / rv32） + RV32 CPU block diagram",
        "legend": ["shared codegen components", "RV32 backend components", "RV32 CPU blocks"],
        "a": "A. 原生后端组件：UML component diagram",
        "module": "«artifact»\nWasm.Module\nvalidated",
        "backend": "«subsystem» backend/（RV32 translation）",
        "translate": "«component»\nTranslate",
        "func": "«component»\nFunc",
        "frame": "«component»\nFrame",
        "num": "«component»\nNum",
        "lower": "«component»\nLower",
        "runtime": "«component»\nRuntime",
        "sysimp": "«component»\nSysimp",
        "f32src": "«component»\nF32Src",
        "state": "«component»\nState",
        "codegen": "«shared» codegen/",
        "buf": "«component»\nBuf",
        "ctl": "«component»\nCtl",
        "mod": "«component»\nModule",
        "g": "«component»\nG (State)",
        "rv32": "«target» rv32/",
        "emit": "«component»\nEmit",
        "isa": "«component»\nIsa",
        "abi": "«component»\nAbi",
        "image": "«artifact»\nRV32 image\n_start + code + data",
        "noteA": "共享骨架：Buf / Ctl / Module / State.G 与处理器无关；RV32 特化：Translate 组合 Func / Frame / Num / Lower / Runtime / Sysimp / F32Src / State；Emit / Isa / Abi 提供编码与 ABI。",
        "b": "B. RV32 机器：CPU block diagram",
        "run": "Run\nload image + args\nCpu.run(limit)",
        "cpu_title": "Cpu（RV32 emulator）",
        "pc": "PC",
        "fetch": "Fetch / Decode\nIsa + Code",
        "execute": "Execute\nALU + regs",
        "regs": "Registers\nx0..x31",
        "alu": "Alu\nRV32I/M/Zfinx",
        "csrs": "CSRs\nmtvec/mepc/mcause",
        "bus": "Bus\nflat byte-addressed memory\ninRange · load/store 1/2/4\nout-of-range → error event",
        "memory": "Memory image\ncode · data · stack\nfixed guest RAM",
        "noteB": "Run 调用 Cpu.run；Cpu 取指/译码/执行，Execute 通过 Bus 读写内存；ALU 纯运算；CSR 保存 mtvec/mepc/mcause/mtval/mstatus；ECALL/EBREAK/MRET 与状态 RUNNING / SEMIHOST / ECALL / HALTED / ERROR。",
        "footer": "共享骨架与目标特化用组件图表达；CPU block diagram 展示 Run → Cpu → Bus → Memory 以及 PC/Fetch/Execute/Registers/ALU/CSRs 的关系；Emit/Isa 亦服务于 RV64 等目标。",
    },
    "en": {
        "title": "Native Backend Skeleton and RV32 Machine",
        "subtitle": "UML component diagram (codegen / backend / rv32) + RV32 CPU block diagram",
        "legend": ["shared codegen components", "RV32 backend components", "RV32 CPU blocks"],
        "a": "A. Native backend components: UML component diagram",
        "module": "«artifact»\nWasm.Module\nvalidated",
        "backend": "«subsystem» backend/ (RV32 translation)",
        "translate": "«component»\nTranslate",
        "func": "«component»\nFunc",
        "frame": "«component»\nFrame",
        "num": "«component»\nNum",
        "lower": "«component»\nLower",
        "runtime": "«component»\nRuntime",
        "sysimp": "«component»\nSysimp",
        "f32src": "«component»\nF32Src",
        "state": "«component»\nState",
        "codegen": "«shared» codegen/",
        "buf": "«component»\nBuf",
        "ctl": "«component»\nCtl",
        "mod": "«component»\nModule",
        "g": "«component»\nG (State)",
        "rv32": "«target» rv32/",
        "emit": "«component»\nEmit",
        "isa": "«component»\nIsa",
        "abi": "«component»\nAbi",
        "image": "«artifact»\nRV32 image\n_start + code + data",
        "noteA": "Shared skeleton: Buf / Ctl / Module / State.G are processor-independent; RV32 specialization: Translate combines Func / Frame / Num / Lower / Runtime / Sysimp / F32Src / State; Emit / Isa / Abi provide encoding and ABI.",
        "b": "B. RV32 machine: CPU block diagram",
        "run": "Run\nload image + args\nCpu.run(limit)",
        "cpu_title": "Cpu (RV32 emulator)",
        "pc": "PC",
        "fetch": "Fetch / Decode\nIsa + Code",
        "execute": "Execute\nALU + regs",
        "regs": "Registers\nx0..x31",
        "alu": "Alu\nRV32I/M/Zfinx",
        "csrs": "CSRs\nmtvec/mepc/mcause",
        "bus": "Bus\nflat byte-addressed memory\ninRange · load/store 1/2/4\nout-of-range → error event",
        "memory": "Memory image\ncode · data · stack\nfixed guest RAM",
        "noteB": "Run calls Cpu.run; Cpu fetches/decodes/executes, and Execute reads/writes memory through Bus; ALU is pure computation; CSRs hold mtvec/mepc/mcause/mtval/mstatus; ECALL/EBREAK/MRET and states RUNNING / SEMIHOST / ECALL / HALTED / ERROR.",
        "footer": "The component diagram shows the shared skeleton and target specialization; the CPU block diagram shows Run → Cpu → Bus → Memory with PC/Fetch/Execute/Registers/ALU/CSRs; Emit/Isa also serve RV64 and other targets.",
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

    def container(cid, title, x, y, w, h, stroke, fill=SAND, dashed=False, parent="1"):
        style = (
            f"swimlane;startSize=30;rounded=1;arcSize=6;whiteSpace=wrap;html=1;"
            f"fillColor={fill};strokeColor={stroke};fontFamily={FONT};fontSize=13;fontStyle=1;"
            f"fontColor={INK};verticalAlign=top;align=left;spacingLeft=14;container=1;collapsible=0;pointerEvents=0;"
            + ("dashed=1;" if dashed else "")
        )
        vertex(cid, title, style, x, y, w, h, parent)

    def component(cid, value, x, y, w, h, parent, fill=GREEN_FILL, stroke=GREEN, font=8.6):
        style = (
            f"shape=component;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align=center;verticalAlign=middle;spacing=4;strokeWidth=1.3;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    def artifact(cid, value, x, y, w, h, parent="1"):
        style = (
            f"shape=document;whiteSpace=wrap;html=1;fillColor={GOLD_FILL};strokeColor={GOLD};"
            f"fontFamily={FONT};fontSize=9;fontColor={INK};align=center;verticalAlign=middle;spacing=5;strokeWidth=1.5;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    def block(cid, value, x, y, w, h, parent, stroke=BLUE, fill=BLUE_FILL, font=8.8):
        style = (
            f"rounded=1;arcSize=10;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align=center;verticalAlign=middle;spacing=5;strokeWidth=1.5;"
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
    artifact("module", t["module"], 84, 165, 140, 82)
    # backend group
    container("backendG", t["backend"], 180, 55, 520, 310, stroke=GREEN, fill="#fbfaf6", dashed=True, parent="bA")
    component("translate", t["translate"], 16, 40, 160, 60, "backendG")
    component("func", t["func"], 190, 40, 110, 60, "backendG")
    component("frame", t["frame"], 320, 40, 110, 60, "backendG")
    component("lower", t["lower"], 16, 115, 90, 55, "backendG")
    component("runtime", t["runtime"], 118, 115, 90, 55, "backendG")
    component("num", t["num"], 220, 115, 110, 55, "backendG")
    component("sysimp", t["sysimp"], 16, 195, 90, 55, "backendG")
    component("f32src", t["f32src"], 118, 195, 90, 55, "backendG")
    component("state", t["state"], 340, 115, 110, 55, "backendG")
    # shared codegen group
    container("codegenG", t["codegen"], 760, 45, 360, 150, stroke=GREEN, fill="#fbfaf6", dashed=True, parent="bA")
    component("buf", t["buf"], 16, 38, 150, 42, "codegenG")
    component("ctl", t["ctl"], 190, 38, 150, 42, "codegenG")
    component("mod", t["mod"], 16, 92, 150, 42, "codegenG")
    component("g", t["g"], 190, 92, 150, 42, "codegenG")
    # rv32 group
    container("rv32G", t["rv32"], 760, 205, 360, 160, stroke=GOLD, fill="#fbfaf6", dashed=True, parent="bA")
    component("emit", t["emit"], 16, 42, 100, 55, "rv32G", fill=GOLD_FILL, stroke=GOLD)
    component("isa", t["isa"], 130, 42, 100, 55, "rv32G", fill=GOLD_FILL, stroke=GOLD)
    component("abi", t["abi"], 244, 42, 100, 55, "rv32G", fill=GOLD_FILL, stroke=GOLD)
    artifact("image", t["image"], 1240, 320, 340, 82)
    # arrows A
    ae = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={MUTED};strokeWidth=1.5;fontSize=8.5;fontColor={MUTED};labelBackgroundColor=#f3f0e8;"
    edge("e_mod_backend", "module", "backendG", ae + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "input")
    edge("e_code_backend", "codegenG", "backendG", ae + "exitX=0;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;", "shared")
    edge("e_backend_rv32", "backendG", "rv32G", ae + "exitX=1;exitY=0.75;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "specializes")
    edge("e_rv32_image", "rv32G", "image", ae + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "image")
    vertex("noteA", t["noteA"], text_style + "fontSize=9.3;", 34, 380, 1600, 36, "bA")

    # B: CPU block diagram
    container("bB", t["b"], 60, 565, 1680, 420, stroke=BLUE)
    block("run", t["run"], 8, 150, 155, 80, "bB")
    # CPU boundary with child blocks
    container("cpu", t["cpu_title"], 170, 55, 760, 300, stroke=BLUE, fill="#fbfaf6", dashed=True, parent="bB")
    block("pc", t["pc"], 30, 55, 130, 65, "cpu")
    block("fetch", t["fetch"], 200, 55, 210, 65, "cpu")
    block("execute", t["execute"], 450, 55, 150, 65, "cpu")
    block("csrs", t["csrs"], 30, 175, 130, 65, "cpu")
    block("regs", t["regs"], 200, 175, 210, 65, "cpu")
    block("alu", t["alu"], 450, 175, 150, 65, "cpu")
    block("bus", t["bus"], 1030, 100, 230, 190, "bB")
    block("memory", t["memory"], 1300, 100, 300, 190, "bB")
    ce = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={BLUE};strokeWidth=1.6;exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;"
    edge("e_run_cpu", "run", "cpu", ce)
    edge("e_pc_fetch", "pc", "fetch", ce)
    edge("e_fetch_exec", "fetch", "execute", ce)
    edge("e_exec_bus", "execute", "bus", ce + "fontSize=8.5;fontColor=#454b46;labelBackgroundColor=#f3f0e8;", "memory access")
    edge("e_exec_alu", "execute", "alu", f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={BLUE};strokeWidth=1.6;exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;")
    edge("e_alu_regs", "alu", "regs", f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={BLUE};strokeWidth=1.6;exitX=0;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;")
    edge("e_csrs_pc", "csrs", "pc", f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={BLUE};strokeWidth=1.6;exitX=0.5;exitY=0;exitDx=0;exitDy=0;entryX=0.5;entryY=1;entryDx=0;entryDy=0;")
    edge("e_bus_mem", "bus", "memory", ce, "load/store")
    vertex("noteB", t["noteB"], text_style + "fontSize=9.3;", 34, 365, 1600, 42, "bB")

    vertex("footer", t["footer"], text_style + "fontSize=9.4;", 60, 1005, 1680, 22)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-08-native-rv32-{lang}" name="08 Native Backend Skeleton and RV32 Machine ({lang})">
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
    out = SRC / f"08-native-backend-skeleton-and-rv32-machine.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
