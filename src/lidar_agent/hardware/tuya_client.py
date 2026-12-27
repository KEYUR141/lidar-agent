import logging

from .base import VacuumInterface, VacuumStatus
import tinytuya
from lidar_agent.config import settings

logger = logging.getLogger(__name__)


class TuyaVacuum(VacuumInterface):

    def __init__(self):
        self.device = tinytuya.Device(
            settings.tuya_device_id,
            settings.tuya_ip,
            settings.tuya_local_key,
            version=settings.tuya_version
        )
        self.device.set_socketPersistent(False)

    def get_status(self)->VacuumStatus:
        try:
            raw = self.device.status()
            if "dps" not in raw:
                raise ValueError("Invalid response from Tuya device")
            dps = raw["dps"]

            return VacuumStatus(
                state=dps.get("5", "unknown"),
                battery=dps.get("8", 0),
                suction=dps.get("9", "closed"),
                cistern=dps.get("10", "closed"),
                clean_time_min=int(dps.get("6", 0)),
                clean_area_sqm=int(dps.get("7", 0)),
                fault_code=int(dps.get("28", 0)),
                consumables_min={
                    "edge_brush": dps.get("17", 0),
                    "roll_brush": dps.get("19", 0),
                    "filter": dps.get("21", 0),
                    "duster_cloth": dps.get("23", 0)
                },
                total_runs=int(dps.get("30", 0))
            )
        except Exception:
            logger.exception("Error getting status from Tuya device")
            return VacuumStatus(
            state="unknown",
            battery=0,
            suction="closed",
            cistern="closed",
            clean_time_min=0,
            clean_area_sqm=0,
            fault_code=0,
            consumables_min={"edge_brush": 0, "roll_brush": 0, "filter": 0, "duster_cloth": 0},
            total_runs=0,
        )
        

    def start_clean(self, mode="start", suction="normal", cistern="closed"):
        try:
            self.device.set_multiple_values({"4": mode, 
                "9": suction, 
                "10": cistern})
            return "Cleaning started on Tuya device."
        except Exception:
            logger.exception("Error starting clean on Tuya device")
            return "Failed to start cleaning."
    def pause(self):
        try:
            self.device.set_value({"2": True})
            return "Cleaning paused on Tuya device."
        except Exception:
            logger.exception("Error pausing clean on Tuya device")
            return "Failed to pause cleaning."

    def return_to_dock(self):
        try:
            self.device.set_value("3", True)
            return "Returning to dock on Tuya device."
        except Exception:
            logger.exception("Error returning to dock on Tuya device")
            return "Failed to return to dock."
        
    def seek(self):
        try:
            self.device.set_value("11", True)
            return "Beep! Tuya Pro S2 Located."
        except Exception:
            logger.exception("Error seeking Tuya device")
            return "Failed to seek Tuya device."