# software-deployment-readiness-checker

Check whether software packages are ready to deploy: each row gives the package, version, target host count and four yes/no gates (tested, rollback plan, signed package, change approval) — the readiness score is tested 25 + rollback plan 25 + signed 20 + change approval 20 + at least one target host 10 — READY at 90+, CONDITIONAL at 70–89, NOT READY below 70, with each package listing what it is missing.

Sample input is included (sample.csv with five packages, two ready).

## How to run

```sh
python3 main.py sample.csv
```

## Example output

```
Chrome 132.0.1: READY - score 100/100 (120 host(s))
VS Code 1.96.0: READY - score 100/100 (150 host(s))
Zoom 6.2.0: CONDITIONAL - score 80/100 (85 host(s)) - missing: signed package
Slack 4.40.0: NOT READY - score 55/100 (60 host(s)) - missing: rollback plan, change approval
Notepad++ 8.7.0: NOT READY - score 30/100 (40 host(s)) - missing: tested, rollback plan, change approval
2 ready, 1 conditional, 2 not ready out of 5 package(s).
```

Standard library only. Run the tests with `python3 -m unittest discover`.
