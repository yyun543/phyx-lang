#!/usr/bin/env python3
"""Generate diagram 11 (Chinese and English): component diagram + phx build sequence."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 1060

TEXT = {
    "zh": {
        "title": "工具链驱动与宿主边界",
        "subtitle": "UML component diagram（cli / driver / tool / sys / Host） + UML sequence diagram（phx build）",
        "legend": ["UML component", "UML sequence"],
        "a": "A. 工具链组件：UML component diagram",
        "cli": "«subsystem» cli/",
        "phx": "«component»\nPhx",
        "args": "«component»\nArgs",
        "project": "«component»\nProject",
        "compile": "«component»\nCompile",
        "exec": "«component»\nExec / Report",
        "cmd": "«component»\nCmd* / Target",
        "driver": "«component»\ndriver/Pipeline\ncompile(st, files)",
        "tools": "«subsystem» tool/",
        "source": "«component»\nSource",
        "manifest": "«component»\nManifest",
        "graph": "«component»\nGraph",
        "fmt": "«component»\nFmt",
        "sys": "«component»\nsys/Sys\ncall · ptr · dirent",
        "hostg": "«subsystem» Host / Main",
        "host": "«component»\nHost.phx",
        "main": "«component»\nMain.phx",
        "external": "«software system» Host OS / QEMU / browser\nSys.call/ptr/dirent · Host.recv/send/now/random/log/peek/start/wait/take",
        "noteA": "CLI 和 Main.phx 共用 driver/Pipeline；工具模块只接收内存中的 Source.Files；所有文件/环境访问经 sys/Sys 或 Host，不把宿主细节散落到编译器。",
        "b": "B. phx build 调用：UML sequence diagram",
        "cli": "phx CLI",
        "proj": "Project",
        "pipe": "Pipeline",
        "sys": "sys/Sys",
        "os": "Host OS / QEMU",
        "m0": "open(dir)",
        "m1": "read phx.json / list .phx",
        "m2": "call / ptr / dirent",
        "m3": "bytes / status",
        "m4": "compile(st, files)",
        "m5": "wasm / diagnostics",
        "m6": "write output",
        "m7": "write",
        "noteB": "另一入口：Main.phx（host-driver）走 Host.recv → Pipeline.compile → Host.send；Pipeline 与 CLI 共用同一份实现，因此产出字节一致。",
        "footer": "退出码：0 成功 · 1 代码/IO 问题 · 2 用法错误；CLI 只经 Sys，host-driver 只经 Host；phx.json 字段与依赖哈希由 Manifest 解析/校验。",
    },
    "en": {
        "title": "Toolchain Driver and Host Boundary",
        "subtitle": "UML component diagram (cli / driver / tool / sys / Host) + UML sequence diagram (phx build)",
        "legend": ["UML component", "UML sequence"],
        "a": "A. Toolchain components: UML component diagram",
        "cli": "«subsystem» cli/",
        "phx": "«component»\nPhx",
        "args": "«component»\nArgs",
        "project": "«component»\nProject",
        "compile": "«component»\nCompile",
        "exec": "«component»\nExec / Report",
        "cmd": "«component»\nCmd* / Target",
        "driver": "«component»\ndriver/Pipeline\ncompile(st, files)",
        "tools": "«subsystem» tool/",
        "source": "«component»\nSource",
        "manifest": "«component»\nManifest",
        "graph": "«component»\nGraph",
        "fmt": "«component»\nFmt",
        "sys": "«component»\nsys/Sys\ncall · ptr · dirent",
        "hostg": "«subsystem» Host / Main",
        "host": "«component»\nHost.phx",
        "main": "«component»\nMain.phx",
        "external": "«software system» Host OS / QEMU / browser\nSys.call/ptr/dirent · Host.recv/send/now/random/log/peek/start/wait/take",
        "noteA": "CLI and Main.phx share driver/Pipeline; tool modules only receive Source.Files in memory; all file/environment access goes through sys/Sys or Host, keeping host details out of the compiler.",
        "b": "B. phx build call: UML sequence diagram",
        "cli": "phx CLI",
        "proj": "Project",
        "pipe": "Pipeline",
        "sys": "sys/Sys",
        "os": "Host OS / QEMU",
        "m0": "open(dir)",
        "m1": "read phx.json / list .phx",
        "m2": "call / ptr / dirent",
        "m3": "bytes / status",
        "m4": "compile(st, files)",
        "m5": "wasm / diagnostics",
        "m6": "write output",
        "m7": "write",
        "noteB": "Alternative entry: Main.phx (host-driver) uses Host.recv → Pipeline.compile → Host.send; Pipeline is shared with CLI, so emitted bytes are identical.",
        "footer": "Exit codes: 0 success · 1 code/IO problem · 2 usage error; CLI accesses the host only through Sys, host-driver only through Host; Manifest parses/verifies phx.json fields and dependency hashes.",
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

    def container(cid, title, x, y, w, h, stroke, fill=SAND, parent="1", dashed=False):
        style = (
            f"swimlane;startSize=30;rounded=1;arcSize=6;whiteSpace=wrap;html=1;"
            f"fillColor={fill};strokeColor={stroke};fontFamily={FONT};fontSize=13;fontStyle=1;"
            f"fontColor={INK};verticalAlign=top;align=left;spacingLeft=14;container=1;collapsible=0;pointerEvents=0;"
            + ("dashed=1;" if dashed else "")
        )
        vertex(cid, title, style, x, y, w, h, parent)

    def component(cid, value, x, y, w, h, parent, fill=GREEN_FILL, stroke=GREEN, font=8.4):
        style = (
            f"shape=component;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align=center;verticalAlign=middle;spacing=4;strokeWidth=1.3;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    def box(cid, value, x, y, w, h, parent, stroke, fill="#ffffff", font=8.8, align="left"):
        style = (
            f"rounded=1;arcSize=10;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align={align};verticalAlign=middle;spacing=5;strokeWidth=1.4;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    def lifeline(cid, value, x, parent):
        style = (
            "shape=umlLifeline;perimeter=lifelinePerimeter;whiteSpace=wrap;html=1;container=1;dropTarget=0;"
            "collapsible=0;recursiveResize=0;outlineConnect=0;portConstraint=eastwest;size=40;"
            f"fillColor={BLUE_FILL};strokeColor={BLUE};fontFamily={FONT};fontSize=10;fontStyle=1;fontColor={INK};"
        )
        vertex(cid, value, style, x, 58, 100, 410, parent)

    # header
    vertex("title", t["title"], title_style, 60, 20, 1280, 48)
    vertex("subtitle", t["subtitle"], sub_style, 60, 70, 1280, 24)
    for i, (fill, stroke) in enumerate([(GREEN_FILL, GREEN), (BLUE_FILL, BLUE)]):
        yy = 34 + i * 18
        vertex(f"lg{i}s", "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;", 1360, yy, 20, 10)
        vertex(f"lg{i}t", t["legend"][i], small_style, 1388, yy - 4, 360, 18)

    # A: component diagram
    container("bA", t["a"], 60, 115, 1680, 360, stroke=GREEN)
    container("cliG", t["cli"], 24, 45, 370, 270, stroke=GREEN, fill="#fbfaf6", parent="bA", dashed=True)
    component("phx", t["phx"], 16, 35, 160, 60, "cliG")
    component("args", t["args"], 190, 35, 160, 60, "cliG")
    component("project", t["project"], 16, 110, 160, 60, "cliG")
    component("compile", t["compile"], 190, 110, 160, 60, "cliG")
    component("exec", t["exec"], 16, 185, 160, 60, "cliG")
    component("cmd", t["cmd"], 190, 185, 160, 60, "cliG")
    component("driver", t["driver"], 430, 85, 240, 100, "bA")
    container("toolG", t["tools"], 710, 45, 300, 170, stroke=GREEN, fill="#fbfaf6", parent="bA", dashed=True)
    component("source", t["source"], 16, 38, 120, 55, "toolG")
    component("manifest", t["manifest"], 154, 38, 120, 55, "toolG")
    component("graph", t["graph"], 16, 98, 120, 50, "toolG")
    component("fmt", t["fmt"], 154, 98, 120, 50, "toolG")
    component("sys", t["sys"], 430, 250, 240, 80, "bA")
    container("hostG", t["hostg"], 710, 235, 300, 105, stroke=GREEN, fill="#fbfaf6", parent="bA", dashed=True)
    component("host", t["host"], 16, 35, 120, 55, "hostG")
    component("main", t["main"], 154, 35, 120, 55, "hostG")
    box("external", t["external"], 1080, 110, 520, 180, "bA", stroke=BLUE, fill=BLUE_FILL, font=9, align="center")
    ae = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={MUTED};strokeWidth=1.4;fontSize=8.4;fontColor={MUTED};labelBackgroundColor=#f3f0e8;"
    edge("e_cli_driver", "cliG", "driver", ae + "exitX=1;exitY=0.35;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "commands")
    edge("e_cli_tools", "cliG", "toolG", ae + "exitX=1;exitY=0.05;exitDx=0;exitDy=0;entryX=0;entryY=0.05;entryDx=0;entryDy=0;", "manifest/source")
    edge("e_cli_sys", "cliG", "sys", ae + "exitX=1;exitY=0.95;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "read/write")
    edge("e_driver_tools", "driver", "toolG", ae + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.2;entryDx=0;entryDy=0;", "Source")
    edge("e_host_driver", "hostG", "driver", ae + "exitX=0;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;", "compile")
    edge("e_host_ext", "hostG", "external", ae + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "Host calls")
    vertex("noteA", t["noteA"], text_style + "fontSize=9.3;", 34, 330, 1600, 24, "bA")

    # B: sequence diagram
    container("bB", t["b"], 60, 500, 1680, 510, stroke=BLUE)
    for i, (key, tkey, x) in enumerate([("cli", "cli", 100), ("proj", "proj", 400), ("pipe", "pipe", 700), ("sysl", "sys", 1000), ("os", "os", 1300)]):
        lifeline(key, t[tkey], x, "bB")
    top, hh = 58, 410
    def frac(y): return round((y - top) / hh, 4)
    ms = [
        ("cli", "proj", 115, t["m0"], False, 1, 0),
        ("proj", "sysl", 165, t["m1"], False, 1, 0),
        ("sysl", "os", 215, t["m2"], False, 1, 0),
        ("os", "sysl", 255, t["m3"], True, 0, 1),
        ("cli", "pipe", 305, t["m4"], False, 1, 0),
        ("pipe", "cli", 355, t["m5"], True, 0, 1),
        ("cli", "sysl", 405, t["m6"], False, 1, 0),
        ("sysl", "os", 445, t["m7"], False, 1, 0),
    ]
    for i, (src, dst, y, label, ret, ex, en) in enumerate(ms):
        style = (
            "html=1;verticalAlign=bottom;endArrow=" + ("open" if ret else "block") + ";curved=0;rounded=0;"
            f"exitX={ex};exitY={frac(y)};entryX={en};entryY={frac(y)};"
            + ("dashed=1;strokeColor=#999999;fontColor=#999999;" if ret else f"strokeColor={BLUE};fontColor={INK};")
            + f"fontFamily={FONT};fontSize=8.7;labelBackgroundColor=#f3f0e8;"
        )
        edge(f"m{i}", src, dst, style, label)
    vertex("noteB", t["noteB"], text_style + "fontSize=9.3;", 34, 478, 1600, 22, "bB")

    vertex("footer", t["footer"], text_style + "fontSize=9.4;", 60, 1028, 1680, 24)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-11-toolchain-host-{lang}" name="11 Toolchain Driver and Host Boundary ({lang})">
    <mxGraphModel dx="1800" dy="1060" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0" background="{SAND_FILL}">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{chr(10).join("        " + c for c in cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    out = SRC / f"11-toolchain-driver-and-host-boundary.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
