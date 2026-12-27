#!/usr/bin/env python3
"""Generate diagram 13 (Chinese and English): bootstrap activity + release deployment flow."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 940

TEXT = {
    "zh": {
        "title": "自举种子与发布流水线",
        "subtitle": "UML activity diagram（seed → fixed point） + deployment / artifact flow（v0.1.0）",
        "legend": ["UML activity", "deployment / artifact flow"],
        "a": "A. 自举：UML activity diagram",
        "seed": "seed/phx.bin\nRV32 semihosting image · --ram 160",
        "stage1": "stage 1\nQEMU: seed builds native phx",
        "stage2": "stage 2\nstage 1 compiles lang/compiler",
        "stage3": "stage 3\nstage 2 compiles lang/compiler",
        "decision": "stage 2 == stage 3?",
        "yes": "fixed point\nreproducible",
        "no": "fail\nnot reproducible",
        "noteA": "宿主接口变更（sys/Sys extern 名/数量）：old seed → gen1 → gen2 → gen3；要求 gen2 == gen3，提交 gen2。CI/release 必须从 seed 构建；PHX_BOOTSTRAP 仅本地开发捷径。",
        "b": "B. 发布产物流：deployment / artifact flow",
        "build": "CI / maintainer host\nQEMU · seed → native phx · Node for VSIX",
        "bundle": "dist/v0.1.0/  +  out/vsix/\nphyx-x86_64-macos.tar.gz · phyx-aarch64-macos.tar.gz\nphyx-x86_64-linux.tar.gz · phyx-aarch64-linux.tar.gz\nphx-seed-rv32.bin · install.sh · SHA256SUMS\nout/vsix/phyx-0.1.0.vsix",
        "github": "GitHub Release\ntag v0.1.0",
        "website": "Website downloads\nphyx-lang.com/downloads",
        "vscode": "VS Code extension\nphyx-0.1.0.vsix",
        "user": "User machine\n~/.local/bin/phx",
        "noteB": "release.sh 生成 4 个 native archive、seed、install.sh、SHA256SUMS；VSIX 单独打包；官网单独维护、不在语言仓库；install.sh 校验 SHA256 后安装到 ~/.local/bin。",
        "footer": "seed 是 trust anchor；stage2 == stage3 是固定点门槛；发布产物由 v* tag 触发 GitHub release；语言包、VSIX、官网下载保持独立交付。",
    },
    "en": {
        "title": "Bootstrap Seed and Release Pipeline",
        "subtitle": "UML activity diagram (seed → fixed point) + deployment / artifact flow (v0.1.0)",
        "legend": ["UML activity", "deployment / artifact flow"],
        "a": "A. Bootstrap: UML activity diagram",
        "seed": "seed/phx.bin\nRV32 semihosting image · --ram 160",
        "stage1": "stage 1\nQEMU: seed builds native phx",
        "stage2": "stage 2\nstage 1 compiles lang/compiler",
        "stage3": "stage 3\nstage 2 compiles lang/compiler",
        "decision": "stage 2 == stage 3?",
        "yes": "fixed point\nreproducible",
        "no": "fail\nnot reproducible",
        "noteA": "Host interface change (sys/Sys extern names/count): old seed → gen1 → gen2 → gen3; require gen2 == gen3 and commit gen2. CI/release must build from the seed; PHX_BOOTSTRAP is a local development shortcut only.",
        "b": "B. Release artifact flow: deployment / artifact flow",
        "build": "CI / maintainer host\nQEMU · seed → native phx · Node for VSIX",
        "bundle": "dist/v0.1.0/  +  out/vsix/\nphyx-x86_64-macos.tar.gz · phyx-aarch64-macos.tar.gz\nphyx-x86_64-linux.tar.gz · phyx-aarch64-linux.tar.gz\nphx-seed-rv32.bin · install.sh · SHA256SUMS\nout/vsix/phyx-0.1.0.vsix",
        "github": "GitHub Release\ntag v0.1.0",
        "website": "Website downloads\nphyx-lang.com/downloads",
        "vscode": "VS Code extension\nphyx-0.1.0.vsix",
        "user": "User machine\n~/.local/bin/phx",
        "noteB": "release.sh produces four native archives, the seed, install.sh, and SHA256SUMS; VSIX is packaged separately; the website is maintained separately and is not in the language repository; install.sh verifies SHA256 before installing into ~/.local/bin.",
        "footer": "The seed is the trust anchor; stage2 == stage3 is the fixed-point gate; a v* tag triggers the GitHub release; language archives, VSIX, and website downloads are delivered independently.",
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

    title_size = 34 if lang == "zh" else 30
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

    def box(cid, value, x, y, w, h, parent, stroke, fill="#ffffff", font=8.8, align="center", rounded=True):
        style = (
            f"rounded={1 if rounded else 0};arcSize=18;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align={align};verticalAlign=middle;spacing=5;strokeWidth=1.4;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    # header
    vertex("title", t["title"], title_style, 60, 20, 1280, 48)
    vertex("subtitle", t["subtitle"], sub_style, 60, 70, 1280, 24)
    for i, (fill, stroke) in enumerate([(GREEN_FILL, GREEN), (BLUE_FILL, BLUE)]):
        yy = 34 + i * 18
        vertex(f"lg{i}s", "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;", 1360, yy, 20, 10)
        vertex(f"lg{i}t", t["legend"][i], small_style, 1388, yy - 4, 360, 18)

    # A: activity
    container("bA", t["a"], 60, 115, 820, 760, stroke=GREEN)
    vertex("start", "", f"ellipse;html=1;fillColor={INK};strokeColor={INK};", 390, 40, 20, 20, "bA")
    box("seed", t["seed"], 220, 78, 360, 58, "bA", stroke=GREEN, fill=GREEN_FILL, font=8.8)
    box("stage1", t["stage1"], 220, 155, 360, 58, "bA", stroke=GREEN, fill=GREEN_FILL, font=8.8)
    box("stage2", t["stage2"], 220, 232, 360, 58, "bA", stroke=GREEN, fill=GREEN_FILL, font=8.8)
    box("stage3", t["stage3"], 220, 309, 360, 58, "bA", stroke=GREEN, fill=GREEN_FILL, font=8.8)
    vertex("decision", t["decision"], f"rhombus;whiteSpace=wrap;html=1;fillColor={GOLD_FILL};strokeColor={GOLD};fontFamily={FONT};fontSize=9;fontColor={INK};align=center;verticalAlign=middle;spacing=4;strokeWidth=1.5;", 270, 386, 260, 70, "bA")
    box("yes", t["yes"], 150, 490, 300, 62, "bA", stroke=GREEN, fill=GREEN_FILL, font=8.8)
    box("no", t["no"], 490, 490, 260, 62, "bA", stroke=BLUE, fill=BLUE_FILL, font=8.8)
    vertex("final_ok", "", f"ellipse;html=1;fillColor={INK};strokeColor={INK};", 285, 584, 20, 20, "bA")
    vertex("final_fail", "", f"ellipse;html=1;fillColor={INK};strokeColor={INK};", 610, 584, 20, 20, "bA")
    ae = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={GREEN};strokeWidth=1.6;exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;fontSize=8.6;fontColor={MUTED};labelBackgroundColor=#f3f0e8;"
    for a, b in [("start", "seed"), ("seed", "stage1"), ("stage1", "stage2"), ("stage2", "stage3")]:
        edge(f"e_{a}_{b}", a, b, ae)
    edge("e_stage3_decision", "stage3", "decision", ae)
    edge("e_decision_yes", "decision", "yes", ae + "exitX=0.3;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;", "yes")
    edge("e_decision_no", "decision", "no", ae + "exitX=0.7;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;", "no")
    edge("e_yes_final", "yes", "final_ok", ae)
    edge("e_no_final", "no", "final_fail", ae)
    vertex("noteA", t["noteA"], text_style + "fontSize=9.2;", 34, 638, 740, 80, "bA")

    # B: deployment/artifact flow
    container("bB", t["b"], 920, 115, 820, 760, stroke=BLUE)
    box("build", t["build"], 180, 45, 420, 72, "bB", stroke=BLUE, fill=BLUE_FILL, font=9)
    box("bundle", t["bundle"], 60, 150, 660, 155, "bB", stroke=BLUE, fill=BLUE_FILL, font=8.9, align="left")
    box("github", t["github"], 24, 350, 230, 80, "bB", stroke=BLUE, fill="#ffffff", font=8.8)
    box("website", t["website"], 290, 350, 250, 80, "bB", stroke=BLUE, fill="#ffffff", font=8.8)
    box("vscode", t["vscode"], 576, 350, 170, 80, "bB", stroke=BLUE, fill="#ffffff", font=8.8)
    box("user", t["user"], 290, 480, 250, 72, "bB", stroke=BLUE, fill=BLUE_FILL, font=8.8)
    be = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={BLUE};strokeWidth=1.5;exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;"
    edge("e_build_bundle", "build", "bundle", be)
    edge("e_bundle_github", "bundle", "github", be + "exitX=0.2;entryX=0.5;")
    edge("e_bundle_website", "bundle", "website", be + "exitX=0.5;entryX=0.5;")
    edge("e_bundle_vscode", "bundle", "vscode", be + "exitX=0.8;entryX=0.5;")
    edge("e_website_user", "website", "user", be)
    vertex("noteB", t["noteB"], text_style + "fontSize=9.2;", 34, 590, 740, 70, "bB")
    vertex("footer", t["footer"], text_style + "fontSize=9.4;", 60, 905, 1680, 24)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-13-bootstrap-release-{lang}" name="13 Bootstrap Seed and Release Pipeline ({lang})">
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
    out = SRC / f"13-bootstrap-seed-and-release-pipeline.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
