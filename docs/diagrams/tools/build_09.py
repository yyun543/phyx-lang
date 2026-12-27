#!/usr/bin/env python3
"""Generate diagram 09 (Chinese and English): target matrix + container layout diagrams."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 1025

TEXT = {
    "zh": {
        "title": "AArch64 / RV64 / x86-64 后端与镜像容器",
        "subtitle": "目标矩阵（implementation matrix） + 容器布局图（ELF / Mach-O / Multiboot / CodeSign）",
        "legend": ["target matrix", "container / segment layout"],
        "a": "A. 目标矩阵：implementation matrix",
        "headers": ["方面", "AArch64", "RV64", "x86-64"],
        "rows": [
            ["OS / environment",
             "aarch64 (bare, semihosting) · aarch64-linux (ELF64)\naarch64-macos (Mach-O, PIE)",
             "rv64 (bare, semihosting) · rv64-linux (ELF64)",
             "x86_64 (Multiboot) · x86_64-linux (ELF64)\nx86_64-macos (Mach-O, PIE)"],
            ["Frame / registers",
             "12 stack slots · 9 locals\nx27 mem base · x26 mem size · x25 stack limit · x24 globals",
             "12 stack slots · 10 locals\ns11 mem base · s10 mem size · gp stack limit · tp globals",
             "6 stack slots · 4 locals\nr15 mem base · r14 globals; memory bytes / stack limit in host page"],
            ["Emit / Isa",
             "a64/Emit: b/cbz ±1MiB / ±128MiB; no relaxation\na64/Isa: A64 encoders",
             "reuses rv32/Emit + rv32/Isa\nRV64 W ops · ld/sd · Zba/Zbb · F registers",
             "x64/Emit: variable length; jcc/jmp relax to rel32; call ±2GiB\nx64/Isa: instructions up to 12 bytes"],
            ["f32 / runtime / images",
             "hardware f32; no Lower/Runtime\nflat · ELF64 · Mach-O",
             "hardware F/Zbb; no Lower/Runtime\nflat · ELF64",
             "SSE / lzcnt / popcnt / BMI2; no Lower/Runtime\nMultiboot · ELF64 · Mach-O"],
        ],
        "b": "B. 容器布局图：file / segment layout（schematic，not to scale）",
        "elf": "ELF64（Linux）\nimage/Elf\nPT_LOAD R|W|X",
        "elf1": "ELF header\n64 B",
        "elf2": "program header\n56 B",
        "elf3": "pad to\n4096",
        "elf4": "flat image at base\ncode + data + bss",
        "elf5": "zero-fill\nmemBytes",
        "macho": "Mach-O（macOS）\nimage/MachO\nPIE + CodeSign",
        "macho1": "__PAGEZERO\nno file",
        "macho2": "__TEXT\nr-x · header + code",
        "macho3": "__STACK\nzero-fill · rw",
        "macho4": "__DATA\nimports + zero-fill · rw",
        "macho5": "__LINKEDIT\nfixups + signature",
        "multiboot": "Multiboot（x86_64 bare）\nimage/Multiboot\nQEMU -kernel",
        "mb1": "Multiboot header\n32 B at offset 0",
        "mb2": "entry stub",
        "mb3": "flat image loaded at base",
        "codesign": "CodeSign（macOS）\nimage/CodeSign\nad-hoc signature",
        "sign1": "signed region file[0..limit]\n4 KiB pages",
        "sign2": "SuperBlob header + index",
        "sign3": "CodeDirectory + SHA-256 page hashes",
        "note": "布局是示意而非比例；ELF64 使用单个 RWX LOAD 段、无节表；Mach-O 分 __TEXT/__STACK/__DATA/__LINKEDIT 且代码段不可写；Multiboot 是 32 字节 a.out 头；签名由 SuperBlob/CodeDirectory 和页哈希组成。",
        "footer": "镜像容器由 image/ 负责：Elf / Multiboot 与处理器无关；MachO 处理 W^X 分段、dyld 绑定与 LC_CODE_SIGNATURE；CodeSign 负责 ad-hoc 签名。OS 差异在 Os/Bare/Linux/Mac/Sysimp。",
    },
    "en": {
        "title": "AArch64 / RV64 / x86-64 Backends and Image Containers",
        "subtitle": "Target implementation matrix + container layout diagrams (ELF / Mach-O / Multiboot / CodeSign)",
        "legend": ["target matrix", "container / segment layout"],
        "a": "A. Target matrix: implementation matrix",
        "headers": ["Aspect", "AArch64", "RV64", "x86-64"],
        "rows": [
            ["OS / environment",
             "aarch64 (bare, semihosting) · aarch64-linux (ELF64)\naarch64-macos (Mach-O, PIE)",
             "rv64 (bare, semihosting) · rv64-linux (ELF64)",
             "x86_64 (Multiboot) · x86_64-linux (ELF64)\nx86_64-macos (Mach-O, PIE)"],
            ["Frame / registers",
             "12 stack slots · 9 locals\nx27 mem base · x26 mem size · x25 stack limit · x24 globals",
             "12 stack slots · 10 locals\ns11 mem base · s10 mem size · gp stack limit · tp globals",
             "6 stack slots · 4 locals\nr15 mem base · r14 globals; memory bytes / stack limit in host page"],
            ["Emit / Isa",
             "a64/Emit: b/cbz ±1MiB / ±128MiB; no relaxation\na64/Isa: A64 encoders",
             "reuses rv32/Emit + rv32/Isa\nRV64 W ops · ld/sd · Zba/Zbb · F registers",
             "x64/Emit: variable length; jcc/jmp relax to rel32; call ±2GiB\nx64/Isa: instructions up to 12 bytes"],
            ["f32 / runtime / images",
             "hardware f32; no Lower/Runtime\nflat · ELF64 · Mach-O",
             "hardware F/Zbb; no Lower/Runtime\nflat · ELF64",
             "SSE / lzcnt / popcnt / BMI2; no Lower/Runtime\nMultiboot · ELF64 · Mach-O"],
        ],
        "b": "B. Container layouts: file / segment layout (schematic, not to scale)",
        "elf": "ELF64 (Linux)\nimage/Elf\nPT_LOAD R|W|X",
        "elf1": "ELF header\n64 B",
        "elf2": "program header\n56 B",
        "elf3": "pad to\n4096",
        "elf4": "flat image at base\ncode + data + bss",
        "elf5": "zero-fill\nmemBytes",
        "macho": "Mach-O (macOS)\nimage/MachO\nPIE + CodeSign",
        "macho1": "__PAGEZERO\nno file",
        "macho2": "__TEXT\nr-x · header + code",
        "macho3": "__STACK\nzero-fill · rw",
        "macho4": "__DATA\nimports + zero-fill · rw",
        "macho5": "__LINKEDIT\nfixups + signature",
        "multiboot": "Multiboot (x86_64 bare)\nimage/Multiboot\nQEMU -kernel",
        "mb1": "Multiboot header\n32 B at offset 0",
        "mb2": "entry stub",
        "mb3": "flat image loaded at base",
        "codesign": "CodeSign (macOS)\nimage/CodeSign\nad-hoc signature",
        "sign1": "signed region file[0..limit]\n4 KiB pages",
        "sign2": "SuperBlob header + index",
        "sign3": "CodeDirectory + SHA-256 page hashes",
        "note": "Layouts are schematic, not to scale; ELF64 uses one RWX LOAD segment with no section table; Mach-O separates __TEXT/__STACK/__DATA/__LINKEDIT and keeps code read-only; Multiboot is a 32-byte a.out header; the signature is a SuperBlob/CodeDirectory with page hashes.",
        "footer": "image/ owns containers: Elf / Multiboot are processor-independent; MachO handles W^X segments, dyld binding, and LC_CODE_SIGNATURE; CodeSign produces the ad-hoc signature. OS differences live in Os/Bare/Linux/Mac/Sysimp.",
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

    title_size = 34 if lang == "zh" else 30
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

    def box(cid, value, x, y, w, h, parent, stroke, fill="#ffffff", font=8.8, align="center", rounded=True):
        style = (
            f"rounded={1 if rounded else 0};whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align={align};verticalAlign=middle;spacing=4;strokeWidth=1.4;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    # header
    vertex("title", t["title"], title_style, 60, 20, 1280, 48)
    vertex("subtitle", t["subtitle"], sub_style, 60, 70, 1280, 24)
    for i, (fill, stroke) in enumerate([(GOLD_FILL, GOLD), (BLUE_FILL, BLUE)]):
        yy = 34 + i * 18
        vertex(f"lg{i}s", "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;", 1360, yy, 20, 10)
        vertex(f"lg{i}t", t["legend"][i], small_style, 1388, yy - 4, 360, 18)

    # A matrix
    container("bA", t["a"], 60, 115, 1680, 370, stroke=GOLD)
    col_x = [24, 194, 684, 1174]
    col_w = [160, 480, 480, 480]
    for j, text in enumerate(t["headers"]):
        box(f"mh{j}", text, col_x[j], 42, col_w[j], 38, "bA", stroke=GOLD, fill=GOLD_FILL, font=9, rounded=False)
    for i, row in enumerate(t["rows"]):
        y = 88 + i * 64
        for j, text in enumerate(row):
            fill = SAND if j == 0 else "#ffffff"
            box(f"mr{i}_{j}", text, col_x[j], y, col_w[j], 56, "bA", stroke=GOLD, fill=fill, font=8.1, align="center" if j == 0 else "left", rounded=False)

    # B containers
    container("bB", t["b"], 60, 525, 1680, 450, stroke=BLUE)
    # row descriptors and segment bars
    rows = [
        ("elf", [("elf1", 150), ("elf2", 150), ("elf3", 160), ("elf4", 580), ("elf5", 360)], BLUE, BLUE_FILL),
        ("macho", [("macho1", 170), ("macho2", 300), ("macho3", 240), ("macho4", 330), ("macho5", 360)], GOLD, GOLD_FILL),
        ("multiboot", [("mb1", 300), ("mb2", 220), ("mb3", 880)], BLUE, BLUE_FILL),
        ("codesign", [("sign1", 680), ("sign2", 280), ("sign3", 440)], GOLD, GOLD_FILL),
    ]
    for i, (label, segs, stroke, fill) in enumerate(rows):
        y = 48 + i * 90
        box(f"cl{i}", t[label], 24, y, 190, 54, "bB", stroke=stroke, fill=fill, font=8.5, align="left")
        x = 224
        for j, (key, w) in enumerate(segs):
            box(f"seg_{i}_{j}", t[key], x, y, w, 54, "bB", stroke=stroke, fill=fill, font=8.1, rounded=False)
            x += w
    vertex("noteB", t["note"], text_style + "fontSize=9.3;", 34, 408, 1600, 34, "bB")

    vertex("footer", t["footer"], text_style + "fontSize=9.5;", 60, 995, 1680, 24)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-09-multi-target-{lang}" name="09 AArch64 RV64 x86-64 Backends and Image Containers ({lang})">
    <mxGraphModel dx="1800" dy="1025" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0" background="{SAND_FILL}">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{chr(10).join("        " + c for c in cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    out = SRC / f"09-aarch64-rv64-x86-64-backends-and-image-containers.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
