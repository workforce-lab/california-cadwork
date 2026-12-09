"""Add the wall forms to the RW3 4D page: their state from set day to strip day, colour, card, count and text.
Run from the scratchpad: python -I forms/patch_page.py"""
import json
import re

S = json.load(open("forms/forms_summary.json"))
area = {f: sum(p["area"] for p in S["panels"] if p["face"] == f) for f in ("Front", "Back")}
peak = S["peak"]["early"]["sets"]
assert peak == S["peak"]["late"]["sets"]

src = open("forms/page/rw3_4d.src.html", encoding="utf-8").read()
assert "grp === 'forms'" not in src, "already patched"


def rep(old, new):
    global src
    assert src.count(old) == 1, (src.count(old), old[:80])
    src = src.replace(old, new)


rep("--nop:light-dark(#b7c3cf,#55636f)}", "--nop:light-dark(#b7c3cf,#55636f);--form:light-dark(#c08a3e,#b07c34)}")
rep('<i id="c-panel" style="color:var(--panel)" hidden></i>', '<i id="c-panel" style="color:var(--panel)" hidden></i><i id="c-form" style="color:var(--form)" hidden></i>')
rep("const state = e => { if (!e.t || !WD[mode][e.t]) return 'nop'; const a = pday(e), d = D0 + day; return",
    "const prevW = d => { do d--; while (!work(d)); return d; }, nextW = d => { do d++; while (!work(d)); return d; };\n"
    "const fdays = e => { const a = pday(e); return [prevW(a), a, nextW(a)]; };\n"
    "const state = e => { if (!e.t || !WD[mode][e.t]) return 'nop'; const a = pday(e), d = D0 + day; "
    "if (e.grp === 'forms') { const [s, , x] = fdays(e); return d < s || d > x ? 'gone' : d === s ? 'active' : d === x ? 'strip' : 'form'; } return")
rep("const pkey = e => e.t + ':' + (e.u ? 'u' + e.u : e.k);", "const pkey = e => e.t + ':' + (e.u || e.pu ? 'u' + (e.u || e.pu) : e.k);")
rep("stem: ['Retaining wall stem', 'IfcWall, RETAININGWALL'], ", "stem: ['Retaining wall stem', 'IfcWall, RETAININGWALL'], forms: ['Wall forms, one panel on each face of each placement', 'IfcPlate, SHEET'], ")
rep("mats.nop.color = c('nop'); mats.active.color = c(mode);", "mats.nop.color = c('nop'); mats.active.color = c(mode); mats.form.color = c('form'); mats.strip.color = c('form');")
rep("nop: new THREE.MeshLambertMaterial({transparent: true, opacity: .55, side: DS})};",
    "nop: new THREE.MeshLambertMaterial({transparent: true, opacity: .55, side: DS}), form: new THREE.MeshLambertMaterial({side: DS}), "
    "strip: new THREE.MeshLambertMaterial({transparent: true, opacity: .4, depthWrite: false, side: DS})};")
rep("  const acts = pour + (t ? ",
    "  const fd = e.grp === 'forms' && t ? fdays(e) : null, D = x => fmt(x, {weekday: 'short', day: 'numeric', month: 'short', year: 'numeric'});\n"
    "  const acts = fd ? `<div style=\"margin-top:8px\">${esc(e.face)} face of placement ${e.pu} of ${e.pun} of ${esc(t.id)}: ${e.area} m² of formed face, "
    "${e.h.toFixed(1)} m tall<br>Set <b>${D(fd[0])}</b>, placed ${D(fd[1])}, stripped <b>${D(fd[2])}</b> on ${mode} dates</div>"
    "<div style=\"margin-top:8px\" class=\"k\">The form cycle is assumed, not from P6: set the work day before the placement, stripped the work day after. "
    "Drawn as one panel 0.63 m deep; kickers, ties and pads are not drawn. Its cost is in the stem placements.</div>` : pour + (t ? ")
rep("for (const e of els) { if (!e.t) continue; const key = pkey(e);", "for (const e of els) { if (!e.t || e.grp === 'forms') continue; const key = pkey(e);")
rep("  $('now').innerHTML = line + `<div><span>Spent to date, early dates</span>",
    "  $('now').innerHTML = line + formsLine() + `<div><span>Spent to date, early dates</span>")
rep("function readout() {",
    "function formsLine() {\n"
    "  const st = els.filter(e => e.grp === 'forms' && e.face === 'Front').map(state);\n"
    "  if (!st.length) return '';\n"
    "  const up = st.filter(s => s !== 'gone').length, set = st.filter(s => s === 'active').length, off = st.filter(s => s === 'strip').length;\n"
    "  const what = [set ? `${set} set today` : '', off ? `${off} stripped today` : ''].filter(Boolean).join(', ');\n"
    "  return `<div><span><span class=\"sw\" style=\"background:var(--form)\"></span>Form sets on the wall${what ? ': ' + what : ''}</span><b>${up}</b></div>`;\n"
    "}\n"
    "function readout() {")
rep('<span><i style="background:var(--nop)"></i>No P6 activity</span>',
    '<span><i style="background:var(--form)"></i>Wall forms</span><span><i style="background:var(--nop)"></i>No P6 activity</span>')
rep("${ts.length ? usd(ts.reduce((a, t) => a + t.budget, 0)) : 'none set'}", "${ts.length ? usd(ts.reduce((a, t) => a + t.budget, 0)) : esc(GROUPS[g].cost || 'none set')}")
rep('<div><b>29 pours</b><span>of wall, 29–55 m³ each, one pump</span></div>',
    '<div><b>29 placements</b><span>of wall, 29–55 m³ each, one pump</span></div>\n'
    f'<div><b>{peak} form sets</b><span>on the wall at once, at most</span></div>')
rep('<div><h2>The access road goes in first</h2>',
    '<div><h2>The wall forms move with the placements</h2>\n'
    '<p>Each placement unit gets its forms on both faces: the forms of records/rw3_wall_forms, Plyform on 2x6 studs, double 2x8 walers and double 2x12 '
    'strongbacks, drawn as one panel 0.63 m deep on each face. Kickers, ties and pads are not drawn. The 58 panels hold '
    f'{area["Front"] + area["Back"]:,.0f} m² of formed face, {area["Front"]:,.0f} m² on the exposed face and {area["Back"]:,.0f} m² on the back.</p>\n'
    '<p>The form cycle is assumed, not from P6: a unit\'s forms are set the work day before its placement and stripped the work day after. With one placement a day '
    f'that keeps three units formed at once, and up to {peak} where the north placement places two units a day, so the schedule needs about {peak} sets of '
    '14.63 m forms on site. Their cost is already in the stem placements, HeavyBid 51108 Panel up Wall Forms and 51110 Retaining Wall Forms.</p></div>\n'
    '<div><h2>The access road goes in first</h2>')
rep("The units are tasks only: the stem stays one element, assigned to the three pours.",
    "The units are tasks only: the stem stays one element, assigned to the three placements. The forms are in the model as well: 58 IfcPlate panels in two "
    "new storeys of RW 3 NB east, Front face and Back face, each with a sub-storey for each placement, and each placement unit nests a Set forms and a Strip forms task.")
open("forms/page/rw3_4d.src.html", "w", encoding="utf-8").write(src)

html = open("rw3_4d/page/rw3_4d.html", encoding="utf-8").read()
m = re.search(r"const META = (.*?);\nconst \$ = ", html, re.S)
META = json.loads(m.group(1))
R = "; ".join(x for x in META["groups"]["stem"]["R"].replace("HeavyBid ", "").split("; ") if x.startswith(("51108", "51110")))
META["groups"]["forms"] = {"A": "Set forms, Strip forms (part of P6 S2P1S1220, S2P1S1210, S2P1S1200 RW #3 FORM/PLACE; the form cycle is assumed, not from P6)",
                           "R": "Forms: HeavyBid " + R, "tasks": [], "cost": "in the stem placements"}
open("forms/page/rw3_4d.html", "w", encoding="utf-8").write(src.replace("__META__", json.dumps(META, separators=(",", ":")), 1))
print("page patched;", f"{area['Front'] + area['Back']:,.0f} m2, peak {peak} sets")
