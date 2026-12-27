"""Central logging setup for FastAPI/Uvicorn, MCP, and LangChain/LangGraph."""
from __future__ import annotations

import logging
import logging.config
import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _level(env_name: str, default: str = "INFO") -> str:
    value = os.getenv(env_name, default).upper()
    return value if value in logging.getLevelNamesMapping() else default


def configure_logging() -> None:
    """Configure domain-specific logs; console output always goes to stderr.

    MCP stdio uses stdout for JSON-RPC messages, so writing logs to stdout
    would corrupt the protocol stream.
    """
    load_dotenv(PROJECT_ROOT / ".env", override=False)
    configured_dir = Path(os.getenv("LOG_DIR", "logs"))
    log_dir = configured_dir if configured_dir.is_absolute() else PROJECT_ROOT / configured_dir
    log_dir.mkdir(parents=True, exist_ok=True)

    fmt = "%(asctime)s %(levelname)s [%(name)s] %(message)s"
    common_file = {
        "class": "logging.handlers.RotatingFileHandler",
        "maxBytes": 5_000_000,
        "backupCount": 5,
        "encoding": "utf-8",
        "formatter": "standard",
    }
    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "standard": {"format": fmt, "datefmt": "%Y-%m-%d %H:%M:%S"},
        },
        "handlers": {
            "stderr": {
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stderr",
                "formatter": "standard",
            },
            "fastapi_file": {**common_file, "filename": str(log_dir / "fastapi.log")},
            "mcp_file": {**common_file, "filename": str(log_dir / "mcp.log")},
            "langchain_file": {**common_file, "filename": str(log_dir / "langchain.log")},
        },
        "root": {"level": "WARNING", "handlers": ["stderr"]},
        "loggers": {
            "fastapi": {
                "level": _level("FASTAPI_LOG_LEVEL"),
                "handlers": ["stderr", "fastapi_file"],
                "propagate": False,
            },
            "uvicorn": {
                "level": _level("FASTAPI_LOG_LEVEL"),
                "handlers": ["stderr", "fastapi_file"],
                "propagate": False,
            },
            "lidar_agent.api": {
                "level": _level("FASTAPI_LOG_LEVEL"),
                "handlers": ["stderr", "fastapi_file"],
                "propagate": False,
            },
            "mcp": {
                "level": _level("MCP_LOG_LEVEL"),
                "handlers": ["stderr", "mcp_file"],
                "propagate": False,
            },
            "lidar_agent.hardware": {
                "level": _level("MCP_LOG_LEVEL"),
                "handlers": ["stderr", "mcp_file"],
                "propagate": False,
            },
            "langchain": {
                "level": _level("LANGCHAIN_LOG_LEVEL"),
                "handlers": ["stderr", "langchain_file"],
                "propagate": False,
            },
            "langchain_core": {
                "level": _level("LANGCHAIN_LOG_LEVEL"),
                "handlers": ["stderr", "langchain_file"],
                "propagate": False,
            },
            "langgraph": {
                "level": _level("LANGCHAIN_LOG_LEVEL"),
                "handlers": ["stderr", "langchain_file"],
                "propagate": False,
            },
            "langsmith": {
                "level": _level("LANGCHAIN_LOG_LEVEL"),
                "handlers": ["stderr", "langchain_file"],
                "propagate": False,
            },
        },
    })
