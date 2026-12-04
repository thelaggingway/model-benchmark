"""model-benchmark: tiered capability benchmark for LLMs.

Design goals:
  1. Every task is objectively scorable (ground truth, executable tests, or
     curated answer keys) — no vibes-based grading.
  2. Hallucination is a first-class metric: trap tasks where the correct
     behavior is to say "I don't know" or to correct a false premise.
  3. Cost accounting: tokens and dollars tracked per task and per model.
"""

__version__ = "0.1.0"