import sys, os, re, csv, collections
sys.path.insert(0, sys.argv[2]); import xlrd
D = sys.argv[1]
# bid item number -> description, from the activity inquiry report
bi = {}
for line in open(os.path.join(D, "MER99_activityInquiry_Report0.txt"), encoding="latin-1"):
    m = re.match(r"Biditem:\s+(\d+)\s+(.*\S)", line)
    if m: bi[int(m.group(1))] = m.group(2)
sh = xlrd.open_workbook(os.path.join(D, "MER99_HCSS_excel.xls")).sheet_by_index(0)
H = [str(sh.cell_value(0, c)) for c in range(sh.ncols)]
X = [dict(zip(H, [sh.cell_value(r, c) for c in range(sh.ncols)])) for r in range(1, sh.nrows)]
st = collections.defaultdict(list); dur = {}
for r in csv.reader(open(os.path.join(D, "MER99_HCSS_SureTrak.CSV"), encoding="latin-1")):
    if len(r) >= 9:
        k = (r[0].strip(), r[1].strip()[:30]); st[k].append((r[6].strip(), float(r[7] or 0))); dur[k] = float(r[2] or 0)
pat = re.compile(sys.argv[3], re.I)
for x in sorted(X, key=lambda x: (int(x["***Biditem"]), x["***Activity"])):
    b = int(x["***Biditem"]); bd = bi.get(b, "?")
    if not (pat.search(bd) or pat.search(str(x["Description"]))): continue
    k = (x["***Activity"], bd[:30])
    crew = st.get(k, [])
    lab = [c for c, v in crew if re.match(r"^(L\d*|LF|C\d+|E\d+|Z.*)$", c)]
    eq = [c for c, v in crew if c.startswith("8")]
    mat = [c for c, v in crew if c[0] in "2794" or (c.startswith("9") and c not in lab)]
    print(f"BI {b:3d} {bd[:34]:34s} | {x['***Activity']:8s} {x['Description'][:30]:30s} {x['Quantity']:>10,.1f} {x['Units']:3s} {dur.get(k,0):4.0f} d  ${x['Direct Total']:>10,.0f}")
    print(f"        labor {','.join(lab) or '-'} | equip {','.join(eq) or '-'} | mat/sub {','.join(mat) or '-'}")
