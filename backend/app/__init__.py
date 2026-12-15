"""AI Code Assistant backend — layered package.

Layers (dependencies point inward only):
  api/           HTTP routers + dependency wiring
  core/          config-adjacent cross-cutting middleware (rate limit, security headers)
  domain/        pure, network-free logic (language detection, prompts)
  infrastructure/ adapters to the outside world (OpenRouter HTTP, SQLite)
"""
__version__="2.0.0"
