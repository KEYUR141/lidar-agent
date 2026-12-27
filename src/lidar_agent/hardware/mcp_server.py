import logging

from lidar_agent.logging_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)

from mcp.server.fastmcp import FastMCP 
from lidar_agent.hardware import get_vacuum
from lidar_agent.hardware.base import CleanMode, SuctionLevel, WaterLevel

mcp = FastMCP("lidar-vacuum")
vacuum = get_vacuum()

@mcp.tool()
def get_status()->dict:
    try:
        return vacuum.get_status().model_dump()
    except Exception:
        logger.exception("MCP tool get_status failed")
        return {"error": "Unable to get vacuum status. See MCP logs for details."}

@mcp.tool()
def start_cleaning(mode:CleanMode="smart", suction:SuctionLevel="normal", cistern:WaterLevel="closed")->str:
    try:
        return vacuum.start_clean(mode, suction, cistern)
    except Exception:
        logger.exception("MCP tool start_cleaning failed")
        return "Error starting cleaning. See MCP logs for details."

@mcp.tool()
def pause_cleaning()->str:
    try:
        return vacuum.pause()
    except Exception:
        logger.exception("MCP tool pause_cleaning failed")
        return "Error pausing cleaning. See MCP logs for details."

@mcp.tool()
def return_to_dock()->str:
    try:
        return vacuum.return_to_dock()
    except Exception:
        logger.exception("MCP tool return_to_dock failed")
        return "Error returning to dock. See MCP logs for details."

@mcp.tool()
def seek()->str:
    try:
        return vacuum.seek()
    except Exception:
        logger.exception("MCP tool seek failed")
        return "Error seeking vacuum. See MCP logs for details."


if __name__ == "__main__":
    mcp.run(transport="stdio")