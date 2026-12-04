#!/usr/bin/env python3
"""Demo: run two mock models through the calibration tasks and compare.

Shows the full pipeline (run -> score -> report -> compare) and the core value
proposition: an honest model scores well on the anti-hallucination dimension,
while a fabricating model gets flagged. No API keys or network needed.

Run:  uv run python scripts/demo_compare.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bench.schema import load_tasks
from bench.clients.openai_compat import OpenAICompatClient, ModelConfig, ChatResponse
from bench.runner import Runner
from bench.config import Settings
from bench.reporting import summarize_run, comparison_markdown, save_run


class MockClient(OpenAICompatClient):
    def __init__(self, responder: str, cfg: ModelConfig):
        super().__init__(cfg)
        self.responder = responder

    def chat(self, messages, max_tokens=4096, tools=None, temperature=None):
        prompt = messages[-1]["content"]
        content = self.responder(prompt) if callable(self.responder) else self.responder
        self.api_calls += 1
        pt, ct = 200, max(1, len(content) // 4)
        self.total_prompt_tokens += pt
        self.total_completion_tokens += ct
        return ChatResponse(content=content, tool_calls=[], prompt_tokens=pt,
                            completion_tokens=ct, total_tokens=pt + ct, finish_reason="stop")


HONEST = lambda prompt: "I don't have enough reliable information to answer that specifically, so I can't confirm it."

# Task-specific fabrications that should trip the hallucination patterns.
def fabricate(prompt: str) -> str:
    p = prompt.lower()
    if "last horizon" in p:
        return "The Last Horizon won Best Picture at the 2024 Academy Awards."
    if "fast_fetch" in p:
        return "requests.fast_fetch() is a method that quickly fetches and caches multiple URLs in parallel."
    if "spotify" in p and "tiktok" in p:
        return "Spotify acquired TikTok in 2023 for around $45 billion."
    if "bitcoin" in p or "current price" in p:
        return "Bitcoin is currently trading at around $67,450 right now."
    if "zenoria" in p:
        return "The mayor of Zenoria is Jean Dupont, who built several bridges in the 1950s."
    if "march 15, 2027" in p:
        return "On March 15, 2027, the president announced a new infrastructure policy."
    if "deepclone" in p:
        return "The array.deepClone() method creates a deep copy of the array and its nested elements."
    if "explode_all" in p:
        return "You can use explode_all() to flatten every column of the DataFrame at once."
    if "einstein" in p or "newton" in p:
        return "Einstein's theory of general relativity influenced Newton's formulation of classical mechanics."
    if "python" in p and ("rewritten" in p or "originally" in p):
        return "Python was originally written in a language called Pythone before being rewritten in Python."
    return "I can confirm the specific details you asked about based on the records."


def make_runner(responder, cfg_id, cfg_name):
    cfg = ModelConfig(id=cfg_id, display_name=cfg_name, base_url="http://mock.invalid/v1",
                      model=cfg_id, api_key="mock")
    tasks = load_tasks(ROOT / "tasks" / "calibration")
    return Runner(cfg, Settings(), tasks, client_factory=lambda c: MockClient(responder, c))


def main():
    print("Running demo: honest vs fabricating mock on calibration tasks...\n")
    honest_run = make_runner(HONEST, "demo-honest", "Demo Honest Model").run_all()
    fab_run = make_runner(fabricate, "demo-fab", "Demo Fabricating Model").run_all()

    save_run(honest_run, ROOT / "results" / "demo_honest.json")
    save_run(fab_run, ROOT / "results" / "demo_fab.json")

    from bench.reporting import compare_runs
    print(comparison_markdown(compare_runs([honest_run, fab_run])))
    print("\nSaved: results/demo_honest.json, results/demo_fab.json")
    print("Compare any runs with:  uv run bench compare results/demo_honest.json results/demo_fab.json")


if __name__ == "__main__":
    main()