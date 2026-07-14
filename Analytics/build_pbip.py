# -*- coding: utf-8 -*-
"""Bangun proyek Power BI (PBIP) — model TMDL (M inline) + laporan PBIR (format
enhanced report). Dibuka langsung oleh Power BI Desktop; Refresh lalu Save as .pbix."""
import os, json, uuid, shutil
import build_pbit as B

BASE=r"D:/Project/Machine_Learning/Analisis_bisnis_pariwisata_BI"
ROOT=f"{BASE}/PowerBI"
NAME="BI_Pariwisata_Yogyakarta"
SM=f"{ROOT}/{NAME}.SemanticModel"
RP=f"{ROOT}/{NAME}.Report"

def wf(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path,"w",encoding="utf-8",newline="\n") as f: f.write(text)

for d in (SM,RP):
    if os.path.isdir(d): shutil.rmtree(d)

def qname(nm): return f"'{nm}'" if any(c in nm for c in " %/()-") else nm

# ===================== SEMANTIC MODEL (TMDL) =====================
def tmdl_table(t):
    L=[f"table {t['name']}"]
    if t.get("dataCategory"): L.append(f"\tdataCategory: {t['dataCategory']}")
    L.append("")
    for c in t["columns"]:
        L.append(f"\tcolumn {qname(c['name'])}")
        L.append(f"\t\tdataType: {c['dataType']}")
        if c.get("formatString"): L.append(f"\t\tformatString: {c['formatString']}")
        L.append(f"\t\tsummarizeBy: {c.get('summarizeBy','none')}")
        L.append(f"\t\tsourceColumn: {c['name']}")
        if c.get("sortByColumn"): L.append(f"\t\tsortByColumn: {c['sortByColumn']}")
        L.append("")
    for m in t.get("measures",[]):
        L.append(f"\tmeasure {qname(m['name'])} = {m['expression']}")
        if m.get("formatString"): L.append(f"\t\tformatString: {m['formatString']}")
        L.append("")
    p=t["partitions"][0]["source"]["expression"]
    L.append(f"\tpartition {t['name']} = m")
    L.append("\t\tmode: import")
    L.append("\t\tsource =")
    for line in p: L.append("\t\t\t"+line)
    L.append("")
    return "\n".join(L)

for t in B.model["model"]["tables"]:
    wf(f"{SM}/definition/tables/{t['name']}.tmdl", tmdl_table(t))

rl=[]
for r in B.model["model"]["relationships"]:
    rl+= [f"relationship {r['name']}",
          f"\tfromColumn: {r['fromTable']}.{r['fromColumn']}",
          f"\ttoColumn: {r['toTable']}.{r['toColumn']}",""]
wf(f"{SM}/definition/relationships.tmdl", "\n".join(rl))

qorder=json.dumps([t["name"] for t in B.model["model"]["tables"]])
wf(f"{SM}/definition/model.tmdl",
   "model Model\n\tculture: id-ID\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
   "\tsourceQueryCulture: id-ID\n\n\tdataAccessOptions\n\t\tlegacyRedirects\n"
   "\t\treturnErrorValuesAsNull\n\n"
   f"\tannotation PBI_QueryOrder = {qorder}\n\n"
   "\tannotation __PBI_TimeIntelligenceEnabled = 0\n")
wf(f"{SM}/definition/database.tmdl", "database\n\tcompatibilityLevel: 1567\n")
wf(f"{SM}/definition.pbism", json.dumps({"version":"4.2","settings":{}},indent=2))
wf(f"{SM}/.platform", json.dumps({
    "$schema":"https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
    "metadata":{"type":"SemanticModel","displayName":NAME},
    "config":{"version":"2.0","logicalId":str(uuid.uuid4())}},indent=2))

# ===================== REPORT (PBIR) =====================
SCH="https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
def vid(): return uuid.uuid4().hex[:20]

def pbir_field(f):
    kind="Measure" if f["measure"] else "Column"
    return {kind:{"Expression":{"SourceRef":{"Entity":f["entity"]}},"Property":f["prop"]}}

def make_visual(spec):
    qstate={}
    for role,fs in spec["roles"].items():
        projs=[]
        for f in fs:
            projs.append({"field":pbir_field(f),
                          "queryRef":f'{f["entity"]}.{f["prop"]}',
                          "nativeQueryRef":f["prop"]})
        qstate[role]={"projections":projs}
    vis={"visualType":spec["vtype"],
         "query":{"queryState":qstate},
         "drillFilterOtherVisuals":True}
    if spec.get("objects"):
        vis["objects"]=spec["objects"]
    if spec.get("title"):
        safe=spec["title"].replace("'"," ")
        vis["visualContainerObjects"]={"title":[{"properties":{
            "text":{"expr":{"Literal":{"Value":"'%s'"%safe}}},
            "show":{"expr":{"Literal":{"Value":"true"}}}}}]}
    return {"$schema":f"{SCH}/visualContainer/1.0.0/schema.json",
            "name":vid(),
            "position":{"x":spec["x"],"y":spec["y"],"z":spec["tab"],
                        "width":spec["w"],"height":spec["h"],"tabOrder":spec["tab"]},
            "visual":vis}

pagenames=[]
for i,pg in enumerate(B.PAGES):
    pn=f"page{i+1:02d}"
    pagenames.append(pn)
    wf(f"{RP}/definition/pages/{pn}/page.json", json.dumps({
        "$schema":f"{SCH}/page/1.0.0/schema.json",
        "name":pn,"displayName":pg["display"],
        "displayOption":"FitToPage","height":720,"width":1280},indent=2))
    for spec in pg["specs"]:
        vj=make_visual(spec)
        wf(f"{RP}/definition/pages/{pn}/visuals/{vj['name']}/visual.json",
           json.dumps(vj,ensure_ascii=False,indent=2))

wf(f"{RP}/definition/pages/pages.json", json.dumps({
    "$schema":f"{SCH}/pagesMetadata/1.0.0/schema.json",
    "pageOrder":pagenames,"activePageName":pagenames[0]},indent=2))
wf(f"{RP}/definition/report.json", json.dumps({
    "$schema":f"{SCH}/report/1.0.0/schema.json",
    "themeCollection":{"baseTheme":{"name":"CY26SU04",
        "reportVersionAtImport":"5.72","type":"SharedResources"}},
    "layoutOptimization":"None",
    "settings":{"useStylableVisualContainerHeader":True}},indent=2))
wf(f"{RP}/definition/version.json", json.dumps({
    "$schema":f"{SCH}/versionMetadata/1.0.0/schema.json",
    "version":"2.0.0"},indent=2))   # versionMetadata WAJIB major.minor.patch (patch=0); "4.0" invalid -> report gagal render
wf(f"{RP}/definition.pbir", json.dumps({
    "$schema":"https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/1.0.0/schema.json",
    "version":"4.0",
    "datasetReference":{"byPath":{"path":f"../{NAME}.SemanticModel"}}},indent=2))
wf(f"{RP}/.platform", json.dumps({
    "$schema":"https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
    "metadata":{"type":"Report","displayName":NAME},
    "config":{"version":"2.0","logicalId":str(uuid.uuid4())}},indent=2))

wf(f"{ROOT}/{NAME}.pbip", json.dumps({
    "$schema":"https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
    "version":"1.0",
    "artifacts":[{"report":{"path":f"{NAME}.Report"}}],
    "settings":{"enableAutoRecovery":True}},indent=2))

print("PBIP + PBIR dibuat.")
print("  halaman:",[p['display'] for p in B.PAGES],
      "| total visual:",sum(len(p['specs']) for p in B.PAGES))
