#!/usr/bin/env python3
"""Generate diagram 14 (Chinese and English): assurance component diagram + traceability matrix."""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
W, H = 1800, 1090

TEXT = {
    "zh": {
        "title": "验证体系与 Agent Skill 架构",
        "subtitle": "UML component diagram（spec / tests / formal / skill） + traceability matrix（INV-01…INV-12）",
        "legend": ["UML component", "traceability matrix"],
        "a": "A. 验证体系与 Agent Skill：UML component diagram",
        "automation": "«component»\nVerification automation\nscripts/verify.sh · .github/workflows/ci.yml · scripts/check-docs.mjs",
        "spec": "«component»\nNormative specification\nlang/spec/*.md · lang/spec/conformance.md",
        "evidence": "«component»\nExecutable evidence\nlang/tests · lang/tests-reject · scripts/test-backends.sh\nphyx · interp · rv32",
        "formal": "«component»\nFormal obligations\nlang/formal/obligations.md · INV-01…INV-12\nproofs/semantics/translation (PLANNED)",
        "skill": "«component»\nAgent Skill\nskills/phyx · SKILL.md · references/ · examples/\nskills/tests/check-skills.mjs",
        "noteA": "验证自动化只运行当前可执行的 gates；formal proofs 尚未接入 CI；Agent Skill 读取 spec / tests / formal obligations 并通过 examples 自测。",
        "b": "B. Traceability matrix：spec ↔ tests ↔ negative tests ↔ formal obligations",
        "headers": ["ID", "Property", "Spec", "Executable evidence", "Negative / reject", "Obligation status"],
        "rows": [
            ["INV-01", "Value semantics: assignment and non-mut passing copy aggregates", "memory, semantics", "lang/tests/memory.phx", "—", "TESTED"],
            ["INV-02", "References are confined to one call", "memory", "lang/tests/memory.phx", "mut_alias", "PLANNED"],
            ["INV-03", "Exclusive access: mut args must not alias", "memory", "lang/tests/memory.phx", "mut_alias", "PLANNED"],
            ["INV-04", "Purity: pure fn cannot use module var / extern / impure fn", "semantics", "lang/tests/concurrency.phx", "impure_function", "PLANNED"],
            ["INV-05", "[*]T single owner, explicit move, no use after move", "memory", "lang/tests/memory.phx", "implicit_vector_copy; move_use_after_move", "PLANNED"],
            ["INV-06", "Bounds and resource safety: stack / heap traps", "memory, abi", "lang/tests/memory.phx", "oversized_frame", "PLANNED"],
            ["INV-07", "Determinism: pure expressions and par order independence", "semantics", "lang/tests/concurrency.phx", "—", "PLANNED"],
            ["INV-08", "Trap kinds consistent across reference interpreter and backends", "abi", "scripts/test-backends.sh", "—", "PLANNED"],
            ["INV-09", "Wasm encode/decode/validate preserve semantics", "abi", "none yet", "—", "PLANNED"],
            ["INV-10", "Native translations preserve observable semantics", "abi, toolchain", "self-host + test-backends", "—", "PLANNED"],
            ["INV-11", "Bootstrap fixed point and seed reproducibility", "toolchain", "scripts/check-selfhost.sh", "—", "TESTED"],
            ["INV-12", "Type checker rejects ill-typed programs before codegen", "grammar, types", "positive test suite", "type_mismatch", "PLANNED"],
        ],
        "footer": "0.1.0 没有任何 obligation 为 PROVEN；TESTED 仅表示已有可执行测试，不等于证明。INV 编号与 lang/formal/obligations.md 一致；formal proof 接入 CI 前，status 保持 PLANNED/TESTED。",
    },
    "en": {
        "title": "Verification System and Agent Skill Architecture",
        "subtitle": "UML component diagram (spec / tests / formal / skill) + traceability matrix (INV-01…INV-12)",
        "legend": ["UML component", "traceability matrix"],
        "a": "A. Verification system and Agent Skill: UML component diagram",
        "automation": "«component»\nVerification automation\nscripts/verify.sh · .github/workflows/ci.yml · scripts/check-docs.mjs",
        "spec": "«component»\nNormative specification\nlang/spec/*.md · lang/spec/conformance.md",
        "evidence": "«component»\nExecutable evidence\nlang/tests · lang/tests-reject · scripts/test-backends.sh\nphyx · interp · rv32",
        "formal": "«component»\nFormal obligations\nlang/formal/obligations.md · INV-01…INV-12\nproofs/semantics/translation (PLANNED)",
        "skill": "«component»\nAgent Skill\nskills/phyx · SKILL.md · references/ · examples/\nskills/tests/check-skills.mjs",
        "noteA": "Verification automation runs only the currently executable gates; formal proofs are not yet wired into CI; the Agent Skill reads spec / tests / formal obligations and self-tests its examples.",
        "b": "B. Traceability matrix: spec ↔ tests ↔ negative tests ↔ formal obligations",
        "headers": ["ID", "Property", "Spec", "Executable evidence", "Negative / reject", "Obligation status"],
        "rows": [
            ["INV-01", "Value semantics: assignment and non-mut passing copy aggregates", "memory, semantics", "lang/tests/memory.phx", "—", "TESTED"],
            ["INV-02", "References are confined to one call", "memory", "lang/tests/memory.phx", "mut_alias", "PLANNED"],
            ["INV-03", "Exclusive access: mut args must not alias", "memory", "lang/tests/memory.phx", "mut_alias", "PLANNED"],
            ["INV-04", "Purity: pure fn cannot use module var / extern / impure fn", "semantics", "lang/tests/concurrency.phx", "impure_function", "PLANNED"],
            ["INV-05", "[*]T single owner, explicit move, no use after move", "memory", "lang/tests/memory.phx", "implicit_vector_copy; move_use_after_move", "PLANNED"],
            ["INV-06", "Bounds and resource safety: stack / heap traps", "memory, abi", "lang/tests/memory.phx", "oversized_frame", "PLANNED"],
            ["INV-07", "Determinism: pure expressions and par order independence", "semantics", "lang/tests/concurrency.phx", "—", "PLANNED"],
            ["INV-08", "Trap kinds consistent across reference interpreter and backends", "abi", "scripts/test-backends.sh", "—", "PLANNED"],
            ["INV-09", "Wasm encode/decode/validate preserve semantics", "abi", "none yet", "—", "PLANNED"],
            ["INV-10", "Native translations preserve observable semantics", "abi, toolchain", "self-host + test-backends", "—", "PLANNED"],
            ["INV-11", "Bootstrap fixed point and seed reproducibility", "toolchain", "scripts/check-selfhost.sh", "—", "TESTED"],
            ["INV-12", "Type checker rejects ill-typed programs before codegen", "grammar, types", "positive test suite", "type_mismatch", "PLANNED"],
        ],
        "footer": "No obligation is PROVEN in 0.1.0; TESTED means executable evidence exists, not a proof. IDs match lang/formal/obligations.md; status stays PLANNED/TESTED until a proof checker is wired into CI.",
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

    title_size = 33 if lang == "zh" else 30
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

    def component(cid, key, x, y, w, h, parent, fill=GREEN_FILL, stroke=GREEN, font=8.8):
        style = (
            f"shape=component;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align=center;verticalAlign=middle;spacing=4;strokeWidth=1.4;"
        )
        vertex(cid, t[key], style, x, y, w, h, parent)

    def cell(cid, value, x, y, w, h, parent, fill, stroke, font=7.4, align="left"):
        style = (
            f"rounded=0;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
            f"fontFamily={FONT};fontSize={font};fontColor={INK};align={align};verticalAlign=middle;spacing=3;strokeWidth=1;"
        )
        vertex(cid, value, style, x, y, w, h, parent)

    # header
    vertex("title", t["title"], title_style, 60, 20, 1280, 48)
    vertex("subtitle", t["subtitle"], sub_style, 60, 70, 1280, 24)
    for i, (fill, stroke) in enumerate([(GREEN_FILL, GREEN), (BLUE_FILL, BLUE)]):
        yy = 34 + i * 18
        vertex(f"lg{i}s", "", f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=1;", 1360, yy, 20, 10)
        vertex(f"lg{i}t", t["legend"][i], small_style, 1388, yy - 4, 360, 18)

    # A: components
    container("bA", t["a"], 60, 115, 1680, 400, stroke=GREEN)
    component("automation", "automation", 620, 35, 620, 65, "bA", font=8.7)
    component("spec", "spec", 24, 140, 330, 95, "bA")
    component("evidence", "evidence", 410, 140, 530, 95, "bA")
    component("formal", "formal", 24, 270, 330, 95, "bA")
    component("skill", "skill", 410, 270, 530, 95, "bA")
    ae = f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=blockThin;endFill=1;strokeColor={MUTED};strokeWidth=1.4;fontSize=8.4;fontColor={MUTED};labelBackgroundColor=#f3f0e8;"
    edge("e_spec_evidence", "spec", "evidence", ae + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "rules")
    edge("e_spec_formal", "spec", "formal", ae + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;", "obligations")
    edge("e_evidence_formal", "evidence", "formal", ae + "exitX=0;exitY=0.25;exitDx=0;exitDy=0;entryX=1;entryY=0.25;entryDx=0;entryDy=0;", "evidence")
    edge("e_evidence_skill", "evidence", "skill", ae + "exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;", "testing guidance")
    edge("e_formal_skill", "formal", "skill", ae + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "proof plan")
    edge("e_automation_evidence", "automation", "evidence", ae + "exitX=0.3;exitY=1;exitDx=0;exitDy=0;entryX=0.7;entryY=0;entryDx=0;entryDy=0;", "runs gates")
    edge("e_automation_skill", "automation", "skill", ae + "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;", "check-skills")
    vertex("noteA", t["noteA"], text_style + "fontSize=9.3;", 34, 370, 1600, 22, "bA")

    # B: traceability matrix
    container("bB", t["b"], 60, 540, 1680, 500, stroke=BLUE)
    widths = [70, 260, 180, 450, 290, 300]
    xs = [24, 104, 374, 564, 1024, 1324]
    for j, text in enumerate(t["headers"]):
        cell(f"th{j}", text, xs[j], 42, widths[j], 34, "bB", BLUE_FILL, BLUE, font=8.2, align="center")
    for i, row in enumerate(t["rows"]):
        y = 82 + i * 34
        for j, text in enumerate(row):
            status = row[5] if j == 5 else ""
            if j == 5:
                fill = GREEN_FILL if text == "TESTED" else GOLD_FILL
                stroke = GREEN if text == "TESTED" else GOLD
            else:
                fill, stroke = ("#ffffff", "#b8b3a6")
            cell(f"tr{i}_{j}", text, xs[j], y, widths[j], 32, "bB", fill, stroke, font=7.35, align="center" if j in (0, 5) else "left")
    vertex("footer", t["footer"], text_style + "fontSize=9.3;", 60, 1055, 1680, 28)

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="drawio" version="26.0.0" type="device">
  <diagram id="phyx-14-verification-skill-{lang}" name="14 Verification System and Agent Skill Architecture ({lang})">
    <mxGraphModel dx="1800" dy="1090" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0" background="{SAND_FILL}">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
{chr(10).join("        " + c for c in cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    out = SRC / f"14-verification-system-and-agent-skill-architecture.{lang}.drawio"
    out.write_text(xml, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    for language in ("zh", "en"):
        build(language)
