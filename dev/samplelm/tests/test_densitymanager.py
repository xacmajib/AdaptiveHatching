from __future__ import annotations
from bpsdk12 import bpmodel
import numpy as np

import samplelm.density_manager as dmr

def test_init_density_manager_valid_parameters():
    dm = dmr.DensityManager([], np.empty([]), 
                        dmr.DeviationType(10.0, 20.0),
                        dmr.DeviationType(30.0, 40.0), 
                        dmr.DeviationType(50.0, 60.0), 
                        dmr.DeviationType(70.0, 80.0))
    assert 10.0 == dm._density_hatch_deviation.limit_percent and 20.0 == dm._density_hatch_deviation.step_percent
    assert 70.0 == dm._density_scan_diameter_deviation.limit_percent and 80.0 == dm._density_scan_diameter_deviation.step_percent
    assert 50.0 == dm._density_scan_power_deviation.limit_percent and 60.0 == dm._density_scan_power_deviation.step_percent
    assert 30.0 == dm._density_scan_speed_deviation.limit_percent and 40.0 == dm._density_scan_speed_deviation.step_percent

    assert len(dm.get_island_stacks()) == 0
    
def test_init_density_manager_valid_stack_with_order():
    dm = dmr.DensityManager([bpmodel.ContourStack(name='cs1'), bpmodel.ContourStack(name='cs2'), bpmodel.ContourStack(name='cs3')],
                        np.array([300.0, 1234.0, 1.0]), 
                        dmr.DeviationType(),
                        dmr.DeviationType(), 
                        dmr.DeviationType(), 
                        dmr.DeviationType())
    assert len(dm._island_stacks_with_areas) == 3
    assert dm._island_stacks_with_areas[0][0].name == 'cs3'
    assert dm._island_stacks_with_areas[1][0].name == 'cs1'
    assert dm._island_stacks_with_areas[2][0].name == 'cs2'

def test_init_density_manager_valid_minmax_areas():
    dm = dmr.DensityManager([bpmodel.ContourStack()] * 10,
                        np.array([3.0, 1.01, 300001.1, 300001.0, 1.1, 0.1, 10.0, 444.5, 123.4, 1.05]))
    assert len(dm._island_stacks_with_areas) == 10
    assert dm._min_area == 0.1
    assert dm._max_area == 300001.1

def test_get_hatch_density_valid():
    dm = dmr.DensityManager([bpmodel.ContourStack()] * 4,
                        np.array([100, 60, 30, 10]), 
                        dmr.DeviationType(0.5, 0.2))
    assert len(dm._island_stacks_with_areas) == 4
    assert dm.get_hatch_density(0) == 0.5
    assert dm.get_hatch_density(1) == 0.5
    assert dm.get_hatch_density(2) == 0.4
    assert dm.get_hatch_density(3) == 1.0

def test_get_scanning_density_valid():
    dm = dmr.DensityManager([bpmodel.ContourStack()] * 4,
                        np.array([100, 60, 30, 10]), 
                        dmr.DeviationType(),
                        dmr.DeviationType(0.5, 0.33), 
                        dmr.DeviationType(0.1, 0.25), 
                        dmr.DeviationType(0.65, 0.1))
    assert len(dm._island_stacks_with_areas) == 4
    assert dm.get_scan_density_speed(0) == 0.5
    assert dm.get_scan_density_power(1) == 0.1
    assert dm.get_scan_density_diameter(2) == 0.4


