from __future__ import annotations

import numpy as np, os, typing

from bpsdkbase12 import job201
from bpsdk12 import bpmodel

from . import logger, models, parameters as p, types


def _convert_part_name_to_file_name(part_name: str) -> str:
    keepcharacters = ('.', '_')
    safe_part_name_for_output_file = "".join(
        c for c in part_name if c.isalnum() or c in keepcharacters).rstrip()
    return safe_part_name_for_output_file

@logger.track
def initiate(
    output_dir: str,
    pis: typing.List[types.PartInstanceInfo],
    heights: np.ndarray,
    job: p.LmJob) -> job201.Job201:

    base_name = "all"
    job_name = f'{base_name}.job'
    job_path = os.path.normpath(os.path.join(output_dir, job_name))

    if os.path.exists(job_path):
        os.remove(job_path)

    job_state = job201.Job201()

    part_names = [pi.pi_name for pi in pis]

    job201.save_to_job(
        job_state,
        file_path=job_path,
        part_names=part_names,
        format=job201.FileFormat.V21,
        slice_thickness=job.platform.slice_thickness,
        original_heights=heights,
        app_name=models.PIPELINE.name,
        app_version=models.PIPELINE.version)

    return job_state

@logger.track
def append(job_state: job201.Job201, vs: bpmodel.VectorStack):
    # Job writer does not like empty blocks
    if len(vs.blocks) <= 0:
        return

    flags = vs.get_metadata_item('flags')[vs.attributes]

    border_flags = np.where(
        flags & types.FLAG_BORDER != 0,
        job201.LoadFromJob22Flags.BORDER,
        job201.LoadFromJob22Flags.NONE).astype(np.int32)

    hatch_flags = np.where(
        flags & types.FLAG_HATCH != 0,
        job201.LoadFromJob22Flags.HATCHING,
        job201.LoadFromJob22Flags.NONE).astype(np.int32)

    blocked_path_flags = np.where(
        flags & types.FLAG_BLOCKED_PATH != 0,
        job201.LoadFromJob22Flags.BLOCKEDPATH,
        job201.LoadFromJob22Flags.NONE).astype(np.int32)

    upskin_flags = np.where(
        flags & types.FLAG_UPSKIN != 0,
        job201.LoadFromJob22Flags.UPFACING,
        job201.LoadFromJob22Flags.NONE).astype(np.int32)

    downskin_flags = np.where(
        flags & types.FLAG_DOWNSKIN != 0,
        job201.LoadFromJob22Flags.DOWNFACING,
        job201.LoadFromJob22Flags.NONE).astype(np.int32)

    support_flags = np.where(
        flags & types.FLAG_SUPPORT != 0,
        job201.LoadFromJob22Flags.SUPPORT,
        job201.LoadFromJob22Flags.NONE).astype(np.int32)

    job_flags = border_flags | hatch_flags | blocked_path_flags | upskin_flags | downskin_flags | support_flags

    part_indices = vs.get_metadata_item('part_index')[vs.attributes].astype(np.int64)
    scan_speeds = vs.get_metadata_item('scan_speed')[vs.attributes].astype(np.float64)
    scan_diameters = vs.get_metadata_item('scan_diameter')[vs.attributes].astype(np.float64)
    scan_powers = vs.get_metadata_item('scan_power')[vs.attributes].astype(np.float64)

    job201.save_layers2(
        job_state,
        vectors=vs.vectors,
        blocks=vs.blocks,
        slices=vs.slices,
        heights=vs.heights,
        parts=part_indices,
        flags=job_flags,
        scan_speeds=scan_speeds,
        laser_diameters=scan_diameters,
        laser_powers=scan_powers)

@logger.track
def seal(job_state: job201.Job201):
    job201.seal_job_file(job_state)
    job201.close_state(job_state)
