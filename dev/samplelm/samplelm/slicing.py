from __future__ import annotations

import logging, math, numpy as np, typing

from bpsdk12 import bpmodel
from bpsdk12 import bpslicing

from . import logger, parameters as p, types, utils, usererror as e


def _compute_heights(bi: types.BuildInstance, platform: p.LmPlatformStrategy) -> types.Sliceable:
    if type(bi) is types.BuildMeshInstance:
        result = bpslicing.compute_heights(mesh=bi.mesh, slice_thickness=platform.slice_thickness)
        assert len(result.slice_heights) == len(result.scan_heights)
        return types.Sliceable(bi, result.slice_heights, result.scan_heights)
    else:
        raise TypeError(type(bi))

def sliceables(bis: typing.List[types.BuildInstance], pctx: types.ProcessingContext) -> typing.List[types.Sliceable]:
    platform = pctx.job.platform
    return [_compute_heights(bi, platform) for bi in bis]


# Returns the unique scan heights (excluding padding heights) over all the sliceables
def unique_scan_heights(sliceables: typing.List[types.Sliceable]):
    def scan_heights(zs: types.Sliceable) -> np.ndarray:
        if zs.z_min == -math.inf and zs.z_max == math.inf:
            return zs.scan_heights
        mask = np.logical_and(zs.scan_heights >= zs.z_min, zs.scan_heights < zs.z_max)
        return zs.scan_heights[mask]
    return np.unique(np.concatenate(tuple(scan_heights(zs) for zs in sliceables)))


def zchunk(sliceables: typing.List[types.Sliceable], pctx: types.ProcessingContext, z_index: int, z_min: float, z_max: float) -> types.ZChunk:
    platform = pctx.job.platform

    # Rebuild the sliceable into one with only the selected zchunk
    def _select(zs: types.Sliceable, z_min: float, z_max: float, pctx: types.ProcessingContext) -> typing.Optional[types.Sliceable]:
        # Add extra padding slices for zoning
        # These are only used during zoning calculation
        # HACK! Why is it necessary to add an extra upskin/downskin count?
        strategy = pctx.part_strategy(zs.build_instance.part_info.entity)
        zdown = platform.slice_thickness * (strategy.downskin_count + 1)
        zup = platform.slice_thickness * (strategy.upskin_count + 1)

        # Trim the slice and scan heights to only relevant heights
        mask = np.logical_and(zs.scan_heights >= z_min - zdown, zs.scan_heights < z_max + zup)
        scan_heights = zs.scan_heights[mask]
        if len(scan_heights) <= 0:
            return None
        return types.Sliceable(zs.build_instance, slice_heights=zs.slice_heights[mask], scan_heights=scan_heights, z_min=z_min, z_max=z_max)

    # Rebuilds each sliceable and filters if it contains no slice heights
    def _filter_map(sliceables: typing.List[types.Sliceable], z_min: float, z_max: float, pctx: types.ProcessingContext) -> typing.Iterable[types.Sliceable]:
        for zs in sliceables:
            zs = _select(zs, z_min, z_max, pctx)
            if zs is not None:
                yield zs

    s = list(_filter_map(sliceables, z_min, z_max, pctx))
    return types.ZChunk(z_index, s)


def zchunks(sliceables: typing.List[types.Sliceable], pctx: types.ProcessingContext) -> typing.Iterable[types.ZChunk]:
    log = logging.getLogger()
    platform = pctx.job.platform

    # Debug slices by restricting zchunks to a hardcoded zrange
    if platform.zchunk_strategy is p.ZChunkStrategy.DEBUG_SLICES:
        yield zchunk(sliceables, pctx, z_index=0, z_min=platform.chunk_z_min, z_max=platform.chunk_z_max)
        return

    # Short circuit when zchunking is disabled
    if platform.zchunk_strategy is p.ZChunkStrategy.DISABLE:
        yield types.ZChunk(0, sliceables)
        return

    # Accumulate all the unique scan heights
    scan_heights = np.unique(np.concatenate(tuple(zs.scan_heights for zs in sliceables)))

    if platform.zchunk_strategy is p.ZChunkStrategy.LAYERS_PER_ZCHUNK:
        nlayers = platform.layers_per_zchunk
        nzchunks = int(math.ceil(len(scan_heights) / nlayers))

        # Schedule the zchunks
        for zi in range(nzchunks):
            ibegin = zi * nlayers
            iend = (zi + 1) * nlayers

            # Be careful to include all slices at the first and last zchunk
            # Ignore the zchunk min or max at first and last zchunk respectively
            z_min = -math.inf if zi == 0 else scan_heights.item(ibegin)
            z_max = math.inf if iend >= len(scan_heights) else scan_heights.item(iend)

            log.info(f"##[startsection] Z-chunk {zi + 1}/{nzchunks}")
            log.info(f"zchunk: z_min={z_min}, z_max={z_max}")

            zc = zchunk(sliceables, pctx, z_index=zi, z_min=z_min, z_max=z_max)
            log.info(f"zchunk: len(sliceables)={len(zc.sliceables)}\n")

            if len(zc.sliceables) > 0:
                yield zc
            log.info("##[endsection]\n")

        return

    raise ValueError(platform.zchunk_strategy)


def _fix_contour_stack(cs: bpmodel.ContourStack, p_platform: p.LmPlatformStrategy) -> bpmodel.ContourStack:
    """
    Fixes a contour stack based on the job's fixing parameters in the slicing profile
    """
    log = logging.getLogger()

    if p_platform.fix_gapFill_enable:
        log.debug(f"Filling gaps with parameter fix_gapFill_maxSize = {p_platform.fix_gapFill_maxSize}.")
        cs, = bpslicing.fill_gaps(cs,
            max_gap_size=p_platform.fix_gapFill_maxSize)

    try:
        if p_platform.fix_unify_enable:
            log.debug(f"Unifying with parameter fix_unify_mergeSize = {p_platform.fix_unify_mergeSize}.")
            cs, = bpslicing.unify(cs,
                max_merge_gap=p_platform.fix_unify_mergeSize)
        else:
            # Important for zoning, region detection later in the processing
            cs, = bpslicing.unify(cs)
    except Exception as ex:
        if str(ex).endswith("INVALID_GEOMETRY_OPEN_CONTOURS"):
            raise e.UserError.invalid_geometry_open_contours(cs.name)
        raise

    if p_platform.optimize_pointReduction_enable:
        log.debug(f"Applying point reduction with parameter optimize_pointReduction_tolerance = {p_platform.optimize_pointReduction_tolerance}.")
        cs, = bpslicing.reduce_points(cs,
            tolerance=p_platform.optimize_pointReduction_tolerance)
        # Point reduction can break the geometry
        # Unify again to smooth out any issues
        cs, = bpslicing.unify(cs)

    if p_platform.optimize_contourFilter_enable:
        log.debug(f"Filter contours with parameter optimize_contourFilter_minLengthInnerClosed = {p_platform.optimize_contourFilter_minLengthInnerClosed} and parameter optimize_contourFilter_minLengthOuterClosed = {p_platform.optimize_contourFilter_minLengthOuterClosed}.")
        cs, = bpslicing.filter_contours(
            cs,
            min_length_inner_closed=p_platform.optimize_contourFilter_minLengthInnerClosed,
            min_length_outer_closed=p_platform.optimize_contourFilter_minLengthOuterClosed)

    return cs

def _slice(sliceable: types.Sliceable, platform: p.LmPlatformStrategy) -> types.SliceStack:
    log = logging.getLogger()
    bi = sliceable.build_instance
    part_info = bi.part_info
    if type(bi) is types.BuildMeshInstance:
        log.info(f"slice: Slicing {bi.part_type.value} guid={part_info.pi_guid} name={repr(part_info.pi_name)}")
        if bi.part_type is types.PartType.NSSS:
            stack, = bpslicing.slice_triangle_mesh_to_toolpath(bi.mesh, sliceable.slice_heights, sliceable.scan_heights)
            log.info(f"slice:   Resulting stack.nbytes={utils.human_file_size(types._vector_stack_nbytes(stack))}")
            log.info(f"slice:   Resulting len(stack.vectors)={len(stack.vectors)} len(stack.blocks)={len(stack.blocks)} len(stack.slices)={len(stack.slices)}")
            return types.SliceStack(part_info, bi.part_type, stack, z_min=sliceable.z_min, z_max=sliceable.z_max)
        else:
            stack, = bpslicing.slice_triangle_mesh(bi.mesh, sliceable.slice_heights, sliceable.scan_heights)
            stack = _fix_contour_stack(stack, platform)
            log.info(f"slice:   Resulting stack.nbytes={utils.human_file_size(types._contour_stack_nbytes(stack))}")
            log.info(f"slice:   Resulting len(stack.points)={len(stack.points)} len(stack.contours)={len(stack.contours)} len(stack.slices)={len(stack.slices)}")
            return types.SliceStack(part_info, bi.part_type, stack, z_min=sliceable.z_min, z_max=sliceable.z_max)
    else:
        raise TypeError(type(bi))

@logger.track
def process(sliceables: typing.List[types.Sliceable], pctx: types.ProcessingContext) -> typing.List[types.SliceStack]:
    log = logging.getLogger()
    log.info("##[startsection] Slicing")
    stacks = [_slice(sliceable, pctx.job.platform) for sliceable in sliceables]
    log.info(f"slice: Total nbytes={utils.human_file_size(sum(stack.nbytes for stack in stacks))}")
    log.info("##[endsection]\n")
    return stacks

def merge(stacks: typing.Iterable[types.SliceStack]) -> bpmodel.ContourStack:
    sstacks = tuple(ss.stack for ss in stacks if type(ss.stack) is bpmodel.ContourStack)
    return bpslicing.merge(len(sstacks), sstacks).contour_stack
