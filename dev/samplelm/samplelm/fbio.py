from __future__ import annotations

import enum, logging, json, os, typing
import flatbuffers, numpy as np

from bpparameter import machine_model
from bpsdk12 import bpmodel

from bpparameter import SliceDraft_v2
from . import logger, types

class BuildInstanceType(int, enum.Enum):
    value: int
    Part = 0
    SolidSupport = 1
    NonSolidSupport = 2

class ToolpathType(int, enum.Enum):
    value: int
    BORDER_OUTER = 0
    BORDER_FOLLOWING = 1
    HATCHING_UPSKIN_TOP = 2
    HATCHING_UPSKIN_REMAINING = 3
    HATCHING_INSKIN = 4
    HATCHING_DOWNSKIN_REMAINING = 5
    HATCHING_DOWNSKIN_BOTTOM = 6
    NON_SOLID_SUPPORT = 7
    SUPPORT_ADDITIONAL_BRIM = 8
    SUPPORT_ADDITIONAL_SKIRT = 9
    FIRST_LAYER = 10
    GHOST_JUMP = 11

class FlatBuffersIO:
    output_dir: str

    def __init__(self, output_dir: str):
        self.output_dir = output_dir

    def write_platform(self, platform: machine_model.MachineSpec):
        with open(os.path.join(self.output_dir, "Platform.json"), mode='w', encoding='utf-8') as fd:
            json.dump(platform.to_dto(), fd, indent=2, sort_keys=False, ensure_ascii=False)

    def write_vector_slices(self, slice_index: int, stack: bpmodel.VectorStack):
        # Metadata is not present on empty stacks...
        if len(stack.blocks) <= 0:
            return

        # Current code only supports writing exactly one slice
        assert len(stack.heights) == 1

        # Write Metadata
        meta_part_index = stack.get_metadata_item('part_index')
        meta_flags = stack.get_metadata_item('flags')
        with open(os.path.join(self.output_dir, f"AttributesForSlice{slice_index}.dat"), mode='w', encoding='utf-8') as fd:
            for attr in range(len(meta_part_index)):
                part_idx = meta_part_index[attr]

                flags = meta_flags[attr]
                is_outer_border = flags & types.FLAG_OUTER_BORDER != 0
                is_following_border = flags & types.FLAG_FOLLOWING_BORDER != 0
                # is_hatch = flgs & types.FLAG_HATCH != 0
                is_downskin = flags & types.FLAG_DOWNSKIN != 0
                is_upskin = flags & types.FLAG_UPSKIN != 0
                is_support = flags & types.FLAG_SUPPORT != 0
                is_non_solid = flags & types.FLAG_NON_SOLID != 0

                if is_support:
                    if is_non_solid:
                        bi_type = BuildInstanceType.NonSolidSupport
                        tp_type = ToolpathType.NON_SOLID_SUPPORT
                    else:
                        bi_type = BuildInstanceType.SolidSupport
                        if is_outer_border:
                            tp_type = ToolpathType.BORDER_OUTER
                        elif is_following_border:
                            tp_type = ToolpathType.BORDER_FOLLOWING
                        else:
                            tp_type = ToolpathType.HATCHING_INSKIN
                else:
                    bi_type = BuildInstanceType.Part

                    if is_outer_border:
                        tp_type = ToolpathType.BORDER_OUTER
                    elif is_following_border:
                        tp_type = ToolpathType.BORDER_FOLLOWING
                    else:
                        if is_downskin:
                            tp_type = ToolpathType.HATCHING_DOWNSKIN_BOTTOM
                        elif is_upskin:
                            tp_type = ToolpathType.HATCHING_UPSKIN_TOP
                        else: # elif is_hatch:
                            tp_type = ToolpathType.HATCHING_INSKIN

                fd.write(f"Id={attr};BuildInstanceType={bi_type};PartIndex={part_idx};ToolpathType={tp_type}\n")

        # Serialize geometry to flatbuffer
        vectors = stack.vectors
        blocks = stack.blocks
        attributes = stack.attributes
        height = stack.heights[0]
        bytes = _fb_write_vector_slice(vectors, blocks, attributes, height)

        # Write slice geometry
        with open(os.path.join(self.output_dir, f'Slice{slice_index}.fb'), mode='wb') as fd:
            fd.write(bytes)

    def write_build_info(self, kv: typing.Dict[str, str]):
        with open(os.path.join(self.output_dir, "Metadata.json"), mode='w', encoding='utf-8') as fd:
            json.dump({'buildInfo': [{'name': key, 'value': value} for key, value in kv.items()]}, fd, indent=2, sort_keys=False, ensure_ascii=False)

def _fb_write_vector_slice(vectors: np.ndarray, blocks: np.ndarray, attributes: np.ndarray, height: float) -> bytearray:
    fb_builder = flatbuffers.Builder()
    fb_vectorblock_collection = _fb_create_vectorblock_from_slice(fb_builder, vectors, blocks, attributes)
    fb_slice_flatblocks = _fb_create_flatvectors(fb_builder, np.array(fb_vectorblock_collection))
    fb_header = SliceDraft_v2.CreateHeader(fb_builder, height)
    SliceDraft_v2.SliceStart(fb_builder)
    SliceDraft_v2.SliceAddHeader(fb_builder, fb_header)
    SliceDraft_v2.SliceAddBlock(fb_builder, fb_slice_flatblocks)
    fb_builder.Finish(SliceDraft_v2.SliceEnd(fb_builder))
    return fb_builder.Output()

def _fb_create_flatvectors(fb_builder: flatbuffers.Builder, vectors: np.ndarray):
    fb_builder.StartVector(4, len(vectors), 4)
    for i in range(len(vectors)-1, -1, -1):
        fb_builder.PrependSOffsetTRelative(vectors[i])
    return fb_builder.EndVector()

def _fb_create_vectorblock_from_slice(fb_builder: flatbuffers.Builder, vectors: np.ndarray, blocks: np.ndarray, attributes: np.ndarray):
    fb_vectorblock_offsets = []
    for index in range(len(blocks)):
        block = blocks[index]
        attribute_id = attributes[index]
        vector_offset = _fb_create_vectorblock_offset(fb_builder, vectors[block[0]:block[1]])
        SliceDraft_v2.BlockStart(fb_builder)
        SliceDraft_v2.BlockAddVector(fb_builder, vector_offset)
        SliceDraft_v2.BlockAddHeader(fb_builder, SliceDraft_v2.CreateBlockHeader(fb_builder, 1.0, attribute_id))
        fb_vectorblock_offsets.append(SliceDraft_v2.BlockEnd(fb_builder))
    return fb_vectorblock_offsets

def _fb_create_vectorblock_offset(fb_builder: flatbuffers.Builder, vectors: np.ndarray):
    SliceDraft_v2.BlockStartVectorVector(fb_builder, len(vectors))
    for i in range(len(vectors)-1, -1, -1):
        vector = vectors[i]
        SliceDraft_v2.CreateSliceVector(fb_builder, vector[0], vector[1], vector[2], vector[3])
    return fb_builder.EndVector()


@logger.track
def initiate(fb_output_dir: typing.Optional[str], machine_spec: machine_model.MachineSpec):
    if fb_output_dir is not None:
        FlatBuffersIO(fb_output_dir).write_platform(machine_spec)

@logger.track
def append(fb_output_dir: typing.Optional[str], slice_index: int, vs: bpmodel.VectorStack):
    if fb_output_dir is not None:
        log = logging.getLogger()
        log.debug("##[colorsection] lightskyblue")
        FlatBuffersIO(fb_output_dir).write_vector_slices(slice_index, vs)

@logger.track
def seal(fb_output_dir: typing.Optional[str]):
    if fb_output_dir is not None:
        FlatBuffersIO(fb_output_dir).write_build_info({
            'Build time estimation': '00h 00m 00s',
            'Material consumption': '0.0',
        })
