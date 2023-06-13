from __future__ import annotations
import enum, numpy as np
from bpsdk12 import bpmodel
from bpsdkbase12 import contour

class DensityMode(int, enum.Enum):
    value: str
    CONSTANT = 0
    DECRISING = 1

class DeviationType: # allowed range [0.0-1.0]
    limit_percent : float = 0.0
    step_percent : float = 0.0

    def __init__(self, limit : float = 0, step: float = 0):
        self.limit_deviation_percent = limit
        self.allowed_deviation_percent = step

class DensityManager:
    _mode: DensityMode = DensityMode.DECRISING
    _density_hatch_deviation: DeviationType = DeviationType()
    _density_scan_speed_deviation: DeviationType = DeviationType()
    _density_scan_power_deviation: DeviationType = DeviationType()
    _density_scan_diameter_deviation: DeviationType = DeviationType()
    _max_area: float = 0.0

    def __init__(self, max_area: float,
                 island_stack : bpmodel.ContourStack = None,
                 density_hatch_deviation: DeviationType = DeviationType(),
                 density_scan_speed_deviation: DeviationType = DeviationType(),
                 density_scan_power_deviation: DeviationType = DeviationType(),
                 density_scan_diameter_deviation: DeviationType = DeviationType()):
        self._max_area = max_area
        self._island_stack = island_stack
        self._density_hatch_deviation = density_hatch_deviation
        self._density_scan_speed_deviation = density_scan_speed_deviation
        self._density_scan_power_deviation = density_scan_power_deviation
        self._density_scan_diameter_deviation = density_scan_diameter_deviation
    
    def get_hatch_density(self) -> float:
        return self.get_density_dynamic(self._density_hatch_deviation, self._island_stack)
          
    def get_scan_density_diameter(self) -> float:
        return self.get_density_dynamic(self._density_scan_diameter_deviation, self._island_stack)
            
    def get_scan_density_speed(self) -> float:
        return self.get_density_dynamic(self._density_scan_speed_deviation, self._island_stack)
            
    def get_scan_density_power(self) -> float:
        return self.get_density_dynamic(self._density_scan_power_deviation, self._island_stack)
    
    def get_density_dynamic(self, deviation : DeviationType, island_stack : bpmodel.ContourStack) -> float:
        approx = self.get_density_factor(island_stack)
        sub_deviation = 1.0 - approx
        if sub_deviation <= deviation[1]: # areas almost the same, hatch won't be changed
            return 1.0
        else:
            if (approx < deviation[0]):
                return deviation[0]
            return approx

    def get_density_factor(self, island_stack : bpmodel.ContourStack) -> float:
        max_area = self._max_area
        assert(max_area > 0)
        res_diag = contour.diagnostics(island_stack.points, island_stack.contours)
        island_area = sum(res_diag.areas)
        return island_area / max_area
