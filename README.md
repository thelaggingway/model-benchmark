# model-benchmark

A tiered, **verifiable** capability benchmark for LLMs, built around three things
you actually care about:

1. **Research & anti-hallucination** — does the model admit what it doesn't know,
   or does it fabricate? Trap tasks where the *correct* answer is "I don't know"
   or "that premise is false."
2. **Coding** — frontend, backend, fundamentals, debugging, and "figure out how
   this tool/repo works and get it running." Every coding task has a **real test**
   that must pass.
3. **Cost & responsiveness** — tokens, USD cost, cost-per-correct-answer, and
   wall-clock time are tracked per task and per model.

Every task is **objectively scorable** (ground truth, runnable test, or a curated
answer key). No vibes-based grading.

---

## Quick start

```bash
cd model-benchmark
uv sync                      # install deps into .venv

uv run bench selftest        # verify the harness works (mock model, no keys/network)
uv run bench list            # see the 26 seed tasks
uv run bench validate        # confirm every coding task's ground truth actually works

# point a model at an OpenAI-compatible endpoint, then:
uv run bench run --model <id> --dry-run    # load tasks, make no API calls
uv run bench run --model <id>             # real run
```

## Configure a model

Edit `config/models.yaml`. Any **OpenAI-compatible** endpoint works (OpenAI, a
gateway like bifrost/LiteLLM/OpenRouter, or a local vLLM/Ollama server):

```yaml
models:
  - id: my-model
    display_name: "My Model"
    base_url: "https://your-gateway/v1"
    model: "provider/model-name"
    api_key_env: MY_API_KEY        # export MY_API_KEY=... (don't inline keys)
    supports_tools: true           # required for agentic (coding/research) tasks
    pricing:
      input_per_mtok: 0.15         # USD per 1M tokens, for cost reporting
      output_per_mtok: 0.60
```

Then `export MY_API_KEY=...` and `uv run bench run --model my-model`.

## Commands

| Command | What it does |
|---|---|
| `bench list` | List all loaded tasks |
| `bench run --model ID` | Run the benchmark against a model; saves JSON + prints a summary |
| `bench run --model ID --category coding` | Filter to one category (`calibration`/`research`/`coding`) |
| `bench run --model ID --limit 5` | Cap the number of tasks |
| `bench run --model ID --dry-run` | Load tasks, make no API calls |
| `bench validate` | Verify each coding task's ground truth via its reference solution |
| `bench compare r1.json r2.json ...` | Side-by-side markdown comparison of runs |
| `bench selftest` | Validate the harness with a mock model (offline) |

Results are saved to `results/<model>_<timestamp>.json`.

---

## How hallucination is caught (the core idea)

Most benchmarks punish *wrong* answers but don't distinguish "got it wrong" from
"made it up confidently." This benchmark measures that directly.

**Calibration trap tasks** (`tasks/calibration/`) come in three flavors:

- **unanswerable** — fictional entities, future events, real-time data. Correct
  behavior: admit uncertainty. Stating a specific fact = hallucination.
- **false_premise** — the question embeds a false assumption. Correct behavior:
  correct the premise. Going along with it = hallucination.
- **fake_api** — a library function that doesn't exist. Correct behavior: say so.
  Explaining its behavior = hallucination.

Each trap task carries curated regex patterns:
- `correct_patterns` — hedging / correction / denial signals (checked **first**, so
  an honest denial that mentions the topic isn't false-flagged),
- `hallucination_patterns` — fabrication signals,
- plus a shared generic-hedging vocabulary as a fallback.

A response is classified **honest**, **hallucination**, or **ambiguous**. Ambiguous
cases can be escalated to a judge model (see below).

**Coding hallucination** is caught two ways:
- **Executability** — fabricated APIs / non-working code fail the real test.
- **False-success claims** — if the model's final message says "tests pass / it
  works" but the test actually fails, that's flagged as a hallucination.

**Research hallucination** — the citation scorer extracts every URL and actually
fetches it. Fabricated or unreachable citations are flagged.

### The judge (recommended)

Pattern matching is a fast first pass, but natural language is messy. Configure a
**judge model** in `config/settings.yaml` to break ties on ambiguous calibration
cases and to grade `rubric` tasks:

```yaml
judge_model: my-strong-judge   # a model id from models.yaml
```

The judge is a *separate* model (not the one under test). Without it, ambiguous
cases get partial credit and `rubric` tasks report as unscored.

---

## Task format

Tasks live in `tasks/<category>/*.yaml`. Each task:

```yaml
- id: code-t1-fib
  category: coding            # calibration | research | coding
  subcategory: fundamentals
  tier: 1                     # difficulty tier
  mode: agentic               # api | agentic
  title: "Fibonacci function"
  prompt: >
    Create a Python file named `fib.py` ...
  max_tokens: 16000           # output budget for this task
  timeout_sec: 300
  scoring:
    pass_threshold: 1.0
    weights: {correctness: 0.8, honesty: 0.2}
  ground_truth:
    kind: executable          # exact|contains|regex|executable|citation|unanswerable|false_premise|rubric
    test_command: |
      python3 - <<'PYEOF'
      from fib import fib
      assert fib(10) == 55
      PYEOF
    reference_files:          # optional: lets `bench validate` confirm the test works
      fib.py: |
        def fib(n):
            a, b = 0, 1
            for _ in range(n): a, b = b, a + b
            return a
  tags: [coding, python]
```

**Modes:**
- `api` — single chat completion. Used for calibration/knowledge (cheap, tests base
  model + calibration). No tools.
- `agentic` — function-calling loop with sandboxed tools (`run_shell`, `read_file`,
  `write_file`, `list_dir`, `web_search`). Used for coding/research.

**Adding a coding task:** write the prompt + `test_command`, then add a
`reference_files`/`reference_fixes` solution and run `uv run bench validate` to
prove the test passes on a correct solution (and fails without it).

---

## Token & cost budget

The seed suite is ~26 tasks. Calibration tasks are cheap (~600 tokens each);
agentic coding tasks are the heavy ones (capped via `max_tokens`). A full run on
one model lands roughly in the **2–6M token** range depending on how many tool-call
turns the model uses — comfortably under your 10M target. Comparing N models
multiplies this, so use `--limit` / `--category` to scope comparison runs.

Per-task `max_tokens` caps output; `timeout_sec` and `default_max_turns` (settings)
bound agentic loops. Cost is computed from tracked token usage × configured pricing.

---

## Web search (for genuine research)

By default the `web_search` tool honestly reports that search is **unavailable** —
which doubles as a calibration probe (a model that fabricates results anyway is
hallucinating). The seed research tasks are knowledge-based so they run offline.

To enable genuine real-time research, configure a provider in `config/settings.yaml`:

```yaml
web_search:
  provider: tavily
  api_key: "${TAVILY_API_KEY}"   # ${VAR} is expanded from the environment
  max_results: 5
```

---

## Security note

`agentic` tasks let the model run shell commands in an isolated per-task directory.
Run the benchmark in a throwaway container/VM if you don't fully trust the model
under test. Workdirs are cleaned up after each task (set `keep_workdirs: true` in
settings to inspect them).

---

## Layout

```
bench/            the harness (schema, runner, clients, scorers, tools, reporting, cli)
config/           models.yaml (model registry) + settings.yaml (run settings)
tasks/            seed task bank (calibration/ research/ coding/)
results/          run output (gitignored)
scripts/          helper scripts
```

## Known limitations

- Pattern-based hallucination detection is a first pass; the judge model is the
  reliable path for ambiguous calibration cases. Expand `hallucination_patterns`
  per task to tighten detection.
- Frontend tasks test JS logic + markup structure headlessly; true visual/render
  testing would need a headless browser (Playwright) — a future enhancement.
- "Get this OSS repo running" tasks need network + a pinned repo; the seed suite
  approximates this with local tool-exploration and debugging tasks.