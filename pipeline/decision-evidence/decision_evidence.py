"""Generate Stage 6 evidence checks from the preserved ARI exports.
No external dependencies. Source observations are not independently validated.
"""
import csv
from collections import defaultdict
from pathlib import Path
import argparse

def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)

def build(manual_file, demo_folder, public_folder, out):
    manual=read_csv(manual_file)
    audit={r["measure"]:int(r["count"]) for r in read_csv(public_folder/"audit.csv")}
    demo_audit={r["measure"]:int(r["count"]) for r in read_csv(demo_folder/"audit.csv")}
    by_pn=defaultdict(list)
    for r in manual:
        by_pn[r["parent_pn"]].append(r)
    decisions=[]
    for pn, records in by_pn.items():
        visit_status={r["visit_review"] for r in records}
        ready=visit_status=={"checked"}
        evidence=[r for r in records if r["kind"] in {"material","coverage","term"}]
        for r in evidence:
            status=r["status"]
            conclusion={"replaced":"Replacement recorded; exact child part ID and quantity must be checked before procurement.",
                        "required":"Requirement documented; do not assume installed.",
                        "listed":"Listed item; installation is unverified.",
                        "empty":"No material entries; actual consumption unknown.",
                        "conditional":"Conditional charge only; not proof of actual expense or BER."}.get(status,"Review evidence.")
            decisions.append(dict(dataset="public_manual_prototype",parent=pn,visit=r["visit"],question=r["subject"],recorded_status=status,source_observation=r["detail"],decision_support=conclusion if ready else "Hold: unresolved identity.",evidence_id=r["id"],source=r["url"],locator=r["locator"]))
        if not ready:
            r=records[0]
            decisions.append(dict(dataset="public_manual_prototype",parent=pn,visit=r["visit"],question="Identity linkage",recorded_status="hold",source_observation="Conflicting serial readings",decision_support="Do not pool this repair visit or link histories until verified.",evidence_id=r["id"],source=r["url"],locator=r["locator"]))
    pair=next(r for r in read_csv(demo_folder/"associations.csv") if r["A"]=="finding/WEAR" and r["B"]=="performed_part/KIT-7")
    assert int(pair["both"])==24 and int(pair["A_visits"])==30 and int(pair["eligible_visits"])==120
    assert abs(float(pair["lift"])-3)<1e-10
    assert audit["eligible_visits"]==0 and audit["verified"]==0
    assert len({r["visit"] for r in manual})==4 and len(manual)==34
    assert any(r["recorded_status"]=="conditional" for r in decisions)
    assert any(r["recorded_status"]=="hold" for r in decisions)
    assert any(r["recorded_status"]=="listed" and "unverified" in r["decision_support"] for r in decisions)
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/"decision_evidence.csv",decisions)
    metrics=[dict(dataset="public_OCR_graph",metric="eligible visits for analytics",value=audit["eligible_visits"],interpretation="No population rate or savings may be estimated"),
             dict(dataset="public_OCR_graph",metric="verified relationships",value=audit["verified"],interpretation="Candidate links require review"),
             dict(dataset="fictional_demo",metric="eligible visits",value=demo_audit["eligible_visits"],interpretation="Constructed arithmetic example only"),
             dict(dataset="fictional_demo",metric="visits with wear and kit installed",value=pair["both"],interpretation="Not a causal finding"),
             dict(dataset="fictional_demo",metric="confidence (% of wear visits)",value=100*float(pair["confidence"]),interpretation="Not a real-world probability"),
             dict(dataset="fictional_demo",metric="lift",value=pair["lift"],interpretation="Not a validated forecasting result")]
    write_csv(out/"readiness.csv",metrics)
    print(f"Generated {len(decisions)} decision-evidence records and {len(metrics)} readiness metrics. Checks passed.")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("manual",type=Path);p.add_argument("demo",type=Path);p.add_argument("public",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();build(a.manual,a.demo,a.public,a.output)
