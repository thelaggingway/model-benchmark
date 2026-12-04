"""Model clients: how the benchmark talks to the model under test.

  - openai_compat.py: raw chat-completions client (no tools). Used for `api`
    mode tasks (calibration / knowledge / short-form) and as the transport for
    the agentic loop.
  - agentic.py: a function-calling agent loop with sandboxed tools (shell,
    file ops, web search). Used for `agentic` mode tasks (coding / research).
"""

from .openai_compat import OpenAICompatClient, ModelConfig  # noqa: F401
from .agentic import AgenticClient, AgentResult  # noqa: F401