#!/usr/bin/env python3
"""Test the skill's scripts on a small made-up model: a footing, a wall stem and a barrier, 40 to 44 m long, built by
three activities of a P6 file. Everything is written to a temporary folder; nothing is left in the skill.

  python tests/run_tests.py                 # run the tests
  python tests/run_tests.py --fixture DIR   # only write the made-up model.ifc, schedule.xml and meshes.json to DIR
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, "..", "scripts")
CH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"


def gid(key):
    n, s = uuid.uuid5(uuid.NAMESPACE_URL, "ifc-4d-cost-test/" + key).int, ""
    for _ in range(22):
        s, n = CH[n % 64] + s, n // 64
    return s


# name, class, predefined type, x0, x1, y0, y1, z0, z1
BOXES = [("Wall footing", "IFCFOOTING", ".STRIP_FOOTING.", 0, 40, -2, 2, 0, 1),
         ("Wall stem", "IFCWALL", ".RETAININGWALL.", 0, 40, -0.3, 0.3, 1, 5),
         ("Barrier", "IFCWALL", ".PARAPET.", 0, 44, -0.3, 0.3, 5, 6),
         ("Survey marker", "IFCBUILDINGELEMENTPROXY", ".NOTDEFINED.", 50, 51, 5, 6, 0, 1)]
G = {b[0]: gid(b[0]) for b in BOXES}


def model_ifc():
    L = ["ISO-10303-21;", "HEADER;", "FILE_DESCRIPTION(('ViewDefinition [ReferenceView]'),'2;1');",
         "FILE_NAME('model.ifc','2027-01-04T00:00:00',('Test'),('Test'),'','','');", "FILE_SCHEMA(('IFC4X3_ADD2'));", "ENDSEC;", "DATA;",
         f"#1= IFCPROJECT('{gid('project')}',$,'Test wall',$,$,$,$,(#20),#10);",
         "#10= IFCUNITASSIGNMENT((#11,#12,#13));", "#11= IFCSIUNIT(*,.LENGTHUNIT.,$,.METRE.);",
         "#12= IFCSIUNIT(*,.AREAUNIT.,$,.SQUARE_METRE.);", "#13= IFCSIUNIT(*,.VOLUMEUNIT.,$,.CUBIC_METRE.);",
         "#20= IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.E-05,#21,$);", "#21= IFCAXIS2PLACEMENT3D(#22,$,$);",
         "#22= IFCCARTESIANPOINT((0.,0.,0.));", "#23= IFCDIRECTION((0.,0.,1.));",
         "#25= IFCGEOMETRICREPRESENTATIONSUBCONTEXT('Body','Model',*,*,*,*,#20,$,.MODEL_VIEW.,$);",
         f"#30= IFCSITE('{gid('site')}',$,'Site',$,$,#31,$,$,.ELEMENT.,$,$,$,$,$);", "#31= IFCLOCALPLACEMENT($,#21);",
         f"#32= IFCBUILDING('{gid('building')}',$,'Wall',$,$,#33,$,$,.ELEMENT.,$,$,$);", "#33= IFCLOCALPLACEMENT(#31,#21);",
         f"#34= IFCBUILDINGSTOREY('{gid('storey')}',$,'Wall line',$,$,#35,$,$,.ELEMENT.,0.);", "#35= IFCLOCALPLACEMENT(#33,#21);",
         f"#36= IFCRELAGGREGATES('{gid('agg1')}',$,$,$,#1,(#30));", f"#37= IFCRELAGGREGATES('{gid('agg2')}',$,$,$,#30,(#32));",
         f"#38= IFCRELAGGREGATES('{gid('agg3')}',$,$,$,#32,(#34));"]
    n, els = 100, []
    for name, cls, pt, x0, x1, y0, y1, z0, z1 in BOXES:
        lx, ly, h = x1 - x0, y1 - y0, z1 - z0
        L += [f"#{n}= IFCCARTESIANPOINT(({x0:.1f},{y0:.1f},{z0:.1f}));", f"#{n + 1}= IFCAXIS2PLACEMENT3D(#{n},$,$);",
              f"#{n + 2}= IFCLOCALPLACEMENT(#35,#{n + 1});", f"#{n + 3}= IFCCARTESIANPOINT(({lx / 2:.2f},{ly / 2:.2f}));",
              f"#{n + 4}= IFCAXIS2PLACEMENT2D(#{n + 3},$);", f"#{n + 5}= IFCRECTANGLEPROFILEDEF(.AREA.,$,#{n + 4},{lx:.2f},{ly:.2f});",
              f"#{n + 6}= IFCEXTRUDEDAREASOLID(#{n + 5},#21,#23,{h:.2f});", f"#{n + 7}= IFCSHAPEREPRESENTATION(#25,'Body','SweptSolid',(#{n + 6}));",
              f"#{n + 8}= IFCPRODUCTDEFINITIONSHAPE($,$,(#{n + 7}));", f"#{n + 9}= {cls}('{G[name]}',$,'{name}',$,$,#{n + 2},#{n + 8},$,{pt});"]
        els.append(n + 9)
        n += 10
    L += [f"#{n}= IFCRELCONTAINEDINSPATIALSTRUCTURE('{gid('contain')}',$,$,$,({','.join('#%d' % e for e in els)}),#34);",
          "ENDSEC;", "END-ISO-10303-21;", ""]
    return "\r\n".join(L)


def act(oid, aid, name, hours, es, ef, ls, lf):
    return (f"<Activity><ObjectId>{oid}</ObjectId><Id>{aid}</Id><Name>{name}</Name><CalendarObjectId>1</CalendarObjectId>"
            f"<PlannedDuration>{hours}</PlannedDuration><Status>Not Started</Status><Type>Task Dependent</Type>"
            f"<RemainingEarlyStartDate>{es}T08:00:00</RemainingEarlyStartDate><RemainingEarlyFinishDate>{ef}T17:00:00</RemainingEarlyFinishDate>"
            f"<RemainingLateStartDate>{ls}T08:00:00</RemainingLateStartDate><RemainingLateFinishDate>{lf}T17:00:00</RemainingLateFinishDate></Activity>")


def schedule_xml():
    wk = "".join(f"<StandardWorkHours><DayOfWeek>{d}</DayOfWeek>" + ("<WorkTime><Start>08:00:00</Start><Finish>16:59:00</Finish></WorkTime>"
                 if d not in ("Saturday", "Sunday") else '<WorkTime xsi:nil="true"/>') + "</StandardWorkHours>"
                 for d in ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"))
    rel = lambda o, p, s: (f"<Relationship><ObjectId>{o}</ObjectId><PredecessorActivityObjectId>{p}</PredecessorActivityObjectId>"
                           f"<SuccessorActivityObjectId>{s}</SuccessorActivityObjectId><Type>Finish to Start</Type><Lag>0</Lag></Relationship>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<APIBusinessObjects xmlns="http://xmlns.oracle.com/Primavera/P6/V8.3/API/BusinessObjects" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            f"<Calendar><ObjectId>1</ObjectId><Name>Five day</Name><HoursPerDay>8</HoursPerDay><StandardWorkWeek>{wk}</StandardWorkWeek>"
            '<HolidayOrExceptions><HolidayOrException><Date>2027-03-05T00:00:00</Date><WorkTime xsi:nil="true"/></HolidayOrException></HolidayOrExceptions></Calendar>'
            "<Project><ObjectId>10</ObjectId><Id>TEST</Id><Name>Test wall</Name><DataDate>2027-03-01T08:00:00</DataDate>"
            + act(101, "A100", "Footing form and place", 40, "2027-03-01", "2027-03-08", "2027-03-09", "2027-03-15")
            + act(102, "A110", "Wall form and place", 32, "2027-03-09", "2027-03-12", "2027-03-16", "2027-03-19")
            + act(103, "A120", "Barrier", 24, "2027-03-15", "2027-03-17", "2027-03-22", "2027-03-24")
            + act(109, "A900", "Paving", 40, "2027-03-25", "2027-03-31", "2027-03-25", "2027-03-31")
            + rel(1, 101, 102) + rel(2, 102, 103) + rel(3, 103, 109) + "</Project></APIBusinessObjects>\n")


def box_mesh(x0, x1, y0, y1, z0, z1):
    V = [[x, y, z] for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    F = [[0, 2, 3], [0, 3, 1], [4, 5, 7], [4, 7, 6], [0, 1, 5], [0, 5, 4], [2, 6, 7], [2, 7, 3], [0, 4, 6], [0, 6, 2], [1, 3, 7], [1, 7, 5]]
    return V, F


def meshes_json():
    out = []
    for name, cls, pt, x0, x1, y0, y1, z0, z1 in BOXES:
        V, F = box_mesh(x0, x1, y0, y1, z0, z1)
        out.append({"g": G[name], "name": name, "cls": cls.title().replace("Ifc", "Ifc"), "storey": "Wall line",
                    "vol": (x1 - x0) * (y1 - y0) * (z1 - z0), "v": V, "f": F})
    return {"elements": out}


def write_fixture(d):
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "model.ifc"), "w", newline="").write(model_ifc())
    open(os.path.join(d, "schedule.xml"), "w").write(schedule_xml())
    json.dump(meshes_json(), open(os.path.join(d, "meshes.json"), "w"))


FAILS = []


def check(ok, what):
    print(("  ok    " if ok else "  FAIL  ") + what)
    if not ok:
        FAILS.append(what)


def run(*args, expect_fail=False):
    p = subprocess.run([sys.executable] + list(args), capture_output=True, text=True)
    if (p.returncode != 0) != expect_fail:
        print(p.stdout, p.stderr)
        raise SystemExit(f"unexpected exit {p.returncode}: {' '.join(args)}")
    return p


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--fixture":
        write_fixture(sys.argv[2])
        print("fixture written to", sys.argv[2])
        return
    d = tempfile.mkdtemp(prefix="ifc-4d-cost-test-")
    write_fixture(d)
    f = lambda n: os.path.join(d, n)

    print("p6_tasks.py")
    run(os.path.join(S, "p6_tasks.py"), f("schedule.xml"), "--ids", "A100,A110,A120", "--out", f("plan.json"))
    plan = json.load(open(f("plan.json")))
    T = {t["id"]: t for t in plan["tasks"]}
    check([t["id"] for t in plan["tasks"]] == ["A100", "A110", "A120"], "three activities, in early-start order")
    check([T[i]["od"] for i in ("A100", "A110", "A120")] == [5, 4, 3], "original durations 5, 4 and 3 days from hours")
    check([T[i]["tf"] for i in ("A100", "A110", "A120")] == [5, 5, 5], "total float 5 work days each, across the 5 March holiday")
    check(len(plan["links"]) == 2 and len(plan["outside_links"]) == 1, "two links among them, one to an activity outside")
    check(plan["calendars"]["Five day"]["nonwork"] == ["2027-03-05"], "the calendar's holiday is read")

    plan.update({"guid_seed": "test wall", "currency": "USD", "station_format": "plus",
                 "schedule": {"name": "Test wall schedule", "identification": "TEST", "creation_date": "2027-01-04T00:00:00",
                              "summary": {"id": "WALL", "name": "Test wall"}},
                 "cost_schedule": {"name": "Test wall estimate"},
                 "unscheduled_costs": [{"code": "X1", "description": "Mobilization", "cost": 800}],
                 "alignment": {"points": [[0, 0, 1000], [60, 0, 1060]]},
                 "psets": [{"name": "Test_AROW", "elements": [G["Wall stem"]],
                            "properties": {"A": "Form, Place", "Units": 4, "Height": 4.0,
                                           "Direct cost": {"value": 7000, "type": "IfcMonetaryMeasure"}}}]})
    T["A100"].update(elements=[G["Wall footing"]], cost_lines=[{"code": "C1", "description": "Footing concrete", "cost": 5000, "basis": "test"}])
    T["A110"].update(elements=[G["Wall stem"]], cost_lines=[{"code": "C2", "description": "Wall forms", "cost": 3000},
                                                            {"code": "C3", "description": "Wall concrete", "cost": 4000}])
    T["A120"].update(elements=[G["Barrier"]], cost_lines=[{"code": "C4", "description": "Barrier", "cost": 1500}])
    plan["cuts"] = [{"task": "A100", "elements": [G["Wall footing"]], "from": 1000, "to": 1040, "pieces": 5},
                    {"task": "A110", "elements": [G["Wall stem"]], "from": 1000, "to": 1040, "unit_length": 10},
                    {"task": "A120", "elements": [G["Barrier"]], "from": 1000, "to": 1040, "pieces": 3}]
    json.dump(plan, open(f("plan.json"), "w"), indent=1)

    print("cut_pieces.py")
    ext = run(os.path.join(S, "cut_pieces.py"), f("meshes.json"), f("plan.json"), "--extents").stdout
    check(re.search(r"Barrier\s+\S+\s+stations\s+1000\.000 to\s+1044\.000", ext) is not None, "--extents gives the barrier 1000 to 1044")
    p = run(os.path.join(S, "cut_pieces.py"), f("meshes.json"), f("plan.json"), f("pieces.json"))
    check("outside every cut rule" in p.stderr and "1040.00 to 1044.00" in p.stderr, "a barrier rule short of the model's end is reported")
    plan["cuts"][2]["to"] = 1044
    json.dump(plan, open(f("plan.json"), "w"), indent=1)
    p = run(os.path.join(S, "cut_pieces.py"), f("meshes.json"), f("plan.json"), f("pieces.json"))
    check("warning" not in p.stderr, "no warning once the rules reach the model's ends")
    P = json.load(open(f("pieces.json")))
    by = lambda n: [e for e in P["elements"] if e["name"] == n]
    check(len(by("Wall footing")) == 5 and len(by("Wall stem")) == 4 and len(by("Barrier")) == 3 and len(by("Survey marker")) == 1,
          "5 footing pieces, 4 wall units, 3 barrier pieces, the marker whole")
    check(abs(sum(e["m3"] for e in by("Wall footing")) - 160) < 0.01 and abs(sum(e["m3"] for e in by("Barrier")) - 26.4) < 0.01,
          "piece volumes add up to the elements' (160 and 26.4 m3)")
    U = P["units"]["A110"]
    check([u["day"] for u in U] == [1, 2, 3, 4] and all(abs(u["m3"] - 24) < 0.01 for u in U) and U[0]["from"] == 1000,
          "wall units 1 to 4 on work days 1 to 4, 24 m3 each, from the start station up")
    check(by("Survey marker")[0]["task"] is None, "an element no task names has no task")
    plan["cuts"][1]["direction"] = "down"
    json.dump(plan, open(f("plan_down.json"), "w"), indent=1)
    run(os.path.join(S, "cut_pieces.py"), f("meshes.json"), f("plan_down.json"), f("pieces_down.json"))
    Ud = json.load(open(f("pieces_down.json")))["units"]["A110"]
    check(Ud[0]["from"] == 1030 and Ud[-1]["from"] == 1000, "direction down builds unit 1 at the far end")

    print("write_schedule.py")
    p = run(os.path.join(S, "write_schedule.py"), f("model.ifc"), f("plan.json"), f("out.ifc"), "--units", f("pieces.json"))
    src, out = open(f("model.ifc"), newline="").read(), open(f("out.ifc"), newline="").read()
    cnt = lambda k: len(re.findall(r"^#\d+= %s\(" % k, out, re.M))
    check(cnt("IFCTASK") == 8, "8 IfcTask: 3 activities, 1 summary, 4 wall units")
    check(cnt("IFCRELSEQUENCE") == 2 and cnt("IFCWORKSCHEDULE") == 1 and cnt("IFCCOSTSCHEDULE") == 1, "2 links, one work schedule, one cost schedule")
    check(cnt("IFCCOSTITEM") == 8, "8 IfcCostItem: 3 activities, 4 lines, 1 with no activity")
    check(cnt("IFCRELASSIGNSTOPROCESS") == 3, "each activity's element assigned to it")
    check("total cost 14,300.00 USD" in p.stdout, "total cost 14,300 USD")
    a_, b_ = src.split("\r\n"), out.split("\r\n")
    changed = [l for l in a_ if l not in b_]
    check(len(changed) == 1 and changed[0].startswith("#10= IFCUNITASSIGNMENT"), "only the unit assignment line of the model changed")
    check(re.search(r"^#10= IFCUNITASSIGNMENT\(\(#11,#12,#13,#\d+\)\);\r?$", out, re.M) is not None, "the monetary unit is assigned")
    check("\n" not in out.replace("\r\n", ""), "the file keeps its CRLF line ends")
    check("'2027-03-09T08:00:00','2027-03-09T17:00:00','2027-03-09T08:00:00','2027-03-09T17:00:00','2027-03-16T08:00:00'" in out,
          "wall unit 1 on 9 March early, 16 March late")
    check("IFCMONETARYMEASURE(7000.00),#" in out and "IFCREAL(4.0)" in out and "IFCINTEGER(4)" in out, "typed property values")
    defined = set(re.findall(r"^#(\d+)=", out, re.M))
    used = set(re.findall(r"#(\d+)", re.sub(r"'(?:[^']|'')*'", "", out)))
    check(used <= defined, "every reference in the file is defined")
    gs = re.findall(r"^#\d+= IFC\w+\('([0-9A-Za-z_$]{22})'", out, re.M)
    check(len(gs) == len(set(gs)), "no GlobalId is used twice")
    p = run(os.path.join(S, "write_schedule.py"), f("out.ifc"), f("plan.json"), f("out2.ifc"), expect_fail=True)
    check("already holds" in p.stderr, "a second write of the same plan is refused")
    run(os.path.join(S, "write_schedule.py"), f("model.ifc"), f("plan.json"), f("out3.ifc"), "--units", f("pieces.json"))
    check(open(f("out3.ifc"), newline="").read() == out, "the same plan gives the same file")
    bare = dict(plan, unscheduled_costs=[], psets=[], tasks=[dict(t, cost_lines=[]) for t in plan["tasks"]])
    json.dump(bare, open(f("plan_bare.json"), "w"), indent=1)
    run(os.path.join(S, "write_schedule.py"), f("model.ifc"), f("plan_bare.json"), f("out4.ifc"))
    b4 = open(f("out4.ifc"), newline="").read()
    check(all(l in b4.split("\r\n") for l in a_) and "IFCMONETARYUNIT" not in b4 and "IFCCOSTSCHEDULE" not in b4,
          "a plan with no costs changes no line of the model and adds no currency")

    print("build_page.py")
    run(os.path.join(S, "build_page.py"), f("plan.json"), f("pieces.json"), f("page"))
    h = open(f("page/index.html"), encoding="utf-8").read()
    meta = json.loads(re.search(r"const META = (.*?);\nconst INLINE", h, re.S).group(1))
    check(len(meta["tasks"]) == 3 and meta["tasks"][1]["cost"] == 7000 and meta["unscheduled"][0]["cost"] == 800, "the page holds the tasks and costs")
    check(len(json.load(open(f("page/elements.json")))) == 13, "the page's data holds the 13 pieces")
    check("__TITLE__" not in h and "/*__META__*/" not in h, "the template's markers are filled")

    print(f"\n{'all tests passed' if not FAILS else str(len(FAILS)) + ' failed'}; files in {d}")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
