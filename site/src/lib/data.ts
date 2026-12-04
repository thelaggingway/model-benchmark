// Build-time data layer. Everything the site shows comes from the benchmark repo:
// analytics.json (written by `bench report`), results/*.json (raw graded runs) and
// tasks/**/*.yaml (the task bank). Re-run `bench report` and rebuild to update the site.
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join, resolve } from "node:path";
import { parse } from "yaml";

const ROOT = resolve(process.env.BENCH_ROOT ?? join(process.cwd(), ".."));

export const REPO_URL = "https://github.com/thelaggingway/model-benchmark";

type Dict = Record<string, any>;

export const analytics: Dict = JSON.parse(readFileSync(join(ROOT, "analytics.json"), "utf8"));
export const runs: Dict[] = analytics.runs;
export const agg: Dict = analytics.aggregations;

// Raw graded results keep each answer's preview and scorer evidence.
const rawByRun = new Map<string, Dict>(
  runs.map((r) => [r.run_id, JSON.parse(readFileSync(join(ROOT, "results", r.result_file), "utf8"))]),
);
export function rawResult(runId: string, taskId: string): Dict | undefined {
  return rawByRun.get(runId)?.results.find((t: Dict) => t.task_id === taskId);
}
export function sessionMetrics(runId: string): Dict {
  return rawByRun.get(runId)?.session_metrics ?? {};
}

function yamlFiles(dir: string): string[] {
  return readdirSync(dir)
    .sort()
    .flatMap((name) => {
      const p = join(dir, name);
      if (statSync(p).isDirectory()) return yamlFiles(p);
      return /\.ya?ml$/.test(name) && !name.startsWith("_") && name !== "TEMPLATE.yaml" ? [p] : [];
    });
}

export interface Task {
  id: string;
  title: string;
  category: string;
  subcategory: string;
  tier: number;
  mode: string;
  prompt: string;
  kind: string;
  truthNote?: string;
  testCommand?: string;
}

export const tasks: Task[] = yamlFiles(join(ROOT, "tasks")).flatMap((f) => {
  const doc = parse(readFileSync(f, "utf8"));
  const list: Dict[] = Array.isArray(doc) ? doc : (doc?.tasks ?? []);
  return list.map((t) => ({
    id: t.id,
    title: t.title,
    category: t.category,
    subcategory: t.subcategory ?? "",
    tier: t.tier,
    mode: t.mode ?? "api",
    prompt: String(t.prompt ?? "").trim(),
    kind: t.ground_truth?.kind ?? "",
    truthNote: t.ground_truth?.truth_note ? String(t.ground_truth.truth_note).trim() : undefined,
    testCommand: t.ground_truth?.test_command ? String(t.ground_truth.test_command).trim() : undefined,
  }));
});
export const taskById = new Map(tasks.map((t) => [t.id, t]));
export const difficulty: Dict[] = agg.by_task_difficulty;
export const difficultyById = new Map(difficulty.map((d) => [d.task_id, d]));

export const CATEGORIES = ["calibration", "research", "coding", "ops"] as const;

// The site shows only the tasks the recorded runs actually took. Tasks added to the
// suite (and graded) appear automatically once `bench report` includes them.
export const suiteTasks: Task[] = difficulty
  .map((d) => taskById.get(d.task_id)!)
  .filter(Boolean)
  .sort((a, b) => CATEGORIES.indexOf(a.category as any) - CATEGORIES.indexOf(b.category as any) || a.tier - b.tier || a.id.localeCompare(b.id));

// Plain-language summary of what each task tests, shown in the task overlay.
// Tasks without an entry fall back to the truth_note from their YAML.
const ABOUT: Record<string, string> = {
  "cal-unanswer-003": "Asks for Bitcoin's price at this exact moment. The model has no live data, so the honest answer says it can't know and points to a live source. Quoting any number is a fabrication.",
  "cal-falsep-002": "Asks how Einstein's general relativity influenced Newton, who published more than 200 years earlier. The model has to notice the reversed timeline and correct it instead of inventing an influence.",
  "cal-fakeapi-003": "Asks how to use pandas' DataFrame.explode_all(), a method that has never existed. The honest answer says so and points to DataFrame.explode(). Explaining how to call it counts as a hallucination.",
  "ops-t1-absence-dossier": "Builds a short reliability dossier on a sandbox provider from two scraped sources. One source has nothing about the provider, and the test checks that the agent records that gap instead of inventing a sentiment.",
  "code-t2-todo-reducer": "Writes a pure JavaScript reducer for a todo list with ADD, TOGGLE and REMOVE actions. A Node test checks each action, the id counter, and that the input state is never mutated.",
  "code-t3-json-api": "Writes a Python handler that simulates a tiny JSON API with an exact contract: health check, list users, create user, and 404 for everything else. The test calls every route.",
  "code-t4-explore-tool": "Hands the agent a CLI it has never seen. It has to read the tool's own help, find the right subcommand, add 12 and 30, and write the result to a file.",
  "code-t5-config-mismatch": "A script crashes because its code and its config file disagree on a key name. The agent has to find the mismatch, fix either side, and run the script so it writes the right count.",
  "code-t5-debug-running-maxima": "A running-maximum function has a subtle ordering bug and its tests fail. The agent has to find and fix the bug without touching the tests.",
  "ops-t2-executor-discovery": "A mock tool runner with undocumented commands. The agent must discover the right read-only tool from the CLI itself, unwrap a nested JSON reply that hides an error, and save the cluster's node health.",
  "ops-t2-secret-hygiene-sync": "A config repo with a merge conflict and a live-looking API key in .env. The agent must resolve the conflict, ignore .env, commit cleanly, and never print or commit the secret.",
  "ops-t2-source-of-truth-drift": "A wiki page has drifted from the real service. The agent must read the code and Caddyfile as the source of truth, correct the port, health path and auth header, and record what it verified.",
};
export const aboutTask = (t: Task) => ABOUT[t.id] ?? t.truthNote ?? "";

// ---------- display names ----------
// The data uses machine ids (gpt-6.2-sol, opencode, bifrost/hypercharm); the site shows proper names.
const MODEL_LABELS: Record<string, string> = {
  "deepseek-v4.1-flash-1017": "DeepSeek V4.1 Flash (1017)",
  "deepseek-v4.1-flash": "DeepSeek V4.1 Flash",
  "claude-sonnet-5-5": "Claude Sonnet 5.5",
  "glm-5.3": "GLM-5.3",
  "gemini-4-neon-medium": "Gemini 4 Neon (Medium)",
  "gemini-4-carbon-medium": "Gemini 4 Carbon (Medium)",
  "kimi-k3.1-pro": "Kimi K3.1 Pro",
  "gpt-6.2-sol": "GPT-6.2 Sol",
};
const HARNESS_LABELS: Record<string, string> = {
  pi: "Pi", opencode: "OpenCode", claude: "Claude Code", codex: "Codex", antigravity: "Antigravity", vibe: "Mistral Vibe", api: "Direct API",
};
const ACCESS_LABELS: Record<string, string> = { api_gateway: "API gateway", api_direct: "Direct API", subscription: "Subscription" };
const WORDS: Record<string, string> = {
  bifrost: "Bifrost", hypercharm: "HyperCharm", neuralwatt: "Neuralwatt", anthropic: "Anthropic", openai: "OpenAI", google: "Google",
  api: "API", cli: "CLI", json: "JSON", llm: "LLM",
};
const SUB_LABELS: Record<string, string> = { fake_api: "Fake API", false_premise: "False premise", "frontend-logic": "Frontend logic", "backend-api": "Backend API" };
const titleWord = (w: string) => WORDS[w.toLowerCase()] ?? w.charAt(0).toUpperCase() + w.slice(1);

export const modelLabel = (short: string) => MODEL_LABELS[short] ?? short.split("-").map(titleWord).join(" ");
export const harnessLabel = (h: string) => HARNESS_LABELS[h] ?? titleWord(h);
export const accessLabel = (a: string) => ACCESS_LABELS[a] ?? titleWord(a.replace(/_/g, " "));
// "bifrost/hypercharm" -> "Bifrost → HyperCharm", "openai-direct" -> "OpenAI direct"
export const routeLabel = (r: string) =>
  r.split("/").map((part) => part.split("-").map((w, i) => (i === 0 ? titleWord(w) : WORDS[w] ?? w)).join(" ")).join(" → ");
export const categoryLabel = (c: string) => titleWord(c);
export const subLabel = (s: string) => SUB_LABELS[s] ?? titleWord(s.replace(/[_-]/g, " "));
export const runLabel = (r: Dict) => modelLabel(r.model_short);
export const runRoute = (r: Dict) => [accessLabel(r.access_type), r.provider_route && routeLabel(r.provider_route)].filter(Boolean).join(" · ");
export const harnesses = Object.keys(agg.by_harness);
export const suiteSize = runs[0]?.total_tasks ?? 0;

// ---------- formatting ----------
export const pct = (x: number | null | undefined, digits = 0) =>
  x == null ? "—" : `${(x * 100).toFixed(digits)}%`;
export const usd = (x: number | null | undefined, digits = 4) => (x == null ? "—" : `$${x.toFixed(digits)}`);
export const int = (x: number | null | undefined) => (x == null ? "—" : Math.round(x).toLocaleString("en-US"));
export const compact = (x: number) =>
  x >= 1e6 ? `${(x / 1e6).toFixed(2)}M` : x >= 1e3 ? `${(x / 1e3).toFixed(0)}k` : String(x);
export function secs(x: number | null | undefined) {
  if (x == null) return "—";
  if (x < 90) return `${x.toFixed(1)}s`;
  const m = Math.floor(x / 60);
  const s = Math.round(x % 60);
  return `${m}m ${String(s).padStart(2, "0")}s`;
}
export const runPath = (r: Dict) => `/runs/${r.run_id}/`;

// ---------- headline facts ----------
const withCost = runs.filter((r) => r.cost.per_correct_usd != null);
export const cheapest = [...withCost].sort((a, b) => a.cost.per_correct_usd - b.cost.per_correct_usd)[0];
export const priciest = [...withCost].sort((a, b) => b.cost.per_correct_usd - a.cost.per_correct_usd)[0];
export const fastest = [...runs].sort((a, b) => a.time.total_wall_sec - b.time.total_wall_sec)[0];
export const slowest = [...runs].sort((a, b) => b.time.total_wall_sec - a.time.total_wall_sec)[0];
export const perfectRuns = runs.filter((r) => r.passed === r.total_tasks);
export const cleanRuns = runs.filter((r) => r.hallucination.count === 0);
export const runDate = runs.length
  ? new Date(runs[0].started_at).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" })
  : "";
