# lidar-agent

## Logging

The application uses Python logging with separate rotating files for each
subsystem:

- `logs/fastapi.log` for FastAPI, Uvicorn, and `lidar_agent.api` logs
- `logs/mcp.log` for the MCP SDK and vacuum hardware logs
- `logs/langchain.log` for LangChain, LangGraph, and LangSmith logs

All log lines also go to stderr. This keeps stdout clean for MCP's stdio
transport, where stdout carries the JSON-RPC protocol. Log files rotate at
5 MB and retain five backups. The `logs/` directory is ignored by Git.

Copy `.env.example` to `.env` to set `FASTAPI_LOG_LEVEL`, `MCP_LOG_LEVEL`, and
`LANGCHAIN_LOG_LEVEL` independently. Each accepts `DEBUG`, `INFO`, `WARNING`,
`ERROR`, or `CRITICAL`. `LOG_DIR` selects the log directory and defaults to
`logs` under the repository root.

Call `configure_logging()` before starting an app or server. The MCP server
configures logging before calling `mcp.run(transport="stdio")`.
