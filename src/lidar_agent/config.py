import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Literal
load_dotenv()

from pydantic import BaseModel


class Settings(BaseModel):
    vacuum_mode: Literal["simulator", "tuya"] = "simulator"
    tuya_device_id: str = ""
    tuya_ip: str = ""
    tuya_local_key: str = ""
    tuya_version: float = 3.3
    db_path: Path = Path("data/lidar_agent.db")
    google_api_key: str = ""
    tavily_api_key: str = ""

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()
        return cls(
            vacuum_mode=os.getenv("VACUUM_MODE", "simulator"),
            tuya_device_id=os.getenv("TUYA_DEVICE_ID", ""),
            tuya_ip=os.getenv("TUYA_IP", ""),
            tuya_local_key=os.getenv("TUYA_LOCAL_KEY", ""),
            tuya_version=float(os.getenv("TUYA_VERSION", "3.3")),
            db_path=Path(os.getenv("DB_PATH", "data/lidar_agent.db")),
            google_api_key=os.getenv("GOOGLE_API_KEY", ""),
            tavily_api_key=os.getenv("TAVILY_API_KEY", ""),
        )

settings = Settings.from_env()