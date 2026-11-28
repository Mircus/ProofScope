"""Standalone, dependency-free Markdown, DOT, and HTML renderers."""
from __future__ import annotations

from html import escape
from pathlib import Path
import json


def _safe(text: object) -> str:
    return escape(str(text), quote=True)


def markdown_report(analysis: dict) -> str:
    v = analysis["verification"]
    lines = [
        f'# ProofScope — {analysis["title"]}',
        '',
        f'**Statement:** {analysis["statement"]}',
        '',
        f'**Proof trace provenance:** `{analysis["provenance"]}`  ',
        f'**Lean status:** `{v["status"]}`  ',
        f'**Verification scope:** {v.get("scope", "Not specified")}',
        '',
        '## Suggested conceptual mechanisms (NOT verified)',
        '',
    ]
    if not analysis["concepts"]:
        lines += ['No mechanisms detected by the current rule set.', '']
    for c in analysis["concepts"]:
        lines.extend([f'### {c["label"]}', '', c['description'], '',
                      f'Evidence step IDs: `{", ".join(c["step_ids"])}`. '
                      f'Basis: {c["basis"]}. Status: `{c["status"]}`.', ''])
    lines += ['## Explanatory backbone (heuristic, NOT a formal proof)', '']
    by_id = {step['id']: step for step in analysis['steps']}
    for sid in analysis['backbone_step_ids']:
        step = by_id[sid]
        lines.append(f'- **{sid}: {step["label"]}** — {step["statement"]}')
    lines += ['', '## Counterfactual research questions', '']
    for question in analysis['questions']:
        lines.extend([f'- **{question["question"]}**', f'  - Suggested approach: {question["method"]}'])
    lines += ['', '## Complete annotated trace', '']
    for step in analysis['steps']:
        ev = step.get('evidence')
        source = (f' `{ev["file"]}:{ev["line_start"]}`' if ev else ' no source-range claim')
        lines.append(
            f'- `{step["id"]}` **{step["label"]}** '
            f'(depends: {", ".join(step["depends_on"]) or "none"}; role: {step["role"]})'
            f': {step["statement"]} —{source}'
        )
    lines += ['', '## Trust boundaries', '']
    lines.extend(f'- {note}' for note in analysis['trust_notes'])
    return '\n'.join(lines) + '\n'


def dot_graph(analysis: dict) -> str:
    def q(v: object) -> str:
        return json.dumps(str(v), ensure_ascii=False)
    lines = ['digraph ProofScope {', '  rankdir=LR;', '  graph [fontname="Arial", label="ProofScope: interpretive graph (not certified)", labelloc=t];',
             '  node [shape=box, style="rounded,filled", fillcolor="#e8efff", fontname="Arial"];']
    for step in analysis['steps']:
        fill = '#daeade' if step['role'] == 'key' else '#fae4cf' if step['role'] == 'conclusion' else '#e8efff'
        lines.append(f'  {q(step["id"])} [label={q(step["id"] + ": " + step["label"])}, fillcolor={q(fill)}];')
        for dep in step['depends_on']:
            lines.append(f'  {q(dep)} -> {q(step["id"])};')
    return '\n'.join(lines + ['}']) + '\n'


_HTML = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>ProofScope — offline atlas</title>
<style>
:root{--bg:#0b1020;--surface:#151e33;--text:#eff4ff;--muted:#a8b6d1;--line:#35445d;--indigo:#8c99ff;--mint:#8ce5c9;--gold:#ffd498}
*{box-sizing:border-box}body{background:var(--bg);color:var(--text);font:15px/1.6 system-ui,-apple-system,Segoe UI,sans-serif;margin:0}
header{padding:2rem max(1rem,calc((100% - 1100px)/2));background:linear-gradient(120deg,#252c58,#0c2534);border-bottom:1px solid var(--line)}
h1{font-size:2.2rem;letter-spacing:-.04em;margin:.2rem 0}.eyebrow{color:var(--mint);text-transform:uppercase;letter-spacing:.13em;font-weight:800;font-size:.74rem}
main{max-width:1100px;margin:auto;padding:1rem;display:grid;grid-template-columns:1fr 1fr;gap:1rem}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:1.25rem;min-width:0}.full{grid-column:1/-1}
h2{font-size:1.1rem;color:var(--mint);margin-top:0}h3{font-size:1rem;margin:.2rem 0;color:var(--text)}p{margin:.4rem 0 .8rem}small,.muted{color:var(--muted)}
.tag{color:var(--bg);background:var(--gold);font-size:.72rem;font-weight:700;border-radius:5px;padding:.15rem .4rem;display:inline-block;margin-right:.35rem}
.tag.verified{background:var(--mint)}.tag.unknown{background:#a8b6d1}
.step{padding:.8rem;margin:.6rem 0;border:1px solid var(--line);border-radius:9px;background:#11192b}
.step.key{border-left:4px solid var(--mint)}.step.conclusion{border-left:4px solid var(--gold)}
.step mark{color:var(--text);background:transparent;border-bottom:1px dotted var(--indigo)}
.concept{padding:.75rem 0;border-bottom:1px solid var(--line)}
input{background:#0b1020;color:var(--text);border:1px solid var(--line);border-radius:8px;width:100%;padding:.65rem;margin:.4rem 0}
.graphwrap{width:100%;overflow:auto;border-radius:9px;border:1px solid var(--line);background:#0d1425}svg{display:block;max-width:none}
.graphnode{cursor:pointer}.graphnode rect{fill:#253556;stroke:#8598c8;stroke-width:1}.graphnode:hover rect{fill:#245c61;stroke:#8ce5c9;stroke-width:2}
.graphnode text{fill:#f0f4ff;font-family:system-ui,sans-serif;font-size:13px;pointer-events:none}
.graphedge{stroke:#6d83aa;fill:none;stroke-width:1.8;opacity:.7}
code{overflow-wrap:anywhere;color:#e4ddff}.sequence{font-family:ui-monospace,monospace;color:var(--indigo)}
a{color:var(--mint)}ul{padding-left:1.2rem}li{margin:.35rem 0}button{color:var(--bg);border:0;border-radius:6px;background:var(--mint);padding:.35rem .65rem;cursor:pointer;margin:.2rem}
@media(max-width:700px){main{grid-template-columns:1fr}.panel{grid-column:1/-1}}
</style></head><body>
<header><div class="eyebrow">ProofScope / v0.1 / offline conceptual atlas</div><h1 id="title"></h1><p id="statement"></p><div id="status"></div></header>
<main><section class="panel"><h2>Concept hypotheses</h2><div id="concepts"></div></section>
<section class="panel"><h2>Explanatory backbone</h2><p class="muted">Selected heuristically; not a formal proof-minimization result.</p><div id="backbone"></div></section>
<section class="panel full"><h2>Conceptual dependency map</h2><p class="muted">Illustrative input DAG, not verified proof-term dependencies. Select a node to inspect its associated step.</p><div class="graphwrap" id="graph"></div></section>
<section class="panel full"><h2>Annotated proof trace</h2><input id="filter" type="search" placeholder="Filter steps by lemma, text, tag, or ID" aria-label="Filter proof steps"/><div id="steps"></div></section>
<section class="panel"><h2>Counterfactual questions</h2><div id="questions"></div></section>
<section class="panel"><h2>Trust and provenance</h2><div id="trust"></div></section></main>
<script type="application/json" id="data">__PROOFSCOPE_DATA__</script>
<script>
'use strict';
const report=JSON.parse(document.querySelector('#data').textContent);
const root=id=>document.getElementById(id);
const e=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
root('title').textContent=report.title;root('statement').textContent=report.statement;
let verification=report.verification;
root('status').append(e('span',verification.status,'tag '+(verification.status==='FILE_ACCEPTED_BY_LEAN'?'verified':'unknown')));
root('status').append(e('small',' '+verification.scope));
for(const c of report.concepts){const d=e('div',undefined,'concept');d.append(e('h3',c.label));d.append(e('p',c.description));d.append(e('small','INTERPRETIVE • '+c.basis+' • source steps: '+c.step_ids.join(', ')));root('concepts').append(d);}
if(!report.concepts.length)root('concepts').append(e('p','No concepts found by the baseline rules.'));
const steps=Object.fromEntries(report.steps.map(s=>[s.id,s]));
// Build a deterministic local SVG from the supplied interpretive DAG. No external libraries.
(function renderGraph(){
  const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');
  const groups=new Map();for(const s of report.steps){if(!groups.has(s.depth))groups.set(s.depth,[]);groups.get(s.depth).push(s);}
  const maxdepth=Math.max(0,...groups.keys()),maxcol=Math.max(1,...[...groups.values()].map(v=>v.length));
  const width=Math.max(760,(maxdepth+1)*205+60),height=Math.max(240,maxcol*110+65);
  svg.setAttribute('viewBox',`0 0 ${width} ${height}`);svg.setAttribute('width',width);svg.setAttribute('height',height);
  const positions={};for(const [depth,arr] of groups){for(let i=0;i<arr.length;i++){const y=(i+1)*height/(arr.length+1);positions[arr[i].id]={x:40+depth*205,y};}}
  const defs=document.createElementNS(ns,'defs'),marker=document.createElementNS(ns,'marker');marker.setAttribute('id','arrow');marker.setAttribute('markerWidth','8');marker.setAttribute('markerHeight','8');marker.setAttribute('refX','6');marker.setAttribute('refY','3');marker.setAttribute('orient','auto');const point=document.createElementNS(ns,'path');point.setAttribute('d','M0,0 L6,3 L0,6 z');point.setAttribute('fill','#8093be');marker.append(point);defs.append(marker);svg.append(defs);
  for(const s of report.steps){const to=positions[s.id];for(const d of s.depends_on){const from=positions[d];const edge=document.createElementNS(ns,'path');const x1=from.x+142,x2=to.x;const c1=x1+30,c2=x2-30;edge.setAttribute('d',`M${x1},${from.y} C${c1},${from.y} ${c2},${to.y} ${x2},${to.y}`);edge.setAttribute('class','graphedge');edge.setAttribute('marker-end','url(#arrow)');svg.append(edge);}}
  for(const s of report.steps){const {x,y}=positions[s.id];const g=document.createElementNS(ns,'g');g.setAttribute('class','graphnode');g.setAttribute('tabindex','0');g.setAttribute('role','button');g.setAttribute('aria-label',`Inspect ${s.id}: ${s.label}`);const r=document.createElementNS(ns,'rect');r.setAttribute('x',x);r.setAttribute('y',y-25);r.setAttribute('width',142);r.setAttribute('height',50);r.setAttribute('rx',8);g.append(r);const t=document.createElementNS(ns,'text');t.setAttribute('x',x+9);t.setAttribute('y',y-5);t.textContent=s.id;g.append(t);const title=document.createElementNS(ns,'text');title.setAttribute('x',x+9);title.setAttribute('y',y+14);title.textContent=s.label.length>18?s.label.slice(0,17)+'…':s.label;g.append(title);const click=()=>{root('filter').value=s.id;renderSteps();root('filter').scrollIntoView({behavior:'smooth',block:'center'});};g.addEventListener('click',click);g.addEventListener('keydown',ev=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();click();}});svg.append(g);}
  root('graph').append(svg);
})();
for(const sid of report.backbone_step_ids){const s=steps[sid];const d=e('div',undefined,'step');d.append(e('small',sid+' · '+s.role));d.append(e('h3',s.label));d.append(e('p',s.statement));root('backbone').append(d);}
function renderSteps(){root('steps').replaceChildren();const val=root('filter').value.toLowerCase();for(const s of report.steps){if(!JSON.stringify(s).toLowerCase().includes(val))continue;const d=e('div',undefined,'step '+s.role);d.append(e('span',s.id,'sequence'));d.append(e('h3',s.label));d.append(e('p',s.statement));d.append(e('small','dependencies: '+(s.depends_on.join(', ')||'none')+' · tags: '+(s.tags.join(', ')||'none')+' · depth: '+s.depth));if(s.evidence)d.append(e('p',s.evidence.file+':'+s.evidence.line_start,'muted'));root('steps').append(d);}}
root('filter').addEventListener('input',renderSteps);renderSteps();
for(const q of report.questions){const d=e('div',undefined,'concept');d.append(e('h3',q.question));d.append(e('p',q.method));root('questions').append(d);}
root('trust').append(e('p','PROVENANCE: '+report.provenance));for(const t of report.trust_notes)root('trust').append(e('p','• '+t));
</script></body></html>'''


def html_atlas(analysis: dict) -> str:
    # Prevent source content from terminating the JSON script element.
    payload = json.dumps(analysis, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    return _HTML.replace('__PROOFSCOPE_DATA__', payload)


def write_outputs(analysis: dict, output_dir: str | Path, formats: tuple[str, ...] = ('md', 'json', 'dot', 'html')) -> list[Path]:
    dest = Path(output_dir)
    dest.mkdir(parents=True, exist_ok=True)
    results = []
    renderers = {
        'md': lambda: markdown_report(analysis),
        'dot': lambda: dot_graph(analysis),
        'html': lambda: html_atlas(analysis),
        'json': lambda: json.dumps(analysis, ensure_ascii=False, indent=2) + '\n',
    }
    for ext in formats:
        if ext not in renderers:
            raise ValueError(f'Unsupported format: {ext}')
        path = dest / f'proofscope.{ext}'
        # LF on every platform, so regenerated reports are byte-identical to the committed examples.
        path.write_text(renderers[ext](), encoding='utf-8', newline='\n')
        results.append(path)
    return results
