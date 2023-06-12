from __future__ import annotations
import logging, math, numpy as np, os, typing
from bpsdkbase12 import toolpath, contour as Contour, render, array
from bpsdk12 import bpfilling, bpmodel, bpslicing
from . import exporting, logger, fbio, filling, parameters as p, taskerror, types
from collections import defaultdict


RD_TOLERANCE = 0.01

class RegionManager:
    # Reference contours
    ref_cs: bpmodel.ContourStack
    # Reference contours expanded by their regions in different slices
    expanded_cs: bpmodel.ContourStack
    # Total number of regions (highest contour number + 1)
    num_regions: int
    # Region indices (simple list from 0..num_regions)
    region_indices: np.ndarray
    # Region orders
    region_orders: np.ndarray
    # Region areas
    region_areas: np.ndarray

    def __init__(self, slice_index: int, part_info: types.PartInstanceInfo, cs: bpmodel.ContourStack, pctx: types.ProcessingContext):
        inflate_value = pctx.job.platform.regionDetection_inflate
        if inflate_value > 0.0:
            # Inflate the ref cs a tad to avoid failures with region detection
            # This avoids rounding or precision errors from failing to find an outer contour
            # This fix is required in case of a negative beam compensation (or zero).
            # We might want to extend this logic and link the beam compensation to inflate_value somehow.
            ref_cs = bpslicing.offset(cs, -inflate_value).contour_stack
        else:
            ref_cs = cs

        # Use the fixed ref cs for later region detections
        self.ref_cs = ref_cs

        rd = bpslicing.enclosing_outer_contours(cs, ref_cs, tolerance=RD_TOLERANCE)

        # Region detection fails if uint64(-1) value appears
        # It is unclear how to proceed when this happens so halt the processing
        if int(max(rd.outer_contours, default=-1)) + 1 == 0x10000000000000000:
            try:
                # Write the problematic geometry to output for later analysis
                file_name = f"enclosing_outer_contours.slice{slice_index}.part{part_info.index}.npz"
                exporting.savez(cs, os.path.join(pctx.logs_dir, file_name))
            except Exception:
                raise ValueError("Enclosing outer contours failed to detect outer contours")
            raise ValueError("Enclosing outer contours failed to detect outer contours, see logs dir for sample contour stack")

        # Because ref_cs can differ from cs, we need to be careful:
        # - We cannot predict the number of regions in __init__ exactly. E.g., some outer contours
        #   of ref_cs might only be 'required/used' for a future call to split_cs.
        # - Instead, as every outer contour of ref_cs in theory can become a region, we could use that
        #   number as a maximum. So, we count the number of (outer) contours in ref_cs and use that
        #   as a value for num_regions.
        
        #add contours which belong to same region together

        self.region_areas =  self.get_contour_based_on_areas(ref_cs, slice_index)
        self.num_regions = self.get_num_regions(ref_cs, slice_index)
        self.region_indices = np.arange(self.num_regions, dtype=np.int32)
        self.expanded_cs = self.expand_cs(cs, rd.outer_contours)
        self.region_orders = compute_region_orders_cs(self.expanded_cs, pctx.gasflow_angle)
        

    def get_num_regions(self,cs : bpmodel.ContourStack, slice_index) -> int:
        ref_num_regions = 0
        diags = Contour.diagnostics(cs.points, cs.contours)

        
        for index, area in enumerate(diags.areas):
            if area >0.0:
                ref_num_regions +=1
        return len(cs.contours)
    
    def get_contour_based_on_areas(self,cs : bpmodel.ContourStack, slice_index) -> np.ndarray: 
        diags = Contour.diagnostics(cs.points, cs.contours)
        groups = np.full(len(cs.contours), -1, dtype = np.int32)
        region_areas = []
        all_potential_regions = []
        r_index = 0

        if (slice_index == 50 and True): 
            scene = render.Scene()    
            _ = render.add_contours(scene, cs.points, cs.contours, cs.slices, cs.heights, color=(0.5, 0.0, 0.8), arrow_head_size=3)
            render.to_window(scene)
        
    #get all outer loops which will be new regions
        for index, area in enumerate(diags.areas):
            if area > 0.0:
                all_potential_regions.append(Region(diags.bounds[index][0], diags.bounds[index][2],diags.bounds[index][1], diags.bounds[index][3], diags.areas[index], index, r_index))
                groups[index] = r_index
                region_areas.append(area)
                r_index += 1
                
        all_potential_regions = sorted(all_potential_regions, key=lambda x:x.area )
        
    #get inner loops which will be tested against smallest outer loops first
        for index, area in enumerate(diags.areas):
            if area <0.0:
                found = False
                for reg in all_potential_regions:
                    if (reg.area >0):
                        if (diags.bounds[index][0] >=reg.x1 and diags.bounds[index][2] <=reg.x2 and diags.bounds[index][1] >=reg.y1 and diags.bounds[index][3] <=reg.y2):
                            all_potential_regions.append(Region(diags.bounds[index][0], diags.bounds[index][2],diags.bounds[index][1], diags.bounds[index][3], diags.areas[index],index, reg.region_num ))
                            groups[index] = reg.region_num
                            region_areas[reg.region_num] += area
                            found = True
                    if found:
                        break
        
        #self.region_areas = np.array(region_areas)
        #self.num_regions = len(self.region_areas)
        return np.array(region_areas)
    
    def expand_cs(self, cs: bpmodel.ContourStack, contour_regions: np.ndarray) -> bpmodel.ContourStack:
        assert len(cs.heights) == 1
        assert len(cs.contours) == len(contour_regions)

        expand = bpslicing.expand_stack(cs, contour_regions)
        excs = expand.contour_stack
        slices = np.zeros((self.num_regions, 2), dtype=np.uint64)
        heights = np.full(self.num_regions, cs.heights[0], dtype=np.float64)

        for expand_index, region_index in enumerate(expand.groups):
            slices[region_index] = excs.slices[expand_index]

        return bpmodel.ContourStack(excs.points, excs.contours, excs.attributes, slices, heights, excs.name, excs.reference)

    def split_cs(self, cs: bpmodel.ContourStack) -> bpmodel.ContourStack:
        assert len(cs.slices) == 1

        rd = bpslicing.enclosing_outer_contours(cs, self.ref_cs, tolerance=RD_TOLERANCE)
        return self.expand_cs(cs, rd.outer_contours)

    def collapse_vs(self, vs: bpmodel.VectorStack) -> bpmodel.VectorStack:
        # Slice processing always deals with a single slice
        # So collapse the whole stack to a single slice
        return bpfilling.collapse_stack(vs, [0] * len(vs.slices)).vector_stack



class Region:
    x1 : float
    x2: float
    y1: float
    y2: float
    area : float
    region_num: int
    contour_index : int

    def __init__(self, x_1, x_2, y_1, y_2, area_r, c_index, group_no):
        self.x1 = x_1
        self.x2 = x_2
        self.y1 = y_1
        self.y2 = y_2
        self.area = area_r
        self.contour_index = c_index
        self.region_num = group_no

# Compute region orders on a vector stack
# This should be called on the expanded stack where each slice represents a region
# Returns a region order per slice (aka per region)

def compute_region_orders_vs(stack: bpmodel.VectorStack, gasflow_angle: float) -> np.ndarray:
    region_orders = np.empty(len(stack.slices), dtype=np.float64)
    for region_index, slice in enumerate(stack.slices):
        min_x, min_y, max_x, max_y = math.inf, math.inf, -math.inf, -math.inf

        for block in stack.blocks[slice[0]:slice[1]]:
            # Skip the block if it contains no vectors
            if block[0] == block[1]:
                continue
            vectors = stack.vectors[block[0]:block[1]]
            vmins = np.amin(vectors, 0)
            vmaxs = np.amax(vectors, 0)
            min_x = min(min_x, vmins[0], vmins[2])
            min_y = min(min_y, vmins[1], vmins[3])
            max_x = max(max_x, vmaxs[0], vmaxs[2])
            max_y = max(max_y, vmaxs[1], vmaxs[3])

        if math.isfinite(min_x):
            center = 0.5 * (min_x + max_x), 0.5 * (min_y + max_y)
            region_order = compute_region_order_point(center, gasflow_angle)
        else:
            # Defensive programming: special handling for slices with no vectors. Is this necessary?
            region_order = 0.0

        region_orders[region_index] = region_order
    return region_orders

def compute_region_orders_cs(stack: bpmodel.ContourStack, gasflow_angle: float) -> np.ndarray:
    region_orders = np.empty(len(stack.slices), dtype=np.float64)
    for region_index, slice in enumerate(stack.slices):
        min_x, min_y, max_x, max_y = math.inf, math.inf, -math.inf, -math.inf

        for contour in stack.contours[slice[0]:slice[1]]:
            # Skip the block if it contains no vectors
            if contour[0] == contour[1]:
                continue
            points = stack.points[contour[0]:contour[1]]
            vmins = np.amin(points, 0)
            vmaxs = np.amax(points, 0)
            min_x = min(min_x, vmins[0])
            min_y = min(min_y, vmins[1])
            max_x = max(max_x, vmaxs[0])
            max_y = max(max_y, vmaxs[1])

        if math.isfinite(min_x):
            center = 0.5 * (min_x + max_x), 0.5 * (min_y + max_y)
            region_order = compute_region_order_point(center, gasflow_angle)
        else:
            # Defensive programming: special handling for slices with no vectors. Is this necessary?
            region_order = 0.0

        region_orders[region_index] = region_order
    return region_orders

def compute_region_order_point(point: typing.Tuple[float, float], gasFlow_angle: float) -> float:
    # Calculate distance from (0, 0) to a point projected on the line in the gas flow direction going through (0, 0).
    point_angle = math.atan2(point[1], point[0])
    delta_angle = point_angle - (math.pi * gasFlow_angle / 180)
    def sqr(x): return x * x
    return math.cos(delta_angle) * math.sqrt(sqr(point[0]) + sqr(point[1]))



# Assign singular metadata to all blocks in the vector stack
# Additional per region metadata is created
def set_metadata(
    vs: bpmodel.VectorStack,
    *,
    flags: int,
    part_info: types.PartInstanceInfo,
    scanning: p.LmScanning,
    vector_type: p.LmVectorTypeOrderType,
    region_indices: np.ndarray,
    region_orders: np.ndarray,
    pctx: types.ProcessingContext,
) -> bpmodel.VectorStack:

    # Create a metadata instance for each region
    num_regions = len(vs.slices)

    # Create the attributes mapping
    attributes = np.zeros(len(vs.blocks))
    for region_index, slice in enumerate(vs.slices):
        attributes[slice[0]:slice[1]] = region_index

    vs = vs.set_metadata_item('part_index', [part_info.index] * num_regions)
    vs = vs.set_metadata_item('flags', [flags] * num_regions)

    # Each region is on its own separate slice
    assert len(region_indices) == num_regions
    assert len(region_orders) == num_regions
    vs = vs.set_metadata_item('region_index', region_indices)
    vs = vs.set_metadata_item('region_order', region_orders)

    vector_type_order = pctx.vector_type_lookup[vector_type]
    vs = vs.set_metadata_item('vector_type_order', [vector_type_order] * num_regions)

    vs = vs.set_metadata_item('scan_speed', [scanning.scan_speed] * num_regions)
    vs = vs.set_metadata_item('scan_diameter', [scanning.scan_diameter] * num_regions)
    vs = vs.set_metadata_item('scan_power', [scanning.scan_power] * num_regions)

    return vs.set_attributes(attributes)


# Add multiple metadata to all blocks in the vector stack
# Additional per region metadata is created
def set_metadatas(
    vs: bpmodel.VectorStack,
    *,
    n_metadata: int,
    attrs: typing.List[int],
    flags: typing.List[int],
    part_info: types.PartInstanceInfo,
    scanning: typing.List[p.LmScanning],
    vector_type: typing.List[p.LmVectorTypeOrderType],
    region_indices: np.ndarray,
    region_orders: np.ndarray,
    pctx: types.ProcessingContext,
) -> bpmodel.VectorStack:

    assert len(flags) == n_metadata
    assert len(scanning) == n_metadata
    assert len(vector_type) == n_metadata
    assert len(attrs) == len(vs.blocks)

    # Create a metadata instance for each region
    num_regions = len(vs.slices)

    # Create the attributes mapping
    attributes = np.zeros(len(vs.blocks), dtype=np.uint64)
    for region_index, slice in enumerate(vs.slices):
        attributes[slice[0]:slice[1]] = region_index * n_metadata
    np.add(attributes, np.array(attrs, dtype=np.uint64), out=attributes)

    vs = vs.set_metadata_item('part_index', [part_info.index] * (n_metadata * num_regions))
    vs = vs.set_metadata_item('flags', flags * num_regions)

    # Each region is on its own separate slice
    assert len(region_indices) == num_regions
    assert len(region_orders) == num_regions
    vs = vs.set_metadata_item('region_index', np.repeat(region_indices, n_metadata))
    vs = vs.set_metadata_item('region_order', np.repeat(region_orders, n_metadata))

    vector_type_order = [pctx.vector_type_lookup[vt] for vt in vector_type]
    vs = vs.set_metadata_item('vector_type_order', vector_type_order * num_regions)

    vs = vs.set_metadata_item('scan_speed', [s.scan_speed for s in scanning] * num_regions)
    vs = vs.set_metadata_item('scan_diameter', [s.scan_diameter for s in scanning] * num_regions)
    vs = vs.set_metadata_item('scan_power', [s.scan_power for s in scanning] * num_regions)

    return vs.set_attributes(attributes)


def process_slice_part_border(
    output: typing.List[bpmodel.VectorStack],
    slice_index: int,
    slice_part: types.SlicePart,
    rm: RegionManager,
    pctx: types.ProcessingContext,
) -> None:

    # Bail early if no work to do
    contours = slice_part.part_contours
    if len(contours.contours) <= 0:
        return

    part_info = slice_part.part_info
    strategy = pctx.part_strategy(part_info.entity)

    # Expand regions into their own slice stack
    # Reuse computed result from region manager
    border_contours = rm.expanded_cs

    if strategy.border_startPointRelocation_type == p.LmStartPointRelocationType.NONE:
        start_point_relocation = "NONE"
    elif strategy.border_startPointRelocation_type == p.LmStartPointRelocationType.RANDOM:
        start_point_relocation = "RANDOM"
    else:
        raise NotImplementedError(f"The desired Start point relocation type strategy is not supported (yet)")

    # Generate borders
    border_offsets = [strategy.border_offset, *(bo.border_offset for bo in strategy.border_following)]
    border_results = toolpath.generate_borders(
        points=border_contours.points,
        contours=border_contours.contours,
        slices=border_contours.slices,
        border_offsets=border_offsets,
        #We set rounded offsets to True, and tolerance to 0.01, because those parameters are the defaults one for skin calculation, and they should be consistent.
        rounded=True,
        tolerance=0.01,
        # Default start point relocation is set to "RANDOM"
        start_point_relocation=start_point_relocation,
        # For every region, the seed for the random start point relocation will be determined by random_point_slice_indices[i].
        # slice_index will be used to the determine the seed for all regions at a same height, this behaviour is intended,
        # because we only require random start points over different heights.
        random_point_slice_indices=np.full(len(border_contours.slices), slice_index, dtype=np.uint64))
    
    border_vs = bpmodel.VectorStack(
        vectors=border_results.vectors,
        blocks=border_results.blocks,
        slices=border_results.slices,
        heights=border_contours.heights)

    if len(border_vs.blocks) <= 0:
        return

    scanning_map = strategy.scanning_map()

    # Assign metadata
    border_vs = set_metadatas(border_vs,
        n_metadata=2,
        attrs=[0 if bo == 0 else 1 for bo in border_results.border_order],
        flags=[types.FLAG_OUTER_BORDER, types.FLAG_FOLLOWING_BORDER],
        part_info=part_info,
        scanning=[
            scanning_map[p.LmScanningEntity.INSKIN_BORDER],
            scanning_map[p.LmScanningEntity.INSKIN_FOLLOWING_BORDER]],
        vector_type=[
            p.LmVectorTypeOrderType.INSKIN_BORDER,
            p.LmVectorTypeOrderType.INSKIN_FOLLOWING_BORDER],
        region_indices=rm.region_indices,
        region_orders=rm.region_orders,
        pctx=pctx)
    border_vs = rm.collapse_vs(border_vs)
    assert len(border_vs.slices) == 1

    output.append(border_vs)


def process_slice_part_skin(
    output: typing.List[bpmodel.VectorStack],
    slice_index: int,
    slice_part: types.SlicePart,
    skin: bpmodel.ContourStack,
    filling_entity: p.LmFillingEntity,
    scanning_entity: p.LmScanningEntity,
    rm: RegionManager,
    pctx: types.ProcessingContext,
) -> None:

    # Bail early if no work to do
    if len(skin.contours) <= 0:
        return

    part_info = slice_part.part_info
    strategy = pctx.part_strategy(part_info.entity)

    # Expand regions into their own slice stack
    skin_stack = rm.split_cs(skin)

    # Select parameters and metadata
    if filling_entity is p.LmFillingEntity.DOWNSKIN:
        p_filling = strategy.filling_downskin()
        flags = types.FLAG_HATCH | types.FLAG_DOWNSKIN
        vector_type = p.LmVectorTypeOrderType.DOWNSKIN_HATCHING
    elif filling_entity is p.LmFillingEntity.UPSKIN:
        p_filling = strategy.filling_upskin()
        flags = types.FLAG_HATCH | types.FLAG_UPSKIN
        vector_type = p.LmVectorTypeOrderType.UPSKIN_HATCHING
    elif filling_entity is p.LmFillingEntity.INSKIN:
        p_filling = strategy.filling_inskin()
        flags = types.FLAG_HATCH
        vector_type = p.LmVectorTypeOrderType.INSKIN_HATCHING
    else:
        raise ValueError(filling_entity)

    # Process the skin regions independently
    vs = filling.fill(skin_stack, slice_index, pctx, p_filling)
    if len(vs.blocks) <= 0:
        return

    p_scanning = strategy.scanning_map()[scanning_entity]

    # Assign metadata
    vs = set_metadata(vs,
        flags=flags,
        part_info=part_info,
        scanning=p_scanning,
        vector_type=vector_type,
        region_indices=rm.region_indices,
        region_orders=rm.region_orders,
        pctx=pctx)
    vs = rm.collapse_vs(vs)
    assert len(vs.slices) == 1

    output.append(vs)


def process_slice_part(
    output: typing.List[bpmodel.VectorStack],
    slice_index: int,
    slice_part: types.SlicePart,
    pctx: types.ProcessingContext,
) -> None:

    # Calculate region orders
    rm = RegionManager(slice_index, slice_part.part_info, slice_part.part_contours, pctx)

    process_slice_part_border(output, slice_index, slice_part, rm, pctx)
    process_slice_part_skin(output, slice_index, slice_part, slice_part.downskin,
        p.LmFillingEntity.DOWNSKIN, p.LmScanningEntity.DOWNSKIN_HATCHING, rm, pctx)
    process_slice_part_skin(output, slice_index, slice_part, slice_part.inskin,
        p.LmFillingEntity.INSKIN, p.LmScanningEntity.INSKIN_HATCHING, rm, pctx)
    process_slice_part_skin(output, slice_index, slice_part, slice_part.upskin,
        p.LmFillingEntity.UPSKIN, p.LmScanningEntity.UPSKIN_HATCHING, rm, pctx)


def process_slice_nss(
    output: typing.List[bpmodel.VectorStack],
    slice_index: int,
    slice_nss: types.SliceNSS,
    pctx: types.ProcessingContext,
) -> None:

    # Bail early if no work to do
    vs = slice_nss.nsss
    if len(vs.blocks) <= 0:
        return

    part_info = slice_nss.part_info
    strategy = pctx.part_strategy(part_info.entity)

    # We consider all non-solid support vectors of the same part as belonging to a single region.
    # As region_index we use the number of slice contours (this is always > other region indices).
    region_index = len(slice_nss.part_contours.contours) if slice_nss.part_contours else 0
    region_orders = compute_region_orders_vs(vs, pctx.gasflow_angle)

    # Assign metadata
    vs = set_metadata(vs,
        flags=types.FLAG_SUPPORT | types.FLAG_HATCH | types.FLAG_NON_SOLID,
        part_info=part_info,
        scanning=strategy.scanning_map()[p.LmScanningEntity.NON_SOLID_SUPPORT],
        vector_type=p.LmVectorTypeOrderType.NON_SOLID_SUPPORT,
        region_indices=np.array([region_index], dtype=np.int32),
        region_orders=region_orders,
        pctx=pctx)

    output.append(vs)


def process_slice_ss(
    output: typing.List[bpmodel.VectorStack],
    slice_index: int,
    slice_ss: types.SliceSS,
    pctx: types.ProcessingContext,
) -> None:

    part_info = slice_ss.part_info
    strategy = pctx.part_strategy(part_info.entity)
    scanning_map = strategy.scanning_map()

    # We consider all solid support vectors of the same part as belonging to a single region.
    # As region_index we use the number of slice contours (this is always > other region indices).
    region_index = len(slice_ss.part_contours.contours) if slice_ss.part_contours else 0
    region_orders = compute_region_orders_cs(slice_ss.sss, pctx.gasflow_angle)

    # Add solid support borders
    border_contours = bpslicing.offset(slice_ss.sss, strategy.supports_border_offset).contour_stack # Apply beam compensation
    if len(border_contours.contours) > 0:
        border_vectors = bpfilling.contour_stack_to_vector_stack(border_contours).vector_stack

        if len(border_vectors.blocks) > 0:
            # Assign metadata
            border_vectors = set_metadata(border_vectors,
                flags=types.FLAG_SUPPORT | types.FLAG_BORDER,
                part_info=part_info,
                scanning=scanning_map[p.LmScanningEntity.SOLID_SUPPORT_BORDER],
                vector_type=p.LmVectorTypeOrderType.SOLID_SUPPORT_BORDER,
                region_indices=np.array([region_index], dtype=np.int32),
                region_orders=region_orders,
                pctx=pctx)

            output.append(border_vectors)

    # Add solid support hatching
    border_contours = bpslicing.offset(slice_ss.sss, strategy.supports_fill_offset).contour_stack # Apply fill area offset
    if len(border_contours.contours) > 0:
        p_filling = p.LmFilling(
            fill_pattern=p.LmFillPattern.NO_PATTERN,
            fill_pattern_noPattern=p.LmFillPatternNoPattern.HATCH, # single hatch fill
            fill_offset=0.0, # not used by process_skin
            hatchFill_hatchDistance=strategy.supports_hatchFill_hatchDistance,
            hatchFill_sorting=p.LmNoPatternHatchSorting.OPTIMIZED,
            hatchFill_angle=strategy.supports_hatchFill_angle,
            hatchFill_incrementAngle=strategy.supports_hatchFill_incrementAngle,
            hatchFill_shift_enabled=True)
        vectors = filling.fill(border_contours, slice_index, pctx, p_filling)

        if len(vectors.blocks) > 0:
            # Assign metadata
            vectors = set_metadata(vectors,
                flags=types.FLAG_SUPPORT | types.FLAG_HATCH,
                part_info=part_info,
                scanning=scanning_map[p.LmScanningEntity.SOLID_SUPPORT_HATCHING],
                vector_type=p.LmVectorTypeOrderType.SOLID_SUPPORT_HATCHING,
                region_indices=np.array([region_index], dtype=np.int32),
                region_orders=region_orders,
                pctx=pctx)

            output.append(vectors)


def merge_vs(stacks: typing.List[bpmodel.VectorStack], tidy: bool = False) -> typing.Optional[bpmodel.VectorStack]:
    if len(stacks) > 0:
        merged = bpfilling.merge(len(stacks), stacks, require_shared_metadata=False).vector_stack
        if tidy:
            merged = bpfilling.vector_stack_tidy_metadata(merged).vector_stack
        return merged
    else:
        return None


# Unpacks the multiprocessing arguments
def process_slice_unpack(
    args: typing.Tuple[int, float, typing.List[types.Slice], types.ProcessingContext],
) -> typing.Tuple[typing.Union[bpmodel.VectorStack, taskerror.TaskError], typing.List[logging.LogRecord]]:

    logger.setup(args[3].job.platform.log_level)

    # In multiprocessing context we can't cleanly emit logging so capture all log records
    # We'll just return the logs as part of the multiprocessing task handler
    # The caller (SliceProcessor) can deal with calling the log handlers
    handler = logger.setup_capture_handler()
    try:
        vs = process_slice(*args)
        return (vs, handler.records)
    except Exception as exc:
        # We're having issues where unhandled exceptions hang multiprocessing
        # Try to avoid this by manually returning any exceptions and reraise them in the main executor
        # Also work around the fact that tracebacks cannot be pickled so stringify the backtrace here
        # Implements the suggested workaround from https://bugs.python.org/issue13831
        return (taskerror.TaskError(exc), handler.records)
    finally:
        logger.teardown()


@logger.track
def process_slice(slice_index: int, height: float, slices: typing.List[types.Slice], pctx: types.ProcessingContext) -> bpmodel.VectorStack:
    log = logging.getLogger()
    log.debug(f"##[startsection] Slice {slice_index} / {pctx.slice_count}")

    if(slice_index == 50):
        print("stop here")
    # Process all slices
    all_vs: typing.List[bpmodel.VectorStack] = []
    for part in slices:
        if type(part) is types.SlicePart:
            process_slice_part(all_vs, slice_index, part, pctx)
        elif type(part) is types.SliceNSS:
            process_slice_nss(all_vs, slice_index, part, pctx)
        elif type(part) is types.SliceSS:
            process_slice_ss(all_vs, slice_index, part, pctx)
        else:
            raise TypeError(type(part))

    merged_vs = merge_vs(all_vs, True)
    if merged_vs is None:
        # This empty vector stack is missing metadata keys...
        # You must check if the stack is 'empty' before accessing the metadata
        return bpmodel.VectorStack(slices=[[0, 0]], heights=[height])

    # Bail early if there are no vectors on this slice
    if len(merged_vs.slices) == 0 or len(merged_vs.blocks) == 0:
        return merged_vs
    assert len(merged_vs.slices) == 1

    # Figure out the sorting criteria
    platform = pctx.job.platform
    if platform.sort_buildOrderMode is p.LmBuildOrderMode.REGION:
        if platform.gasFlow_enable:
            sort_by = ['region_order', 'part_index', 'region_index', 'vector_type_order']
            sort_dir = np.array([1, 1, 1, 1], dtype=np.int32)
        else:
            sort_by = ['part_index', 'region_index', 'vector_type_order']
            sort_dir = np.array([1, 1, 1], dtype=np.int32)
    elif platform.sort_buildOrderMode is p.LmBuildOrderMode.PLATFORM:
        if platform.gasFlow_enable:
            sort_by = ['vector_type_order', 'region_order', 'part_index', 'region_index']
            sort_dir = np.array([1, 1, 1, 1], dtype=np.int32)
        else:
            sort_by = ['vector_type_order', 'part_index', 'region_index']
            sort_dir = np.array([1, 1, 1], dtype=np.int32)
    else:
        raise TypeError(platform.sort_buildOrderMode)

    # Sort the vector blocks
    sorted_vs = bpfilling.sort_blocks_by_metadata(merged_vs, keys=sort_by, directions=sort_dir).vector_stack

    # Parallel exporting
    if pctx.fb_output_dir is not None:
        fbio.append(pctx.fb_output_dir, slice_index, sorted_vs)

    log.debug("##[colorsection] white")
    return sorted_vs
