from __future__ import annotations

import json
import numpy as np, logging, os, typing

from bpsdkbase12 import matamxdb, render, importexport
from bpsdk12 import bpmodel

from . import usererror as e, logger, utils, types


def parts_info(db: matamxdb.MatAMX, platform_index: int, pctx: types.ProcessingContext) -> typing.List[types.PartInstanceInfo]:
    """
    Loads information about the part instances from the specified platform.
    """

    log = logging.getLogger()
    info = matamxdb.load_info(db)

    # Create UniquePart guid mapping to UniquePart indices
    number_of_unique_parts: int = info.number_of_unique_parts
    unique_part_guids: typing.Mapping[int, str] = info.unique_part_global_guids
    ups: typing.Dict[str, int] = dict()
    for up_index in range(0, number_of_unique_parts):
        up_guid = unique_part_guids[up_index]
        ups[up_guid] = up_index

    number_of_part_instances: int = info.number_of_part_instances
    part_instance_guids: typing.Mapping[int, str] = info.part_instance_global_guids
    part_instance_names: typing.Mapping[int, str] = info.part_instance_names
    part_instance_platform_indices: typing.Mapping[int, int] = info.part_instance_platform_indices
    part_instance_unique_part_guids: typing.Mapping[int, str] = info.part_instance_unique_part_global_guids
    part_instance_positions: np.ndarray = info.part_instance_positions

    log.info(f"parts_info: Found {number_of_unique_parts} unique parts!")
    log.info(f"parts_info: Found {number_of_part_instances} part instances!")

    pis = list()
    index = 0
    for pi_index in range(0, number_of_part_instances):
        pi_platform_index = part_instance_platform_indices[pi_index]
        pi_guid = part_instance_guids[pi_index]
        pi_name = part_instance_names[pi_index]
        log.info(f"parts_info: index={pi_index} platform={pi_platform_index} guid={pi_guid} name={repr(pi_name)}")

        # Info contains parts on all platforms
        # Filter part instances from the active platform
        if pi_platform_index != platform_index:
            log.info(f"parts_info:   Ignored, not on active platform!")
            continue

        # Lookup UniquePart for this PartInstance
        # It is possible that the UniquePart is in another MatAMX file
        # This is not supported and such PartInstances are skipped
        # TODO: Raise an exception instead?
        pi_unique_guid = part_instance_unique_part_guids[pi_index]
        pi_unique_index = ups.get(pi_unique_guid)
        if pi_unique_index is None:
            log.info(f"parts_info:   unique_guid={pi_unique_guid}")
            log.info(f"parts_info:   Ignored, unique part not available!")
            continue

        # Matamxdb returns uppercased guids, part strategy overrides use lower case guids
        # Just use lower case guids everywhere and don't think too much about it
        entity = pi_guid.lower()
        log.info(f"parts_info:   {'Uses default strategy' if entity not in pctx.part_overrides else 'Uses part override'}.")

        pi_transform = part_instance_positions[pi_index]
        pis.append(types.PartInstanceInfo(index, entity, platform_index, pi_index, pi_name, pi_guid, pi_unique_index, pi_unique_guid, pi_transform))
        index += 1

    return pis


def build(db: matamxdb.MatAMX, pis: typing.List[types.PartInstanceInfo]) -> typing.List[types.BuildInstance]:
    """
    Loads the geometries for every part instance from the database.
    Note that a single part instance may create multiple build instances.
    """

    log = logging.getLogger()
    bis: typing.List[types.BuildInstance] = list()

    for pi in pis:
        log.info(f"build: PI guid={pi.pi_guid} name={repr(pi.pi_name)}")
        lpi = matamxdb.load_part_instance(db, pi.platform_index, pi.pi_index)
        if lpi.is_support:
            if lpi.shape_properties.supposed_solid:
                part_type = types.PartType.SSS
            else:
                part_type = types.PartType.NSSS
        else:
            part_type = types.PartType.MESH
        log.info(f"build:      name={repr(pi.pi_name)}, part_type={part_type.value}")

        # Load the part mesh
        if len(lpi.graphs.names) > 0:
            raise e.UserError.invalid_matamx_lattices_not_supported(repr(pi.pi_name))
        if len(lpi.textures.names) > 0:
            raise e.UserError.invalid_matamx_textures_not_supported(repr(pi.pi_name))
        if lpi.component_properties and len(lpi.component_properties) > 0:
            for property in json.loads(lpi.component_properties):
                if 'labels' in property and len(property['labels']) > 0:
                    raise e.UserError.invalid_matamx_labels_not_supported(repr(pi.pi_name))
                if 'children' in property and len(property['children']) > 0:
                    raise e.UserError.invalid_matamx_assembly_components_not_supported(repr(pi.pi_name))

        mesh = bpmodel.TriangleMesh(lpi.vertices, lpi.triangles, pi.pi_name, pi.pi_guid)
        log.info(f"build:   Loaded mesh: mesh.nbytes={utils.human_file_size(mesh.vertices.nbytes + mesh.triangles.nbytes)}")
        log.info(f"build:   Loaded mesh: len(mesh.vertices)={len(mesh.vertices)} len(mesh.triangles)={len(mesh.triangles)}")
        bis.append(types.BuildMeshInstance(pi, part_type, mesh))

        # Load the supports
        ls = matamxdb.load_supports(db, pi.platform_index, pi.pi_index,
            use_cached_meshes_for_parameteric_supports=True,
            validation_rule='INVALID_SURFACE_THROW')
        nsss = bpmodel.TriangleMesh(ls.vertices, ls.triangles[ls.has_solid_support == 0], name=pi.pi_name, reference=pi.pi_guid)
        sss = bpmodel.TriangleMesh(ls.vertices, ls.triangles[ls.has_solid_support == 1], name=pi.pi_name, reference=pi.pi_guid)
        if len(nsss.triangles) > 0:
            log.info(f"build:   Loaded nsss: mesh.nbytes={utils.human_file_size(nsss.vertices.nbytes + nsss.triangles.nbytes)}")
            log.info(f"build:   Loaded nsss: len(mesh.vertices)={len(nsss.vertices)} len(mesh.triangles)={len(nsss.triangles)}")
            bis.append(types.BuildMeshInstance(pi, types.PartType.NSSS, nsss))
        if len(sss.triangles) > 0:
            log.info(f"build:   Loaded sss: mesh.nbytes={utils.human_file_size(sss.vertices.nbytes + sss.triangles.nbytes)}")
            log.info(f"build:   Loaded sss: len(mesh.vertices)={len(sss.vertices)} len(mesh.triangles)={len(sss.triangles)}")
            bis.append(types.BuildMeshInstance(pi, types.PartType.SSS, sss))

    # Print the total memory usage of the build instances
    nbytes = sum(bi.nbytes for bi in bis)
    log.info(f"build: Total nbytes={utils.human_file_size(nbytes)}")

    return bis


@logger.track
def process(input_file: str, pctx: types.ProcessingContext) -> typing.Tuple[typing.List[types.PartInstanceInfo], typing.List[types.BuildInstance]]:
    """
    Loads the parts information and separately the geometries for each part from the input file. Optionally creates the platform preview.
    """

    log = logging.getLogger()
    log.info("##[startsection] Loading parts")
    log.info(f"Input file \"{os.path.abspath(input_file)}\"")
    db = matamxdb.MatAMX(input_file)
    pis = parts_info(db, 0, pctx)
    bis = build(db, pis)
    log.info("##[endsection]\n")
    if pctx.job.platform.platform_preview_enable:
        log.info("##[startsection] Generate platform preview")
        img_file = preview(bis, pctx.output_dir)
        log.info(f"Wrote platform preview \"{os.path.abspath(img_file)}\"")
        log.info("##[endsection]\n")
    return pis, bis


def preview(bis: typing.List[types.BuildInstance], output_dir: str) -> str:
    """
    Renders the build instances into a preview image saved in the output dir as Platform.png
    """
    scene = render.Scene(width=800, height=600, use_anti_aliasing=False)

    for bi in bis:
        if isinstance(bi, types.BuildMeshInstance):
            scene.add_mesh(bi.mesh.vertices, bi.mesh.triangles)

    image = scene.to_bitmap()

    file_path = os.path.join(output_dir, "Platform.png")
    importexport.save_to_png(file_path=file_path, image=image)

    return file_path
