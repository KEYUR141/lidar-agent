import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Literal
load_dotenv()

from pydantic import BaseSettings


class Settings(BaseSettings):
    vaccum_mode: Literal["simulator", "tuya"] = os.getenv("VACCUM_MODE","simulator")
    tuya_device_id: str = os.getenv("TUYA_DEVICE_ID","")
    tuya_ip: str = os.getenv("TUYA_IP","")
    tuya_local_key: str = os.getenv("TUYA_LOCAL_KEY", "")
    tuya_version:str = os.getenv("TUYA_VERSION", "3.3")
    db_path: str = Path(os.getenv("DB_PATH","database.db")).absolute().as_posix()
    google_api_key = str(os.getenv("GOOGLE_API_KEY", ""))
    tavil_api_key = str(os.getenv("TAVIL_API_KEY", "")) 