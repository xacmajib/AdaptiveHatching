from __future__ import annotations
from bpsdk12 import bpfilling, bpmodel
from . import logger, parameters as p, types


def _calculate_hatch_angle(angle: float, increment: float, slice_index: int) -> float:
    return angle + slice_index * increment

def _calculate_hatch_shift(distance: float, enabled: bool, slice_index: int) -> float:
    if not enabled:
        return 0.0
    if slice_index % 2 == 0:
        return distance * 0.25
    return distance * 0.75


def hatch(slices: bpmodel.ContourStack, slice_index: int, pctx: types.ProcessingContext, p_filling: p.LmFilling, density: float) -> bpmodel.VectorStack:
    shift = _calculate_hatch_shift(p_filling.hatchFill_hatchDistance, p_filling.hatchFill_shift_enabled, slice_index)
    angle = _calculate_hatch_angle(p_filling.hatchFill_angle, p_filling.hatchFill_incrementAngle, slice_index)
    result = bpfilling.fill_hatch(
        slices,
        hatch_distance=p_filling.hatchFill_hatchDistance * density,
        cross_hatches=False,
        zig_zag=p_filling.hatchFill_sorting is not p.LmNoPatternHatchSorting.ZIG_ZIG,
        hatch_angle=angle,
        hatch_shift=shift,
        gasflow_enabled=pctx.job.platform.gasFlow_enable,
        gasflow_angle=pctx.gasflow_angle,
        minimize_jumps=p_filling.hatchFill_sorting is p.LmNoPatternHatchSorting.OPTIMIZED,
        min_hatch_length=0.0)
    return result.vector_stack


def cross(slices: bpmodel.ContourStack, slice_index: int, pctx: types.ProcessingContext, p_filling: p.LmFilling, density: float) -> bpmodel.VectorStack:
    shift = _calculate_hatch_shift(p_filling.crossFill_hatchDistance, p_filling.crossFill_shift_enabled, slice_index)
    angle = _calculate_hatch_angle(p_filling.crossFill_angle, p_filling.crossFill_incrementAngle, slice_index)
    result = bpfilling.fill_hatch(
        slices,
        hatch_distance=p_filling.crossFill_hatchDistance * density,
        cross_hatches=True,
        zig_zag=p_filling.crossFill_sorting is not p.LmNoPatternHatchSorting.ZIG_ZIG,
        hatch_angle=angle,
        hatch_shift=shift,
        minimize_jumps=p_filling.crossFill_sorting is p.LmNoPatternHatchSorting.OPTIMIZED,
        min_hatch_length=0.0,
        gasflow_enabled=pctx.job.platform.gasFlow_enable,
        gasflow_angle=pctx.gasflow_angle)
    return result.vector_stack


def stripes(slices: bpmodel.ContourStack, slice_index: int, pctx: types.ProcessingContext, p_filling: p.LmFilling) -> bpmodel.VectorStack:
    shift = _calculate_hatch_shift(p_filling.stripeFill_hatchDistance, p_filling.stripeFill_shift_enabled, slice_index)
    angle = _calculate_hatch_angle(p_filling.stripeFill_angle, p_filling.stripeFill_incrementAngle, slice_index)
    result = bpfilling.fill_stripe_hatch(
        slices,
        pattern_size=p_filling.stripeFill_patternSize,
        pattern_offset=p_filling.stripeFill_patternOffset,
        pattern_angle=angle,
        pattern_shift=0.0,
        hatch_distance=p_filling.stripeFill_hatchDistance,
        zig_zag=p_filling.stripeFill_sorting is not p.LmNoPatternHatchSorting.ZIG_ZIG,
        minimize_jumps=p_filling.stripeFill_sorting is p.LmNoPatternHatchSorting.OPTIMIZED,
        min_hatch_length=0.0,
        hatch_angle=0.0,
        hatch_shift=shift,
        gasflow_enabled=pctx.job.platform.gasFlow_enable,
        gasflow_angle=pctx.gasflow_angle)
    return result.vector_stack

def chess(slices: bpmodel.ContourStack, slice_index: int, pctx: types.ProcessingContext, p_filling: p.LmFilling) -> bpmodel.VectorStack:
    # Preparation
    orientation_dict = {
        p.LmChessFillOrientation.NINETY_ZERO:   (  0.0, -90.0),
        p.LmChessFillOrientation.ZERO_NINETY:   (-90.0,   0.0),
        p.LmChessFillOrientation.NINETY_NINETY: (  0.0,   0.0),
        p.LmChessFillOrientation.ZERO_ZERO:     (-90.0, -90.0),
    }
    order_mode_dict = {
        p.LmChessFillOrder.LINE_BASED: "LINE_BASED",
        p.LmChessFillOrder.FIELD_BASED: "FIELD_BASED",
        p.LmChessFillOrder.IN2OUT: "IN_TO_OUT",
        p.LmChessFillOrder.OUT2IN: "OUT_TO_IN",
    }
    angle = _calculate_hatch_angle(p_filling.chessFill_startAngle, p_filling.chessFill_incrementAngle, slice_index)
    shiftX = (p_filling.chessFill_patternSizeX / p_filling.chessFill_shift) * (slice_index % p_filling.chessFill_shift) if p_filling.chessFill_shift > 0 else 0.0
    shiftY = (p_filling.chessFill_patternSizeY / p_filling.chessFill_shift) * (slice_index % p_filling.chessFill_shift) if p_filling.chessFill_shift > 0 else 0.0
    
    # Normal behaviour
    if p_filling.chessFill_smallAreaOptimization_enabled:
        chessFill_minimalFieldSize = p_filling.chessFill_minimalFieldSize
    else:
        chessFill_minimalFieldSize = 0.0
    # TODO 
    # This should be reverted later, this is a temporary fix for the fill_chess_hatch operator
    # that is broken when called with chessFill_smallAreaOptimization_enabled == true (and min_field_size > 0) and
    # with field_order_mode = In2Out or Out2In 
    # Cf. US 1055655

    if p_filling.chessFill_order is p.LmChessFillOrder.IN2OUT or p_filling.chessFill_order is p.LmChessFillOrder.OUT2IN:
        chessFill_minimalFieldSize = 0.0

    # Call the chess filler
    result = bpfilling.fill_chess_hatch(
        slices,
        pattern_size_x=p_filling.chessFill_patternSizeX,
        pattern_size_y=p_filling.chessFill_patternSizeY,
        pattern_offset_x=p_filling.chessFill_patternOffset,
        pattern_offset_y= p_filling.chessFill_patternOffset,
        zig_zag=p_filling.chessFill_sorting is not p.LmNoPatternHatchSorting.ZIG_ZIG,
        hatch_angle_black=orientation_dict[p_filling.chessFill_orientation][1],
        hatch_angle_white=orientation_dict[p_filling.chessFill_orientation][0],
        minimize_jumps=p_filling.chessFill_sorting is p.LmNoPatternHatchSorting.OPTIMIZED,
        field_order_mode=order_mode_dict[p_filling.chessFill_order],
        hatch_distance=p_filling.chessFill_hatchDistance,
        pattern_angle=angle,
        pattern_shift_x=shiftX,
        pattern_shift_y=shiftY,
        min_field_size=chessFill_minimalFieldSize,
        gasflow_enabled=pctx.job.platform.gasFlow_enable,
        gasflow_angle=pctx.gasflow_angle)
    return result.vector_stack


@logger.track
def fill(slices: bpmodel.ContourStack, slice_index: int, pctx: types.ProcessingContext, p_filling: p.LmFilling, density: float) -> bpmodel.VectorStack:
    if p_filling.fill_pattern is p.LmFillPattern.NO_PATTERN:
        if p_filling.fill_pattern_noPattern is p.LmFillPatternNoPattern.CROSS:
            return cross(slices, slice_index, pctx, p_filling, density)
        elif p_filling.fill_pattern_noPattern is p.LmFillPatternNoPattern.HATCH:
            return hatch(slices, slice_index, pctx, p_filling, density)
        else:
            raise NotImplementedError(f"Unimplemented no_pattern={p_filling.fill_pattern_noPattern}")
    elif p_filling.fill_pattern is p.LmFillPattern.STRIPE:
        return stripes(slices, slice_index, pctx, p_filling)
    elif p_filling.fill_pattern is p.LmFillPattern.CHESS:
        return chess(slices, slice_index, pctx, p_filling)
    else:
        raise NotImplementedError(f"Unimplemented fill_pattern={p_filling.fill_pattern}")
