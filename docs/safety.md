# AGI Core Architecture Notes

## Security
- Use environment variables for Neo4j credentials and runtime configuration.
- `ExecutionToolkit.execute_python_snippet` evaluates only bounded literals and arithmetic expressions; it is not a general-purpose Python sandbox.
- Do not add unrestricted code execution to the application process. If a future use case requires it, isolate it outside the host process with a separate low-privilege runtime.
- Use deterministic guardrails before taking high-impact actions.

## Production hardening
- Add CI pipelines, linting, and unit tests.
- Add Docker and health checks for distributed workers.
- Prefer secret managers over `.env` files in deployment.
