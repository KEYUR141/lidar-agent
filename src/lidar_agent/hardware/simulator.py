from .base import VacuumInterface, VacuumStatus



class SimulatedVacuum(VacuumInterface):
    def __init__(self):
        self._status = {
            "state": "charge_done", 
            "battery": 100, 
            "suction": "closed", 
            "cistern": "closed", 
            "clean_time_min": 0, 
            "clean_area_sqm": 0, 
            "fault_code": 0, 
            "consumables_min": {"edge_brush": 6240, "roll_brush": 12240, "filter": 8983, "duster_cloth": 3257}, 
            "total_runs": 90
        }
    def get_status(self)->VacuumStatus:
        return VacuumStatus(**self._status)

    def start_clean(self, mode="smart", suction="normal", cistern="closed"):
        self._status["state"] = "cleaning"
        self._status["suction"] = "suction"
        self._status["cistern"] = "cistern"
        self._status["clean_time_min"] += 12
        self._status["clean_area_sqm"] += 18
        self._status["total_runs"] += 1
        self._status["battery"] -= 5
        return "Cleaning started in simulator mode."

    def pause(self):
        self._status["state"] = "paused"
        return "Cleaning paused in simulator mode."

    def return_to_dock(self):
        self._status["state"] = "charge_done"
        self._status["battery"] = 100
        self._status["suction"] = "closed"
        self._status["cistern"] = "closed"
        return "Returned to dock in simulator mode."

    def seek(self):
        return "Beep! Simulated Pro S2 Located."
