from typing import Literal
from pydantic import BaseModel
from abc import ABC, abstractmethod

SuctionLevel = Literal["closed", "gentle", "normal", "strong"]
WaterLevel = Literal["closed", "low", "middle", "high"]
CleanMode = Literal["smart", "zone", "pose", "part", "chargego"]

class VacuumStatus(BaseModel):
    state: str
    battery: int
    suction: SuctionLevel
    cistern: WaterLevel
    clean_time_min: int
    clean_area_sqm: int
    fault_code: int
    consumables_min: dict[str, int]
    total_runs: int

@abstractmethod
class VacuumInterface(ABC):
    def get_status(self) -> VacuumStatus:
        raise NotImplementedError

    def start_clean(self,mode: CleanMode = "smart", 
        suction: SuctionLevel="normal", 
        cistern: WaterLevel="closed") -> str:

        raise NotImplementedError

    def pause(self)-> str:
        raise NotImplementedError

    def return_to_dock(self)-> str:
        raise NotImplementedError

    def seek(self)->str:
        raise NotImplementedError

    