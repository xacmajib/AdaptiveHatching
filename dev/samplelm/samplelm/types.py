from __future__ import annotations
import enum, math, numpy as np, typing
from bpsdk12 import bpmodel
from . import parameters as p


# Shared context for all slice processing
# Precompute and cache anything shared
class ProcessingContext(typing.NamedTuple):
    output_dir: str
    logs_dir: str
    fb_output_dir: typing.Optional[str]
    job: p.LmJob
    gasflow_angle: float
    slice_count: int = 0

    # Cache certain parameters lookups
    vector_type_lookup: typing.Mapping[p.LmVectorTypeOrderType, int] = {}
    part_overrides: typing.Mapping[str, p.LmPartStrategy] = {}

    def part_strategy(self, entity: str) -> p.LmPartStrategy:
        return self.part_overrides.get(entity, self.job.part_default)

    def reload_job(self, job: p.LmJob):
        vector_type_lookup = {record.vector_type: order for order, record in enumerate(job.platform.sort_vectorTypeOrder)}
        part_overrides = {po.entity.lower(): po.part_strategy for po in job.part_overrides}
        return self._replace(
            job=job,
            vector_type_lookup=vector_type_lookup,
            part_overrides=part_overrides)

class PartInstanceInfo(typing.NamedTuple):
    index: int # Index in the list of PartInstanceInfos
    entity: str # Entity reference for assinging part strategy overrides
    platform_index: int # Platform index for use in matamxdb API calls
    pi_index: int # Part instance index for use in matamxdb API calls
    pi_name: str
    pi_guid: str
    unique_part_index: int # UniquePart index
    unique_part_guid: str # UniquePart guid
    transform: np.ndarray
    max_area: float = 0


class PartType(str, enum.Enum):
    value: str
    MESH = 'Mesh'
    NSSS = 'NonSolidSupport'
    SSS = 'SolidSupport'

class BuildMeshInstance(typing.NamedTuple):
    part_info: PartInstanceInfo
    part_type: PartType
    mesh: bpmodel.TriangleMesh

    @property
    def nbytes(self) -> int:
        mesh = self.mesh
        return mesh.triangles.nbytes + mesh.vertices.nbytes

BuildInstance = BuildMeshInstance
# BuildInstance = typing.Union[BuildMeshInstance]


def _contour_stack_nbytes(cs: bpmodel.ContourStack) -> int:
    return cs.points.nbytes + cs.contours.nbytes + cs.attributes.nbytes + cs.slices.nbytes + cs.heights.nbytes

def _vector_stack_nbytes(cs: bpmodel.VectorStack) -> int:
    return cs.vectors.nbytes + cs.blocks.nbytes + cs.attributes.nbytes + cs.slices.nbytes + cs.heights.nbytes


class Sliceable(typing.NamedTuple):
    build_instance: BuildInstance
    slice_heights: np.ndarray
    scan_heights: np.ndarray

    # The slice slice and scan heights may contain extra heights for padding
    # These heights are used to ensure up and downskin calculation aren't affected by zchunking
    # During processing, ignore any slices outside this z-range
    z_min: float = -math.inf # Inclusive
    z_max: float = math.inf # Exclusive

class ZChunk(typing.NamedTuple):
    # ZChunk index, for progress reporting
    index: int
    # Sliceables part of the zchunk
    sliceables: typing.List[Sliceable]


class SliceStack(typing.NamedTuple):
    part_info: PartInstanceInfo
    part_type: PartType
    stack: typing.Union[bpmodel.ContourStack, bpmodel.VectorStack]

    z_min: float # Inclusive
    z_max: float # Exclusive

    @property
    def nbytes(self) -> int:
        if type(self.stack) is bpmodel.ContourStack:
            return _contour_stack_nbytes(self.stack)
        elif type(self.stack) is bpmodel.VectorStack:
            return _vector_stack_nbytes(self.stack)
        else:
            raise ValueError(self.stack)


class SlicePart(typing.NamedTuple):
    part_info: PartInstanceInfo
    part_contours: bpmodel.ContourStack
    inskin: bpmodel.ContourStack
    downskin: bpmodel.ContourStack
    upskin: bpmodel.ContourStack
    @property
    def nbytes(self) -> int:
        return _contour_stack_nbytes(self.part_contours) + _contour_stack_nbytes(self.inskin) + _contour_stack_nbytes(self.downskin) + _contour_stack_nbytes(self.upskin)

class SliceNSS(typing.NamedTuple):
    part_info: PartInstanceInfo
    part_contours: typing.Optional[bpmodel.ContourStack]
    nsss: bpmodel.VectorStack

    @property
    def nbytes(self) -> int:
        return _vector_stack_nbytes(self.nsss)

class SliceSS(typing.NamedTuple):
    part_info: PartInstanceInfo
    part_contours: typing.Optional[bpmodel.ContourStack]
    sss: bpmodel.ContourStack

    @property
    def nbytes(self) -> int:
        return _contour_stack_nbytes(self.sss)

Slice = typing.Union[SlicePart, SliceNSS, SliceSS]


# Various flags for internal processing
FLAG_BLOCKED_PATH = (1 << 0)
FLAG_OUTER_BORDER = (1 << 1)
FLAG_FOLLOWING_BORDER = (1 << 2)
FLAG_BORDER = FLAG_OUTER_BORDER | FLAG_FOLLOWING_BORDER
FLAG_HATCH = (1 << 3)
FLAG_DOWNSKIN = (1 << 4)
FLAG_UPSKIN = (1 << 5)
FLAG_SUPPORT = (1 << 6)
FLAG_NON_SOLID = (1 << 7)
