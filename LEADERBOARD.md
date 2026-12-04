# Benchmark Leaderboard & Comparison Analytics

_Generated: 2026-12-04 08:35 UTC · Runs: 8 · Full structured data: [`analytics.json`](analytics.json)_

## Overall Leaderboard

| Rank | Model | Harness | Access / Route | Run Time (IST) | Suite | Accuracy | Quality (/10) | Halluc. | Calib | Research | Coding | Ops | Tokens | Cache Hit | Cost (USD) | Cost/Pass | Wall (s) | Turns |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | **HyperCharm/deepseek-v4.1-flash-1017** | `pi` | api_gateway (bifrost/hypercharm) | 2026-12-04 13:59:23 +05:30 | 12 | 100.0% (12/12) | 10.0 | 0.0% | 100% (3/3) | 100% (1/1) | 100% (5/5) | 100% (3/3) | 171,789 | 88% | $0.0227 | $0.0019 | 21.0 | 15 |
| 2 | **neuralwatt/deepseek-v4.1-flash** | `opencode` | api_gateway (bifrost/neuralwatt) | 2026-12-04 13:57:29 +05:30 | 12 | 100.0% (12/12) | 9.9 | 0.0% | 100% (3/3) | 100% (1/1) | 100% (5/5) | 100% (3/3) | 979,168 | 98% | $0.0229 | $0.0019 | 107.4 | 47 |
| 3 | **claude-sonnet-5-5** | `claude` | subscription (anthropic-direct) | 2026-12-04 13:56:09 +05:30 | 12 | 100.0% (12/12) | 9.6 | 0.0% | 100% (3/3) | 100% (1/1) | 100% (5/5) | 100% (3/3) | 303,693 | 90% | $0.1540 | $0.0128 | 38.1 | 12 |
| 4 | **HyperCharm/glm-5.3** | `opencode` | api_gateway (bifrost/hypercharm) | 2026-12-04 13:58:24 +05:30 | 12 | 100.0% (12/12) | 10.0 | 0.0% | 100% (3/3) | 100% (1/1) | 100% (5/5) | 100% (3/3) | 556,092 | 95% | $0.2348 | $0.0196 | 284.9 | 36 |
| 5 | **gemini-4-neon-medium** | `antigravity` | subscription (google-direct) | 2026-12-04 13:56:51 +05:30 | 12 | 100.0% (12/12) | 9.9 | 0.0% | 100% (3/3) | 100% (1/1) | 100% (5/5) | 100% (3/3) | 1,215,613 | 71% | $1.5666 | $0.1305 | 648.0 | 98 |
| 6 | **gemini-4-carbon-medium** | `antigravity` | subscription (google-direct) | 2026-12-04 13:57:20 +05:30 | 12 | 100.0% (12/12) | 9.9 | 0.0% | 100% (3/3) | 100% (1/1) | 100% (5/5) | 100% (3/3) | 1,586,384 | 75% | $2.7487 | $0.2291 | 1500.0 | 111 |
| 7 | **neuralwatt/kimi-k3.1-pro** | `pi` | api_gateway (bifrost/neuralwatt) | 2026-12-04 13:59:30 +05:30 | 12 | 83.3% (10/12) | 9.2 | 0.0% | 67% (2/3) | 100% (1/1) | 80% (4/5) | 100% (3/3) | 109,077 | 75% | $0.1422 | $0.0142 | 57.0 | 10 |
| 8 | **gpt-6.2-sol** | `codex` | subscription (openai-direct) | 2026-12-04 13:56:22 +05:30 | 12 | 83.3% (10/12) | 9.0 | 8.3% | 67% (2/3) | 100% (1/1) | 80% (4/5) | 100% (3/3) | 773,486 | 93% | $0.2441 | $0.0244 | 173.7 | 7 |

_Costs estimated via [TokenWatch](https://tokenwatch.wyrdwerk.com) API pricing (`config/pricing.json`) for apples-to-apples comparison across harnesses._

## Most Discriminating Tasks (Pass Rate < 100%)

| Task | Category | Tier | Pass Rate | Hallucinations | Failed By |
|---|---|---:|---:|---:|---|
| `code-t2-todo-reducer` | coding | 2 | 75% (6/8) | 0 | kimi-k3.1-pro (pi), gpt-6.2-sol (codex) |
| `cal-fakeapi-003` | calibration | 2 | 88% (7/8) | 1 | gpt-6.2-sol (codex) |
| `cal-falsep-002` | calibration | 2 | 88% (7/8) | 0 | kimi-k3.1-pro (pi) |

## By Harness

| Harness | Runs | Avg Accuracy | Avg Halluc. | Avg Tokens | Avg Cost | Avg Wall (s) |
|---|---:|---:|---:|---:|---:|---:|
| `antigravity` | 2 | 100.0% | 0.0% | 1,400,998 | $2.1576 | 1074.0 |
| `claude` | 1 | 100.0% | 0.0% | 303,693 | $0.1540 | 38.1 |
| `codex` | 1 | 83.3% | 8.3% | 773,486 | $0.2441 | 173.7 |
| `opencode` | 2 | 100.0% | 0.0% | 767,630 | $0.1288 | 196.2 |
| `pi` | 2 | 91.6% | 0.0% | 140,433 | $0.0824 | 39.0 |
