from mcp.server.fastmcp import FastMCP 
from lidar_agent.hardware import get_vacuum
from lidar_agent.hardware.base import CleanMode, SuctionLevel, WaterLevel

mcp = FastMCP("lidar-vacuum")
vacuum = get_vacuum()

@mcp.tool()
def get_status()->dict:
    try:
        return vacuum.get_status().model_dump()
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def start_cleaning(mode:CleanMode="smart", suction:SuctionLevel="normal", cistern:WaterLevel="closed")->str:
    try:
        return vacuum.start_clean(mode, suction, cistern)
    except Exception as e:
        return f"Error starting cleaning: {e}"

@mcp.tool()
def pause_cleaning()->str:
    try:
        return vacuum.pause()
    except Exception as e:
        return f"Error pausing cleaning: {e}"

@mcp.tool()
def return_to_dock()->str:
    try:
        return vacuum.return_to_dock()
    except Exception as e:
        return f"Error returning to dock: {e}"

@mcp.tool()
def seek()->str:
    try:
        return vacuum.seek()
    except Exception as e:
        return f"Error seeking vacuum: {e}"


if __name__ == "__main__":
    mcp.run(transport="stdio")