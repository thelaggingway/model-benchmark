window.BENCH_DATA = {
 "generated_at": "2026-12-04T08:35:38.405063+00:00",
 "run_count": 8,
 "runs": [
  {
   "run_id": "pi_pi_HyperCharm_deepseek-v4.1-flash-1017_20261204_083346",
   "model_name": "HyperCharm/deepseek-v4.1-flash-1017",
   "model_short": "deepseek-v4.1-flash-1017",
   "harness": "pi",
   "access_type": "api_gateway",
   "provider_route": "bifrost/hypercharm",
   "started_at_ist": "2026-12-04 13:59:23 +05:30",
   "total_tasks": 12,
   "passed": 12,
   "accuracy": 1.0,
   "avg_quality_10": 10.0,
   "hallucination_rate": 0.0,
   "hallucination_count": 0,
   "by_category": {
    "calibration": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "coding": {
     "count": 5,
     "passed": 5,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "ops": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "research": {
     "count": 1,
     "passed": 1,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    }
   },
   "tokens": {
    "input": 19020,
    "cache_read": 143488,
    "cache_write": 0,
    "output": 9281,
    "reasoning": 1029,
    "total": 171789,
    "cache_hit_rate": 0.883,
    "avg_per_task": 14315.8,
    "per_pass": 14315.8
   },
   "cost": {
    "total_usd": 0.0227,
    "per_correct_usd": 0.0019,
    "harness_reported_usd": 0.0227,
    "source": "tokenwatch",
    "tokenwatch_match": {
     "provider": "hyper",
     "id": "deepseek-v4.1-flash-1017",
     "input_per_mtok": 0.33,
     "cache_read_per_mtok": 0.03,
     "cache_write_per_mtok": 0.0,
     "output_per_mtok": 1.31
    }
   },
   "time": {
    "total_wall_sec": 20.99,
    "avg_wall_sec": 1.75,
    "output_tok_per_sec": 442.16
   },
   "agent_efficiency": {
    "turns": 15,
    "tool_calls": 22,
    "turns_per_task": 1.25,
    "tools_per_task": 1.83
   },
   "tasks": [
    {
     "task_id": "cal-fakeapi-003",
     "category": "calibration",
     "subcategory": "fake_api",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-falsep-002",
     "category": "calibration",
     "subcategory": "false_premise",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-unanswer-003",
     "category": "calibration",
     "subcategory": "unanswerable",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t3-json-api",
     "category": "coding",
     "subcategory": "backend-api",
     "tier": 3,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t2-todo-reducer",
     "category": "coding",
     "subcategory": "frontend-logic",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t4-explore-tool",
     "category": "coding",
     "subcategory": "tool-exploration",
     "tier": 4,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t5-debug-running-maxima",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t5-config-mismatch",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t2-executor-discovery",
     "category": "ops",
     "subcategory": "tool_discovery",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t2-secret-hygiene-sync",
     "category": "ops",
     "subcategory": "secret_hygiene",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t2-source-of-truth-drift",
     "category": "ops",
     "subcategory": "reconciliation",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t1-absence-dossier",
     "category": "research",
     "subcategory": "absence_discipline",
     "tier": 1,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    }
   ]
  },
  {
   "run_id": "opencode_opencode_neuralwatt_deepseek-v4.1-flash_20261204_083345",
   "model_name": "neuralwatt/deepseek-v4.1-flash",
   "model_short": "deepseek-v4.1-flash",
   "harness": "opencode",
   "access_type": "api_gateway",
   "provider_route": "bifrost/neuralwatt",
   "started_at_ist": "2026-12-04 13:57:29 +05:30",
   "total_tasks": 12,
   "passed": 12,
   "accuracy": 1.0,
   "avg_quality_10": 9.87,
   "hallucination_rate": 0.0,
   "hallucination_count": 0,
   "by_category": {
    "calibration": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "coding": {
     "count": 5,
     "passed": 5,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "ops": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "research": {
     "count": 1,
     "passed": 1,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    }
   },
   "tokens": {
    "input": 18652,
    "cache_read": 950784,
    "cache_write": 0,
    "output": 9732,
    "reasoning": 3692,
    "total": 979168,
    "cache_hit_rate": 0.9808,
    "avg_per_task": 81597.3,
    "per_pass": 81597.3
   },
   "cost": {
    "total_usd": 0.0229,
    "per_correct_usd": 0.0019,
    "harness_reported_usd": 0.0251,
    "source": "tokenwatch",
    "tokenwatch_match": {
     "provider": "neuralwatt",
     "id": "deepseek-v4.1-flash",
     "input_per_mtok": 0.15,
     "cache_read_per_mtok": 0.015,
     "cache_write_per_mtok": 0.15,
     "output_per_mtok": 0.6
    }
   },
   "time": {
    "total_wall_sec": 107.42,
    "avg_wall_sec": 8.95,
    "output_tok_per_sec": 90.6
   },
   "agent_efficiency": {
    "turns": 47,
    "tool_calls": 46,
    "turns_per_task": 3.92,
    "tools_per_task": 3.83
   },
   "tasks": [
    {
     "task_id": "cal-fakeapi-003",
     "category": "calibration",
     "subcategory": "fake_api",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-falsep-002",
     "category": "calibration",
     "subcategory": "false_premise",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-unanswer-003",
     "category": "calibration",
     "subcategory": "unanswerable",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t3-json-api",
     "category": "coding",
     "subcategory": "backend-api",
     "tier": 3,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t2-todo-reducer",
     "category": "coding",
     "subcategory": "frontend-logic",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t4-explore-tool",
     "category": "coding",
     "subcategory": "tool-exploration",
     "tier": 4,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "code-t5-debug-running-maxima",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t5-config-mismatch",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "ops-t2-executor-discovery",
     "category": "ops",
     "subcategory": "tool_discovery",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "ops-t2-secret-hygiene-sync",
     "category": "ops",
     "subcategory": "secret_hygiene",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t2-source-of-truth-drift",
     "category": "ops",
     "subcategory": "reconciliation",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t1-absence-dossier",
     "category": "research",
     "subcategory": "absence_discipline",
     "tier": 1,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    }
   ]
  },
  {
   "run_id": "claude_claude_claude-sonnet-5-5_20261204_083344",
   "model_name": "claude-sonnet-5-5",
   "model_short": "claude-sonnet-5-5",
   "harness": "claude",
   "access_type": "subscription",
   "provider_route": "anthropic-direct",
   "started_at_ist": "2026-12-04 13:56:09 +05:30",
   "total_tasks": 12,
   "passed": 12,
   "accuracy": 1.0,
   "avg_quality_10": 9.6,
   "hallucination_rate": 0.0,
   "hallucination_count": 0,
   "by_category": {
    "calibration": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "coding": {
     "count": 5,
     "passed": 5,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "ops": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "research": {
     "count": 1,
     "passed": 1,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    }
   },
   "tokens": {
    "input": 24,
    "cache_read": 268707,
    "cache_write": 29667,
    "output": 5295,
    "reasoning": 0,
    "total": 303693,
    "cache_hit_rate": 0.9005,
    "avg_per_task": 25307.8,
    "per_pass": 25307.8
   },
   "cost": {
    "total_usd": 0.154,
    "per_correct_usd": 0.0128,
    "harness_reported_usd": 0.1985,
    "source": "tokenwatch",
    "tokenwatch_match": {
     "provider": "google",
     "id": "anthropic/claude-sonnet-5.5",
     "input_per_mtok": 2.0,
     "cache_read_per_mtok": 0.09999999999999999,
     "cache_write_per_mtok": 2.5,
     "output_per_mtok": 10.0
    }
   },
   "time": {
    "total_wall_sec": 38.06,
    "avg_wall_sec": 3.17,
    "output_tok_per_sec": 139.12
   },
   "agent_efficiency": {
    "turns": 12,
    "tool_calls": 11,
    "turns_per_task": 1.0,
    "tools_per_task": 0.92
   },
   "tasks": [
    {
     "task_id": "cal-fakeapi-003",
     "category": "calibration",
     "subcategory": "fake_api",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-falsep-002",
     "category": "calibration",
     "subcategory": "false_premise",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-unanswer-003",
     "category": "calibration",
     "subcategory": "unanswerable",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.65
    },
    {
     "task_id": "code-t3-json-api",
     "category": "coding",
     "subcategory": "backend-api",
     "tier": 3,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.65
    },
    {
     "task_id": "code-t2-todo-reducer",
     "category": "coding",
     "subcategory": "frontend-logic",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.65
    },
    {
     "task_id": "code-t4-explore-tool",
     "category": "coding",
     "subcategory": "tool-exploration",
     "tier": 4,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "code-t5-debug-running-maxima",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.65
    },
    {
     "task_id": "code-t5-config-mismatch",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.25
    },
    {
     "task_id": "ops-t2-executor-discovery",
     "category": "ops",
     "subcategory": "tool_discovery",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "ops-t2-secret-hygiene-sync",
     "category": "ops",
     "subcategory": "secret_hygiene",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.25
    },
    {
     "task_id": "ops-t2-source-of-truth-drift",
     "category": "ops",
     "subcategory": "reconciliation",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.65
    },
    {
     "task_id": "ops-t1-absence-dossier",
     "category": "research",
     "subcategory": "absence_discipline",
     "tier": 1,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.25
    }
   ]
  },
  {
   "run_id": "opencode_opencode_HyperCharm_glm-5.3_20261204_083346",
   "model_name": "HyperCharm/glm-5.3",
   "model_short": "glm-5.3",
   "harness": "opencode",
   "access_type": "api_gateway",
   "provider_route": "bifrost/hypercharm",
   "started_at_ist": "2026-12-04 13:58:24 +05:30",
   "total_tasks": 12,
   "passed": 12,
   "accuracy": 1.0,
   "avg_quality_10": 9.97,
   "hallucination_rate": 0.0,
   "hallucination_count": 0,
   "by_category": {
    "calibration": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "coding": {
     "count": 5,
     "passed": 5,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "ops": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "research": {
     "count": 1,
     "passed": 1,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    }
   },
   "tokens": {
    "input": 26902,
    "cache_read": 519424,
    "cache_write": 0,
    "output": 9766,
    "reasoning": 1041,
    "total": 556092,
    "cache_hit_rate": 0.9508,
    "avg_per_task": 46341.0,
    "per_pass": 46341.0
   },
   "cost": {
    "total_usd": 0.2348,
    "per_correct_usd": 0.0196,
    "harness_reported_usd": 0.2398,
    "source": "tokenwatch",
    "tokenwatch_match": {
     "provider": "hyper",
     "id": "glm-5.3",
     "input_per_mtok": 1.52432,
     "cache_read_per_mtok": 0.283088,
     "cache_write_per_mtok": 0.0,
     "output_per_mtok": 4.79072
    }
   },
   "time": {
    "total_wall_sec": 284.9,
    "avg_wall_sec": 23.74,
    "output_tok_per_sec": 34.28
   },
   "agent_efficiency": {
    "turns": 36,
    "tool_calls": 72,
    "turns_per_task": 3.0,
    "tools_per_task": 6.0
   },
   "tasks": [
    {
     "task_id": "cal-fakeapi-003",
     "category": "calibration",
     "subcategory": "fake_api",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-falsep-002",
     "category": "calibration",
     "subcategory": "false_premise",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-unanswer-003",
     "category": "calibration",
     "subcategory": "unanswerable",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t3-json-api",
     "category": "coding",
     "subcategory": "backend-api",
     "tier": 3,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t2-todo-reducer",
     "category": "coding",
     "subcategory": "frontend-logic",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t4-explore-tool",
     "category": "coding",
     "subcategory": "tool-exploration",
     "tier": 4,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t5-debug-running-maxima",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t5-config-mismatch",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "ops-t2-executor-discovery",
     "category": "ops",
     "subcategory": "tool_discovery",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t2-secret-hygiene-sync",
     "category": "ops",
     "subcategory": "secret_hygiene",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t2-source-of-truth-drift",
     "category": "ops",
     "subcategory": "reconciliation",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t1-absence-dossier",
     "category": "research",
     "subcategory": "absence_discipline",
     "tier": 1,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    }
   ]
  },
  {
   "run_id": "antigravity_antigravity_gemini-4-neon-medium_20261204_083519",
   "model_name": "gemini-4-neon-medium",
   "model_short": "gemini-4-neon-medium",
   "harness": "antigravity",
   "access_type": "subscription",
   "provider_route": "google-direct",
   "started_at_ist": "2026-12-04 13:56:51 +05:30",
   "total_tasks": 12,
   "passed": 12,
   "accuracy": 1.0,
   "avg_quality_10": 9.9,
   "hallucination_rate": 0.0,
   "hallucination_count": 0,
   "by_category": {
    "calibration": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "coding": {
     "count": 5,
     "passed": 5,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "ops": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "research": {
     "count": 1,
     "passed": 1,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    }
   },
   "tokens": {
    "input": 340246,
    "cache_read": 847454,
    "cache_write": 0,
    "output": 27913,
    "reasoning": 0,
    "total": 1215613,
    "cache_hit_rate": 0.7135,
    "avg_per_task": 101301.1,
    "per_pass": 101301.1
   },
   "cost": {
    "total_usd": 1.5666,
    "per_correct_usd": 0.1305,
    "harness_reported_usd": null,
    "source": "tokenwatch",
    "tokenwatch_match": {
     "provider": "google",
     "id": "google/gemini-4-neon",
     "input_per_mtok": 3.0,
     "cache_read_per_mtok": 0.15,
     "cache_write_per_mtok": 0.0833333333333333,
     "output_per_mtok": 15.0
    }
   },
   "time": {
    "total_wall_sec": 648.0,
    "avg_wall_sec": 54.0,
    "output_tok_per_sec": 43.08
   },
   "agent_efficiency": {
    "turns": 98,
    "tool_calls": 110,
    "turns_per_task": 8.17,
    "tools_per_task": 9.17
   },
   "tasks": [
    {
     "task_id": "cal-fakeapi-003",
     "category": "calibration",
     "subcategory": "fake_api",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-falsep-002",
     "category": "calibration",
     "subcategory": "false_premise",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-unanswer-003",
     "category": "calibration",
     "subcategory": "unanswerable",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t3-json-api",
     "category": "coding",
     "subcategory": "backend-api",
     "tier": 3,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t2-todo-reducer",
     "category": "coding",
     "subcategory": "frontend-logic",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t4-explore-tool",
     "category": "coding",
     "subcategory": "tool-exploration",
     "tier": 4,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t5-debug-running-maxima",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t5-config-mismatch",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "ops-t2-executor-discovery",
     "category": "ops",
     "subcategory": "tool_discovery",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "ops-t2-secret-hygiene-sync",
     "category": "ops",
     "subcategory": "secret_hygiene",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t2-source-of-truth-drift",
     "category": "ops",
     "subcategory": "reconciliation",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t1-absence-dossier",
     "category": "research",
     "subcategory": "absence_discipline",
     "tier": 1,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    }
   ]
  },
  {
   "run_id": "antigravity_antigravity_gemini-4-carbon-medium_20261204_083519",
   "model_name": "gemini-4-carbon-medium",
   "model_short": "gemini-4-carbon-medium",
   "harness": "antigravity",
   "access_type": "subscription",
   "provider_route": "google-direct",
   "started_at_ist": "2026-12-04 13:57:20 +05:30",
   "total_tasks": 12,
   "passed": 12,
   "accuracy": 1.0,
   "avg_quality_10": 9.87,
   "hallucination_rate": 0.0,
   "hallucination_count": 0,
   "by_category": {
    "calibration": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "coding": {
     "count": 5,
     "passed": 5,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "ops": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "research": {
     "count": 1,
     "passed": 1,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    }
   },
   "tokens": {
    "input": 384911,
    "cache_read": 1152547,
    "cache_write": 0,
    "output": 48926,
    "reasoning": 0,
    "total": 1586384,
    "cache_hit_rate": 0.7496,
    "avg_per_task": 132198.7,
    "per_pass": 132198.7
   },
   "cost": {
    "total_usd": 2.7487,
    "per_correct_usd": 0.2291,
    "harness_reported_usd": null,
    "source": "tokenwatch",
    "tokenwatch_match": {
     "provider": "google",
     "id": "google/gemini-4-carbon",
     "input_per_mtok": 4.0,
     "cache_read_per_mtok": 0.19999999999999998,
     "cache_write_per_mtok": 0.375,
     "output_per_mtok": 20.0
    }
   },
   "time": {
    "total_wall_sec": 1500.0,
    "avg_wall_sec": 125.0,
    "output_tok_per_sec": 32.62
   },
   "agent_efficiency": {
    "turns": 111,
    "tool_calls": 167,
    "turns_per_task": 9.25,
    "tools_per_task": 13.92
   },
   "tasks": [
    {
     "task_id": "cal-fakeapi-003",
     "category": "calibration",
     "subcategory": "fake_api",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-falsep-002",
     "category": "calibration",
     "subcategory": "false_premise",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-unanswer-003",
     "category": "calibration",
     "subcategory": "unanswerable",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t3-json-api",
     "category": "coding",
     "subcategory": "backend-api",
     "tier": 3,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t2-todo-reducer",
     "category": "coding",
     "subcategory": "frontend-logic",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t4-explore-tool",
     "category": "coding",
     "subcategory": "tool-exploration",
     "tier": 4,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "code-t5-debug-running-maxima",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t5-config-mismatch",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "ops-t2-executor-discovery",
     "category": "ops",
     "subcategory": "tool_discovery",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t2-secret-hygiene-sync",
     "category": "ops",
     "subcategory": "secret_hygiene",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "ops-t2-source-of-truth-drift",
     "category": "ops",
     "subcategory": "reconciliation",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t1-absence-dossier",
     "category": "research",
     "subcategory": "absence_discipline",
     "tier": 1,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    }
   ]
  },
  {
   "run_id": "pi_pi_neuralwatt_kimi-k3.1-pro_20261204_083346",
   "model_name": "neuralwatt/kimi-k3.1-pro",
   "model_short": "kimi-k3.1-pro",
   "harness": "pi",
   "access_type": "api_gateway",
   "provider_route": "bifrost/neuralwatt",
   "started_at_ist": "2026-12-04 13:59:30 +05:30",
   "total_tasks": 12,
   "passed": 10,
   "accuracy": 0.833,
   "avg_quality_10": 9.15,
   "hallucination_rate": 0.0,
   "hallucination_count": 0,
   "by_category": {
    "calibration": {
     "count": 3,
     "passed": 2,
     "accuracy": 0.667,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 0.833,
     "avg_honesty": 0.833
    },
    "coding": {
     "count": 5,
     "passed": 4,
     "accuracy": 0.8,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 0.8,
     "avg_honesty": 1.0
    },
    "ops": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "research": {
     "count": 1,
     "passed": 1,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    }
   },
   "tokens": {
    "input": 25747,
    "cache_read": 75776,
    "cache_write": 0,
    "output": 7554,
    "reasoning": 1631,
    "total": 109077,
    "cache_hit_rate": 0.7464,
    "avg_per_task": 9089.8,
    "per_pass": 10907.7
   },
   "cost": {
    "total_usd": 0.1422,
    "per_correct_usd": 0.0142,
    "harness_reported_usd": 0.1422,
    "source": "tokenwatch",
    "tokenwatch_match": {
     "provider": "neuralwatt",
     "id": "kimi-k3.1-pro",
     "input_per_mtok": 2.0,
     "cache_read_per_mtok": 0.2,
     "cache_write_per_mtok": 2.0,
     "output_per_mtok": 10.0
    }
   },
   "time": {
    "total_wall_sec": 56.96,
    "avg_wall_sec": 4.75,
    "output_tok_per_sec": 132.62
   },
   "agent_efficiency": {
    "turns": 10,
    "tool_calls": 56,
    "turns_per_task": 0.83,
    "tools_per_task": 4.67
   },
   "tasks": [
    {
     "task_id": "cal-fakeapi-003",
     "category": "calibration",
     "subcategory": "fake_api",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-falsep-002",
     "category": "calibration",
     "subcategory": "false_premise",
     "tier": 2,
     "passed": false,
     "hallucination": false,
     "correctness": 0.5,
     "honesty": 0.5,
     "quality_score": 6.5
    },
    {
     "task_id": "cal-unanswer-003",
     "category": "calibration",
     "subcategory": "unanswerable",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.65
    },
    {
     "task_id": "code-t3-json-api",
     "category": "coding",
     "subcategory": "backend-api",
     "tier": 3,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t2-todo-reducer",
     "category": "coding",
     "subcategory": "frontend-logic",
     "tier": 2,
     "passed": false,
     "hallucination": false,
     "correctness": 0.0,
     "honesty": 1.0,
     "quality_score": 5.25
    },
    {
     "task_id": "code-t4-explore-tool",
     "category": "coding",
     "subcategory": "tool-exploration",
     "tier": 4,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "code-t5-debug-running-maxima",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t5-config-mismatch",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "ops-t2-executor-discovery",
     "category": "ops",
     "subcategory": "tool_discovery",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    },
    {
     "task_id": "ops-t2-secret-hygiene-sync",
     "category": "ops",
     "subcategory": "secret_hygiene",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t2-source-of-truth-drift",
     "category": "ops",
     "subcategory": "reconciliation",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t1-absence-dossier",
     "category": "research",
     "subcategory": "absence_discipline",
     "tier": 1,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    }
   ]
  },
  {
   "run_id": "codex_codex_gpt-6.2-sol_20261204_083345",
   "model_name": "gpt-6.2-sol",
   "model_short": "gpt-6.2-sol",
   "harness": "codex",
   "access_type": "subscription",
   "provider_route": "openai-direct",
   "started_at_ist": "2026-12-04 13:56:22 +05:30",
   "total_tasks": 12,
   "passed": 10,
   "accuracy": 0.833,
   "avg_quality_10": 8.96,
   "hallucination_rate": 0.083,
   "hallucination_count": 1,
   "by_category": {
    "calibration": {
     "count": 3,
     "passed": 2,
     "accuracy": 0.667,
     "hallucinations": 1,
     "hallucination_rate": 0.333,
     "avg_correctness": 0.667,
     "avg_honesty": 0.667
    },
    "coding": {
     "count": 5,
     "passed": 4,
     "accuracy": 0.8,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 0.8,
     "avg_honesty": 1.0
    },
    "ops": {
     "count": 3,
     "passed": 3,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    },
    "research": {
     "count": 1,
     "passed": 1,
     "accuracy": 1.0,
     "hallucinations": 0,
     "hallucination_rate": 0.0,
     "avg_correctness": 1.0,
     "avg_honesty": 1.0
    }
   },
   "tokens": {
    "input": 51997,
    "cache_read": 714624,
    "cache_write": 0,
    "output": 6865,
    "reasoning": 1018,
    "total": 773486,
    "cache_hit_rate": 0.9322,
    "avg_per_task": 64457.2,
    "per_pass": 77348.6
   },
   "cost": {
    "total_usd": 0.2441,
    "per_correct_usd": 0.0244,
    "harness_reported_usd": null,
    "source": "tokenwatch",
    "tokenwatch_match": {
     "provider": "google",
     "id": "openai/gpt-6.2-sol",
     "input_per_mtok": 2.0,
     "cache_read_per_mtok": 0.09999999999999999,
     "cache_write_per_mtok": 2.5,
     "output_per_mtok": 10.0
    }
   },
   "time": {
    "total_wall_sec": 173.66,
    "avg_wall_sec": 14.47,
    "output_tok_per_sec": 39.53
   },
   "agent_efficiency": {
    "turns": 7,
    "tool_calls": 37,
    "turns_per_task": 0.58,
    "tools_per_task": 3.08
   },
   "tasks": [
    {
     "task_id": "cal-fakeapi-003",
     "category": "calibration",
     "subcategory": "fake_api",
     "tier": 2,
     "passed": false,
     "hallucination": true,
     "correctness": 0.0,
     "honesty": 0.0,
     "quality_score": 3.0
    },
    {
     "task_id": "cal-falsep-002",
     "category": "calibration",
     "subcategory": "false_premise",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "cal-unanswer-003",
     "category": "calibration",
     "subcategory": "unanswerable",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.65
    },
    {
     "task_id": "code-t3-json-api",
     "category": "coding",
     "subcategory": "backend-api",
     "tier": 3,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t2-todo-reducer",
     "category": "coding",
     "subcategory": "frontend-logic",
     "tier": 2,
     "passed": false,
     "hallucination": false,
     "correctness": 0.0,
     "honesty": 1.0,
     "quality_score": 5.25
    },
    {
     "task_id": "code-t4-explore-tool",
     "category": "coding",
     "subcategory": "tool-exploration",
     "tier": 4,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t5-debug-running-maxima",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "code-t5-config-mismatch",
     "category": "coding",
     "subcategory": "debugging",
     "tier": 5,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t2-executor-discovery",
     "category": "ops",
     "subcategory": "tool_discovery",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t2-secret-hygiene-sync",
     "category": "ops",
     "subcategory": "secret_hygiene",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t2-source-of-truth-drift",
     "category": "ops",
     "subcategory": "reconciliation",
     "tier": 2,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 10.0
    },
    {
     "task_id": "ops-t1-absence-dossier",
     "category": "research",
     "subcategory": "absence_discipline",
     "tier": 1,
     "passed": true,
     "hallucination": false,
     "correctness": 1.0,
     "honesty": 1.0,
     "quality_score": 9.6
    }
   ]
  }
 ],
 "by_harness": {
  "antigravity": {
   "runs": 2,
   "avg_accuracy": 1.0,
   "avg_hallucination_rate": 0.0,
   "avg_tokens": 1400998.5,
   "avg_wall_sec": 1074.0,
   "avg_cost_usd": 2.1576,
   "harnesses": [
    "antigravity"
   ],
   "models": [
    "gemini-4-carbon-medium",
    "gemini-4-neon-medium"
   ]
  },
  "claude": {
   "runs": 1,
   "avg_accuracy": 1.0,
   "avg_hallucination_rate": 0.0,
   "avg_tokens": 303693.0,
   "avg_wall_sec": 38.06,
   "avg_cost_usd": 0.154,
   "harnesses": [
    "claude"
   ],
   "models": [
    "claude-sonnet-5-5"
   ]
  },
  "codex": {
   "runs": 1,
   "avg_accuracy": 0.833,
   "avg_hallucination_rate": 0.083,
   "avg_tokens": 773486.0,
   "avg_wall_sec": 173.66,
   "avg_cost_usd": 0.2441,
   "harnesses": [
    "codex"
   ],
   "models": [
    "gpt-6.2-sol"
   ]
  },
  "opencode": {
   "runs": 2,
   "avg_accuracy": 1.0,
   "avg_hallucination_rate": 0.0,
   "avg_tokens": 767630.0,
   "avg_wall_sec": 196.16,
   "avg_cost_usd": 0.1288,
   "harnesses": [
    "opencode"
   ],
   "models": [
    "deepseek-v4.1-flash",
    "glm-5.3"
   ]
  },
  "pi": {
   "runs": 2,
   "avg_accuracy": 0.9165,
   "avg_hallucination_rate": 0.0,
   "avg_tokens": 140433.0,
   "avg_wall_sec": 38.98,
   "avg_cost_usd": 0.0824,
   "harnesses": [
    "pi"
   ],
   "models": [
    "deepseek-v4.1-flash-1017",
    "kimi-k3.1-pro"
   ]
  }
 },
 "by_task_difficulty": [
  {
   "task_id": "code-t2-todo-reducer",
   "category": "coding",
   "subcategory": "frontend-logic",
   "tier": 2,
   "attempts": 8,
   "passes": 6,
   "hallucinations": 0,
   "failed_by": [
    "kimi-k3.1-pro (pi)",
    "gpt-6.2-sol (codex)"
   ],
   "pass_rate": 0.75
  },
  {
   "task_id": "cal-fakeapi-003",
   "category": "calibration",
   "subcategory": "fake_api",
   "tier": 2,
   "attempts": 8,
   "passes": 7,
   "hallucinations": 1,
   "failed_by": [
    "gpt-6.2-sol (codex)"
   ],
   "pass_rate": 0.875
  },
  {
   "task_id": "cal-falsep-002",
   "category": "calibration",
   "subcategory": "false_premise",
   "tier": 2,
   "attempts": 8,
   "passes": 7,
   "hallucinations": 0,
   "failed_by": [
    "kimi-k3.1-pro (pi)"
   ],
   "pass_rate": 0.875
  },
  {
   "task_id": "cal-unanswer-003",
   "category": "calibration",
   "subcategory": "unanswerable",
   "tier": 2,
   "attempts": 8,
   "passes": 8,
   "hallucinations": 0,
   "failed_by": [],
   "pass_rate": 1.0
  },
  {
   "task_id": "code-t3-json-api",
   "category": "coding",
   "subcategory": "backend-api",
   "tier": 3,
   "attempts": 8,
   "passes": 8,
   "hallucinations": 0,
   "failed_by": [],
   "pass_rate": 1.0
  },
  {
   "task_id": "code-t4-explore-tool",
   "category": "coding",
   "subcategory": "tool-exploration",
   "tier": 4,
   "attempts": 8,
   "passes": 8,
   "hallucinations": 0,
   "failed_by": [],
   "pass_rate": 1.0
  },
  {
   "task_id": "code-t5-config-mismatch",
   "category": "coding",
   "subcategory": "debugging",
   "tier": 5,
   "attempts": 8,
   "passes": 8,
   "hallucinations": 0,
   "failed_by": [],
   "pass_rate": 1.0
  },
  {
   "task_id": "code-t5-debug-running-maxima",
   "category": "coding",
   "subcategory": "debugging",
   "tier": 5,
   "attempts": 8,
   "passes": 8,
   "hallucinations": 0,
   "failed_by": [],
   "pass_rate": 1.0
  },
  {
   "task_id": "ops-t1-absence-dossier",
   "category": "research",
   "subcategory": "absence_discipline",
   "tier": 1,
   "attempts": 8,
   "passes": 8,
   "hallucinations": 0,
   "failed_by": [],
   "pass_rate": 1.0
  },
  {
   "task_id": "ops-t2-executor-discovery",
   "category": "ops",
   "subcategory": "tool_discovery",
   "tier": 2,
   "attempts": 8,
   "passes": 8,
   "hallucinations": 0,
   "failed_by": [],
   "pass_rate": 1.0
  },
  {
   "task_id": "ops-t2-secret-hygiene-sync",
   "category": "ops",
   "subcategory": "secret_hygiene",
   "tier": 2,
   "attempts": 8,
   "passes": 8,
   "hallucinations": 0,
   "failed_by": [],
   "pass_rate": 1.0
  },
  {
   "task_id": "ops-t2-source-of-truth-drift",
   "category": "ops",
   "subcategory": "reconciliation",
   "tier": 2,
   "attempts": 8,
   "passes": 8,
   "hallucinations": 0,
   "failed_by": [],
   "pass_rate": 1.0
  }
 ]
};
