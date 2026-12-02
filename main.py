"""Check whether software packages are ready to deploy.

Usage: python3 main.py sample.csv
CSV columns: package,version,target_hosts,tested,rollback_plan,
signed,change_approved (yes/no). Readiness score out of 100:
tested 25, rollback plan 25, signed package 20, change approval
20, at least one target host 10. READY at 90+, CONDITIONAL at
70-89, NOT READY below 70. Results are sorted by score, highest
first, and each package lists what it is missing.
"""
import argparse, csv, sys

WEIGHTS = (("tested", 25, "tested"),
           ("rollback_plan", 25, "rollback plan"),
           ("signed", 20, "signed package"),
           ("change_approved", 20, "change approval"))

def check(rows):
    out = []
    skipped = 0
    for row in rows:
        try:
            package = row["package"].strip()
            version = row["version"].strip()
            hosts = int(row["target_hosts"])
            if not package or hosts < 0:
                raise ValueError("bad package")
        except (KeyError, AttributeError, ValueError, TypeError):
            skipped += 1
            continue
        score = 0
        missing = []
        for column, weight, label in WEIGHTS:
            if row.get(column, "").strip().lower() == "yes":
                score += weight
            else:
                missing.append(label)
        if hosts > 0:
            score += 10
        else:
            missing.append("target hosts")
        if score >= 90:
            verdict = "READY"
        elif score >= 70:
            verdict = "CONDITIONAL"
        else:
            verdict = "NOT READY"
        out.append({"package": package, "version": version, "hosts": hosts,
                    "score": score, "verdict": verdict, "missing": missing})
    out.sort(key=lambda p: (-p["score"], p["package"]))
    return out, skipped

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    args = parser.parse_args(argv)
    with open(args.path, newline="", encoding="utf-8") as f:
        results, skipped = check(list(csv.DictReader(f)))
    for r in results:
        line = (f"{r['package']} {r['version']}: {r['verdict']} - "
                f"score {r['score']}/100 ({r['hosts']} host(s))")
        if r["missing"]:
            line += f" - missing: {', '.join(r['missing'])}"
        print(line)
    counts = {v: sum(1 for r in results if r["verdict"] == v)
              for v in ("READY", "CONDITIONAL", "NOT READY")}
    print(f"{counts['READY']} ready, {counts['CONDITIONAL']} conditional, "
          f"{counts['NOT READY']} not ready out of {len(results)} package(s).")
    if skipped:
        print(f"Skipped {skipped} invalid row(s).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
