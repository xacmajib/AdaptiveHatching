from __future__ import annotations
import enum, numpy as np
from bpparameter import machine_model, model, pipeline_model
from bpsdk12 import bpmodel

class DensityMode(int, enum.Enum):
    value: str
    CONSTANT = 0
    DECRISING = 1

class DeviationType: # allowed range [0.0-1.0]
    limit_percent : float = 0.0
    step_percent : float = 0.0

    def __init__(self, limit : float = 0.0, step: float = 0.0):
        self.limit_percent = limit
        self.step_percent = step

class DensityManager:
    _island_stacks_with_areas: list[tuple[bpmodel.ContourStack, float]] # [stack, area]
    _mode: DensityMode
    _density_hatch_deviation: DeviationType
    _density_scan_speed_deviation: DeviationType
    _density_scan_power_deviation: DeviationType
    _density_scan_diameter_deviation: DeviationType

    _min_area: float = 0.0
    _max_area: float = 0.0

    def __init__(self, island_stacks: list[bpmodel.ContourStack] = [],
                 islands_areas: np.ndarray = np.empty([]),
               #  mode: DensityMode,
                 density_hatch_deviation: DeviationType = DeviationType(),
                 density_scan_speed_deviation: DeviationType = DeviationType(),
                 density_scan_power_deviation: DeviationType = DeviationType(),
                 density_scan_diameter_deviation: DeviationType = DeviationType()):
        #self._mode = mode
        self._density_hatch_deviation = density_hatch_deviation
        self._density_scan_speed_deviation = density_scan_speed_deviation
        self._density_scan_power_deviation = density_scan_power_deviation
        self._density_scan_diameter_deviation = density_scan_diameter_deviation
        self._island_stacks_with_areas = []
        assert (len(island_stacks) == len(island_stacks))
        if (len(island_stacks) > 0):
            self._island_stacks_with_areas = [(obj, area) for obj, area in zip(island_stacks, islands_areas)]
            self._island_stacks_with_areas = sorted(self._island_stacks_with_areas, key=lambda stack: stack[1] )
            self._min_area = self._island_stacks_with_areas[0][1]
            self._max_area = self._island_stacks_with_areas[len(self._island_stacks_with_areas)-1][1]

    def get_island_stacks(self) -> list[tuple[bpmodel.ContourStack, float]] :
        return self._island_stacks_with_areas
    
    def get_hatch_density(self, index_island: int) -> float:
        return self.get_density_dynamic(self._density_hatch_deviation, index_island)
          
    def get_scan_density_diameter(self, index_island: int) -> float:
        return self.get_density_dynamic(self._density_scan_diameter_deviation, index_island)
            
    def get_scan_density_speed(self, index_island: int) -> float:
        return self.get_density_dynamic(self._density_scan_speed_deviation, index_island)
            
    def get_scan_density_power(self, index_island: int) -> float:
        return self.get_density_dynamic(self._density_scan_power_deviation, index_island)
    
    def get_density_dynamic(self, deviation : DeviationType, index_island: int) -> float:
        approx = self.get_density_factor(index_island)
        sub_deviation = 1.0 - approx
        if sub_deviation <= deviation.step_percent: # areas almost the same, hatch won't be changed
            return 1.0
        else:
            result = int(sub_deviation / deviation.step_percent) * deviation.step_percent
            if (result > deviation.limit_percent):
                return deviation.limit_percent
            else:
                return result

    def get_density_factor(self, index_island: int) -> float:
        assert(self._max_area > 0)
        area = self._island_stacks_with_areas[index_island][1]
        return area / self._max_area
