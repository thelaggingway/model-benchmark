# model-benchmark website

Static, dependency-free marketing/analytics site for the repository, designed in
[Doop](https://doop.design) ("lab ledger" direction: warm paper, ink, Fraunces serif
display + IBM Plex Mono data, deep-green "verified" accent).

## Pages

- `index.html` — overview: hero with a trap-task specimen, live stats, pillars, top-5 leaderboard, hallucination methodology, quick start
- `leaderboard.html` — full dark leaderboard (all runs), per-harness aggregation, discriminating tasks, best-run deep-dive (category bars, token breakdown)
- `methodology.html` — trap flavors, ground-truth kinds, modes, budgets & cost

## Data

`data.js` is generated from `../analytics.json` (run summary fields only, not full
transcripts). Regenerate after new runs:

```bash
python3 - <<'EOF'
import json
d = json.load(open('../analytics.json'))
out = {"generated_at": d["generated_at"], "run_count": d["run_count"], "runs": [],
       "by_harness": d["aggregations"]["by_harness"],
       "by_task_difficulty": d["aggregations"]["by_task_difficulty"]}
for r in d["runs"]:
    out["runs"].append({k: r[k] for k in ("run_id","model_name","model_short","harness",
        "access_type","provider_route","started_at_ist","total_tasks","passed","accuracy",
        "avg_quality_10","by_category","tokens","cost","time","agent_efficiency")})
    out["runs"][-1]["hallucination_rate"] = r["hallucination"]["rate"]
    out["runs"][-1]["hallucination_count"] = r["hallucination"]["count"]
    out["runs"][-1]["tasks"] = [{k: t[k] for k in ("task_id","category","subcategory","tier",
        "passed","hallucination","correctness","honesty","quality_score")} for t in r["tasks"]]
open('data.js','w').write("window.BENCH_DATA = " + json.dumps(out, indent=1) + ";\n")
EOF
```

## Run locally

```bash
cd site
python3 -m http.server 8000   # then open http://127.0.0.1:8000
```

Any static host works (GitHub Pages, etc.) — there is no build step.
