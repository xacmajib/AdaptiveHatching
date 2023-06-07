from __future__ import annotations

import logging, typing
from collections import defaultdict

from bpsdk12 import bpmodel, bpslicing, bpfilling

from . import logger, types, utils


def take_vector_slice_i(stack: bpmodel.VectorStack, i: int) -> bpmodel.VectorStack:
    return bpfilling.match_heights(stack, [stack.heights[i]]).vector_stack


def take_contour_slice_i(stack: bpmodel.ContourStack, i: int) -> bpmodel.ContourStack:
    return bpslicing.match_heights(stack, [stack.heights[i]]).contour_stack


@logger.track
def transpose(zchunk: types.ZChunk, stacks: typing.List[types.SliceStack], pctx: types.ProcessingContext) -> typing.Dict[float, typing.List[types.Slice]]:
    """
    Calculate zones & transposes the list of contours stack to a dictionary with height as the key and a list of contour stacks that contain that height as a value.
    The result is sorted by increasing height.
    """

    log = logging.getLogger()
    log.info("##[startsection] Zoning")

    sources = defaultdict(list)
    part_contours_lookup = defaultdict(dict)
    total_nbytes = 0

    for index, slice_stack in enumerate(stacks):
        part_info = slice_stack.part_info
        strategy = pctx.part_strategy(part_info.entity)
        stack = slice_stack.stack
        nbytes = 0

        log.info(f"Processing {slice_stack.part_type} {index + 1}/{len(stacks)} guid={part_info.pi_guid} name={repr(part_info.pi_name)}")

        # --- Mesh of part ---
        if slice_stack.part_type is types.PartType.MESH:
            assert type(stack) is bpmodel.ContourStack
            log.info(f"zoning: Split skins {slice_stack.part_type} guid={part_info.pi_guid} name={repr(part_info.pi_name)}")
            zoning = strategy

            # Total offset for all borders
            border_offset = zoning.border_offset + sum(map(lambda bo: bo.border_offset, zoning.border_following), 0.0)

            zones = bpslicing.split_skins_borders_and_hatching(
                stack,
                number_of_downskin_layers=zoning.downskin_count if zoning.downskin_enabled else 0,
                number_of_upskin_layers=zoning.upskin_count if zoning.upskin_enabled else 0,
                downskin_tolerance=zoning.downskin_tolerance,
                upskin_tolerance=zoning.upskin_tolerance,
                downskin_overlap_into_inskin=zoning.downskin_overlap_transition_area,
                upskin_overlap_into_inskin=zoning.upskin_overlap_transition_area,
                downskin_offset_into_inskin=zoning.downskin_offset_transition_area,
                upskin_offset_into_inskin=zoning.upskin_offset_transition_area,
                enable_upskin_remelting=zoning.upskin_remelting,
                total_hatch_offset_downskin=border_offset + strategy.downskin_fill_offset,
                total_hatch_offset_inskin=border_offset + strategy.inskin_fill_offset,
                total_hatch_offset_upskin=border_offset + strategy.upskin_fill_offset)

            log.info(f"transpose: Transposing {slice_stack.part_type} guid={part_info.pi_guid} name={repr(part_info.pi_name)}")
            for slice_index in range(len(stack.slices)):
                height = stack.heights[slice_index]
                if height < slice_stack.z_min or height >= slice_stack.z_max:
                    continue

                part_contours = take_contour_slice_i(stack, slice_index)
                inskin = take_contour_slice_i(zones.inskin_hatch_area, slice_index)
                downskin = take_contour_slice_i(zones.downskin_hatch_area, slice_index)
                upskin = take_contour_slice_i(zones.upskin_hatch_area, slice_index)

                slice = types.SlicePart(part_info, part_contours, inskin, downskin, upskin)
                nbytes += slice.nbytes
                sources[height].append(slice)

                # Supports associate with a part want to know the contour slices
                # This lookup table allows the supports (which come later) to lookup their associated parts' contour slices
                nbytes += types._contour_stack_nbytes(part_contours)
                part_contours_lookup[height][part_info.index] = part_contours

        # --- Non-solid support structure mesh of part ---
        elif slice_stack.part_type is types.PartType.NSSS:
            assert type(stack) is bpmodel.VectorStack
            log.info(f"transpose: Transposing {slice_stack.part_type} guid={part_info.pi_guid} name={repr(part_info.pi_name)}")
            for slice_index in range(len(stack.slices)):
                height = stack.heights[slice_index]
                if height < slice_stack.z_min or height >= slice_stack.z_max:
                    continue

                nsss = take_vector_slice_i(stack, slice_index)
                part_contours = part_contours_lookup[height].get(part_info.index)
                slice = types.SliceNSS(part_info, part_contours, nsss)
                nbytes += slice.nbytes
                sources[height].append(slice)

        # --- Solid support structure mesh of part ---
        elif slice_stack.part_type is types.PartType.SSS:
            assert type(stack) is bpmodel.ContourStack
            log.info(f"transpose: Transposing {slice_stack.part_type} guid={part_info.pi_guid} name={repr(part_info.pi_name)}")
            for slice_index in range(len(stack.slices)):
                height = stack.heights[slice_index]
                if height < slice_stack.z_min or height >= slice_stack.z_max:
                    continue

                sss = take_contour_slice_i(stack, slice_index)
                part_contours = part_contours_lookup[height].get(part_info.index)
                slice = types.SliceSS(part_info, part_contours, sss)
                nbytes += slice.nbytes
                sources[height].append(slice)

        else:
            raise ValueError(slice_stack.part_type)

        log.info(f"transpose:    Resulting nbytes={utils.human_file_size(nbytes)}")
        total_nbytes += nbytes

    # Sort the sources by height
    log.info("transpose: Sorting sources by height...")
    sources_sorted = dict(sorted(sources.items()))

    log.info(f"Processing total nbytes={utils.human_file_size(total_nbytes)}")
    log.info("##[endsection]\n")

    return sources_sorted
