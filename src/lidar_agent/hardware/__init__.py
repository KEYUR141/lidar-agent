from lidar_agent.config import settings
from lidar_agent.hardware.base import VacuumInterface
from lidar_agent.hardware.simulator import SimulatedVacuum
from lidar_agent.hardware.tuya_client import TuyaVacuum

def get_vacuum() -> VacuumInterface:
    if settings.vacuum_mode == "tuya":
        return TuyaVacuum()
    return SimulatedVacuum()