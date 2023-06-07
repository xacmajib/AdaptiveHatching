import os, tempfile, sys
from datetime import datetime
import numpy as np, typing
from bpsdkbase12 import geometry, matamxdb, meshdesign, primitives, job201
from bpsdk12 import bpmodel, bpslicing
import bpparameter as bpp
import samplelm
import samplelm.parameters as p
import samplelm.models as models
import samplelm.processing as processing
import samplelm.slicing as slicing
import samplelm.types as types

_script_dir = os.path.dirname(os.path.abspath(__file__))
_test_data_dir = os.path.normpath(os.path.join(_script_dir, "..", "..", "test", "data"))


# Replace `TemporaryDirectory` with this type to save the test result
# This lets you quickly inspect the resulting files of a test
class KeepResultDirectory(object):
    test_name: str
    def __init__(self, test_name: str):
        self.test_name = test_name
    def __enter__(self) -> str:
        result_dir = os.path.normpath(os.path.join(_script_dir, "..", "..", "test", "result"))
        subdir = datetime.now().strftime('%Y%m%d_%H%M%S')
        subdir = f"{subdir}_{self.test_name}"
        output_dir = os.path.join(result_dir, subdir)
        os.mkdir(output_dir)
        return output_dir
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass


def test_generate_models():
    with tempfile.TemporaryDirectory() as tempdir:
        bpp.generate_models(tempdir,
            parameter_model=models.PARAMETER,
            ui_model=models.UI,
            pipeline_model=models.PIPELINE,
            migration_model=models.MIGRATION,
            machine_models=models.MACHINES)


def create_input_file(file: str) -> str:
    db = matamxdb.MatAMX()
    matamxdb.add_platform(db, container_origin=(0.0, 0.0, 0.0), container_dimensions=(250.0, 250.0, 150.0), container_shape='BOX', machine_name='Machine')
    torus = primitives.torus()
    pos = [
        [ 2.82842712, 0., 2.82842712, 32.6696 ],
        [ 0.        , 4., 0.        , 40.0019 ],
        [-2.82842712, 0., 2.82842712, 32.6696 ],
        [ 0.        , 0., 0.        ,  1.     ]]

    transformed, = geometry.transform(torus.vertices, pos)
    db.add_part_instance(transformed, torus.triangles, part_name="Torus")
    info = db.load_info()
    matamxdb.save_to_file(file, db)
    return info.part_instance_guids[0]



def test_can_process_torus():
    p_platform = p.LmPlatformStrategy(
        log_level=p.LogLevel.INFO,
        multiprocessing=False,
        slice_thickness=1.0)
    job = p.LmJob(platform=p_platform)
    with tempfile.TemporaryDirectory() as tempdir:
        input_file = os.path.join(tempdir, 'torus.matamx')
        create_input_file(input_file)
        samplelm.process(samplelm.Config(input_file, tempdir, tempdir, job, models.MACHINE_SPEC, quiet=True))



def test_can_find_part_override():
    p_platform = p.LmPlatformStrategy(
        log_level=p.LogLevel.INFO,
        multiprocessing=False,
        slice_thickness=2.1)
    p_part_strategy = p.LmPartStrategy()
    job = p.LmJob(platform=p_platform)
    with tempfile.TemporaryDirectory() as tempdir:
        input_file = os.path.join(tempdir, 'torus.matamx')
        part_guid = create_input_file(input_file)

        # Add a part strategy override with mixed case entity name
        part_guid = part_guid[:16].lower() + part_guid[16:].upper()
        job = job.add_part_override(part_guid, p_part_strategy)

        samplelm.process(samplelm.Config(input_file, tempdir, tempdir, job, models.MACHINE_SPEC, quiet=True))
        processing_log_output_file = os.path.join(tempdir, "processing.log")
        with open(processing_log_output_file, 'r') as processing_log_file:
            processing_log = processing_log_file.read()
            assert 'Uses part override' in processing_log



def test_process_nonsolid_supports_applies_point_reduction():
    p_platform = p.LmPlatformStrategy(
        log_level=p.LogLevel.INFO,
        multiprocessing=False,
        slice_thickness=1.0)
    job = p.LmJob(platform=p_platform)
    with tempfile.TemporaryDirectory() as tempdir:
        input_file = os.path.join(_test_data_dir, "Supports.MatAMX")
        samplelm.process(samplelm.Config(input_file, tempdir, tempdir, job, models.MACHINE_SPEC, quiet=True))
        output_file = os.path.join(tempdir, "all.job")
        job_file_size = os.path.getsize(output_file)
        # print(f"Size of job file is {job_file_size} bytes")
        # Witout point reduction (slice_triangle_mesh): 3 966 412 bytes
        # With point reduction (slice_triangle_mesh_to_toolpath): 2 641 895 bytes
        assert job_file_size < 2700000



def test_process_several_parts():
    box1_verts, box1_tris = primitives.box()
    box1_verts, = geometry.transform(box1_verts, [
        [1., 0., 0., 0.],
        [0., 1., 0., 0.],
        [0., 0., 1., 0.5],
        [0., 0., 0., 1.]])

    box2_verts, box2_tris = primitives.box()
    box2_verts, = geometry.transform(box2_verts, [
        [1., 0., 0., 0.],
        [0., 1., 0., 0.],
        [0., 0., 1., 2.5],
        [0., 0., 0., 1.]])

    with tempfile.TemporaryDirectory() as tempdir:
    # with KeepResultDirectory("several_parts") as tempdir:
        several_parts = os.path.join(tempdir, 'several_parts.matamx')

        db = matamxdb.MatAMX()
        db.add_platform(container_origin=(0.0, 0.0, 0.0), container_dimensions=(250.0, 250.0, 150.0), container_shape='BOX', machine_name='Machine')
        db.add_part_instance(vertices=box1_verts, triangles=box1_tris, part_name="Box1")
        db.add_part_instance(vertices=box2_verts, triangles=box2_tris, part_name="Box2")
        matamxdb.save_to_file(several_parts, db)

        p_platform = p.LmPlatformStrategy(
            log_level=p.LogLevel.INFO,
            multiprocessing=False,
            slice_thickness=0.1)
        job = p.LmJob(platform=p_platform)
        samplelm.process(samplelm.Config(several_parts, tempdir, tempdir, job, models.MACHINE_SPEC, quiet=True))

        job_state = job201.Job201()
        try:
            job_data = job_state.load_from_job(os.path.join(tempdir, "all.job"))
            expected_heights = [
                0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9,
                2.0, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9]
            assert(np.allclose(job_data.heights, expected_heights))

            layers = job_state.load_layers2()
            expected_slices = [
                [ 0,  2], [ 2,  4], [ 4,  6], [ 6,  8], [ 8, 10], [10, 12], [12, 14], [14, 16], [16, 18], [18, 20],
                [20, 22], [22, 24], [24, 26], [26, 28], [28, 30], [30, 32], [32, 34], [34, 36], [36, 38], [38, 40]]
            assert(np.allclose(layers.slices, expected_slices))
        finally:
            job_state.close_state()



def test_process_double_box():
    box1_verts, box1_tris = primitives.box()
    box1_verts, = geometry.transform(box1_verts, [
        [1., 0., 0., 0.],
        [0., 1., 0., 0.],
        [0., 0., 1., 0.5],
        [0., 0., 0., 1.]])

    box2_verts, box2_tris = primitives.box()
    box2_verts, = geometry.transform(box2_verts, [
        [1., 0., 0., 0.],
        [0., 1., 0., 0.],
        [0., 0., 1., 2.5],
        [0., 0., 0., 1.]])

    boxes_verts, boxes_tris, _ = meshdesign.merge_many(2, [box1_verts, box2_verts], [box1_tris, box2_tris])

    with tempfile.TemporaryDirectory() as tempdir:
    # with KeepResultDirectory("double_box") as tempdir:
        double_box = os.path.join(tempdir, 'double_box.matamx')

        db = matamxdb.MatAMX()
        db.add_platform(container_origin=(0.0, 0.0, 0.0), container_dimensions=(250.0, 250.0, 150.0), container_shape='BOX', machine_name='Machine')
        db.add_part_instance(vertices=boxes_verts, triangles=boxes_tris, part_name="Boxes")
        matamxdb.save_to_file(double_box, db)

        p_platform = p.LmPlatformStrategy(
            log_level=p.LogLevel.INFO,
            multiprocessing=False,
            slice_thickness=0.1)
        job = p.LmJob(platform=p_platform)
        samplelm.process(samplelm.Config(double_box, tempdir, tempdir, job, models.MACHINE_SPEC, quiet=True))

        job_state = job201.Job201()
        try:
            job_data = job_state.load_from_job(os.path.join(tempdir, "all.job"))
            expected_heights = [
                0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9,
                1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, # empty slices
                2.0, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9]
            assert(np.allclose(job_data.heights, expected_heights))

            # Note that empty layers aren't present in the slices...
            layers = job_state.load_layers2()
            expected_slices = [
                [ 0,  2], [ 2,  4], [ 4,  6], [ 6,  8], [ 8, 10], [10, 12], [12, 14], [14, 16], [16, 18], [18, 20],
                [20, 22], [22, 24], [24, 26], [26, 28], [28, 30], [30, 32], [32, 34], [34, 36], [36, 38], [38, 40]]
            assert(np.allclose(layers.slices, expected_slices))
        finally:
            job_state.close_state()


def test_region_sorting_multiple_parts():

    def csrect(x: float, y: float, w: float, h: float) -> bpmodel.ContourStack:
        return bpmodel.ContourStack(
            points=[[x, y], [x, y+h], [x+w, y+h], [x+w, y], [x, y]],
            contours=[[0, 5]],
            attributes=[0],
            slices=[[0, 1]],
            heights=[1.0])


    slices = []
    pi_transform = np.array([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]])
    offsets = [
        (0.0, 0.0),
        (-5.0, 0.0),
        (0.0, -5.0),
        (-5.0, -5.0),
    ]
    for i in range(4):
        part_info = types.PartInstanceInfo(
            index=i,
            entity="",
            platform_index=0,
            pi_index=i + 1,
            pi_name=f"pi_name{i}",
            pi_guid=f"pi_guid{i}",
            unique_part_index=0,
            unique_part_guid="unique_part_guid",
            transform=pi_transform)

        dx, dy = offsets[i]
        part_contours = csrect(1.0 + dx, 1.0 + dy, 3.0, 3.0)
        inskin = csrect(2.0 + dx, 2.0 + dy, 1.0, 1.0)
        downskin = csrect(1.5 + dx, 2.5 + dy, 1.0, 1.0)
        upskin = csrect(2.5 + dx, 1.5 + dy, 1.0, 1.0)

        slices.append(types.SlicePart(part_info, part_contours, inskin, downskin, upskin))

    job = p.LmJob()
    job1 = job._replace(platform=p.LmPlatformStrategy(sort_buildOrderMode=p.LmBuildOrderMode.REGION, gasFlow_enable=True))
    vector_type_lookup = {record.vector_type: order for order, record in enumerate(job1.platform.sort_vectorTypeOrder)}
    pctx = types.ProcessingContext("", "", None, job1, 0.0).reload_job(job1)
    vs = processing.process_slice(0, 1.0, slices, pctx)

    region_orders = vs.get_metadata_item('region_order')[vs.attributes]
    vector_type_order = vs.get_metadata_item('vector_type_order')[vs.attributes]

    assert np.allclose(region_orders, sorted(region_orders, key=lambda x: x))

    expected_unique_vector_types = [
        p.LmVectorTypeOrderType.INSKIN_BORDER,
        p.LmVectorTypeOrderType.DOWNSKIN_HATCHING,
        p.LmVectorTypeOrderType.INSKIN_HATCHING,
        p.LmVectorTypeOrderType.UPSKIN_HATCHING
    ]
    expected_unique_vector_type_orders = [vector_type_lookup[t] for t in expected_unique_vector_types]
    assert np.allclose(vector_type_order, sorted(expected_unique_vector_type_orders) * len(slices))


def test_region_sorting_single_part():

    # def save(vs, job, pis):
    #     # with tempfile.TemporaryDirectory() as tempdir:
    #     with KeepResultDirectory("test_sorting") as tempdir:
    #         print(f"tempdir: {tempdir}")
    #         job_state = job_io.initiate(tempdir, pis, vs.heights, job)
    #         job_io.append(job_state, vs),
    #         job_io.seal(job_state)

    def csrect(x: float, y: float, w: float, h: float) -> bpmodel.ContourStack:
        return bpmodel.ContourStack(
            points=[[x, y], [x, y+h], [x+w, y+h], [x+w, y], [x, y]],
            contours=[[0, 5]],
            attributes=[0],
            slices=[[0, 1]],
            heights=[1.0])


    slices = []
    pi_transform = np.array([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]])
    offsets = [
        (0.0, 0.0),
        (-5.0, 0.0),
        (0.0, -5.0),
        (-5.0, -5.0),
    ]

    part_info = types.PartInstanceInfo(
        index=0, # only one part, index 0
        entity="",
        platform_index=0,
        pi_index=1,
        pi_name=f"pi_name",
        pi_guid=f"pi_guid",
        unique_part_index=0,
        unique_part_guid="unique_part_guid",
        transform=pi_transform)

    part_contours = []
    inskin = []
    downskin = []
    upskin = []
    for i in range(4):
        dx, dy = offsets[i]
        part_contours.append(csrect(1.0 + dx, 1.0 + dy, 3.0, 3.0))
        inskin.append(csrect(2.0 + dx, 2.0 + dy, 1.0, 1.0))
        downskin.append(csrect(1.5 + dx, 2.5 + dy, 1.0, 1.0))
        upskin.append(csrect(2.5 + dx, 1.5 + dy, 1.0, 1.0))

    slices.append(types.SlicePart(
        part_info,
        bpslicing.merge(list_of_contour_stacks=part_contours).contour_stack,
        bpslicing.merge(list_of_contour_stacks=inskin).contour_stack,
        bpslicing.merge(list_of_contour_stacks=downskin).contour_stack,
        bpslicing.merge(list_of_contour_stacks=upskin).contour_stack))

    job = p.LmJob()
    job1 = job._replace(platform=p.LmPlatformStrategy(sort_buildOrderMode=p.LmBuildOrderMode.REGION, gasFlow_enable=True))
    pctx = types.ProcessingContext("", "", None, job1, 0.0).reload_job(job1)
    vs = processing.process_slice(0, 1.0, slices, pctx)

    # part_infos = [s.part_info for s in slices]
    # save(vs, job1, part_infos)

    region_orders = vs.get_metadata_item('region_order')[vs.attributes]
    vector_type_order = vs.get_metadata_item('vector_type_order')[vs.attributes]

    assert np.allclose(region_orders, sorted(region_orders, key=lambda x: x))

    expected_unique_vector_types = [
        p.LmVectorTypeOrderType.INSKIN_BORDER,
        p.LmVectorTypeOrderType.DOWNSKIN_HATCHING,
        p.LmVectorTypeOrderType.INSKIN_HATCHING,
        p.LmVectorTypeOrderType.UPSKIN_HATCHING
    ]
    expected_unique_vector_type_orders = [pctx.vector_type_lookup[t] for t in expected_unique_vector_types]
    assert np.allclose(vector_type_order, sorted(expected_unique_vector_type_orders) * 4)


def test_platform_sorting():

    def csrect(x: float, y: float, w: float, h: float) -> bpmodel.ContourStack:
        return bpmodel.ContourStack(
            points=[[x, y], [x, y+h], [x+w, y+h], [x+w, y], [x, y]],
            contours=[[0, 5]],
            attributes=[0],
            slices=[[0, 1]],
            heights=[1.0])

    slices = []
    pi_transform = np.array([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]])
    offsets = [
        (0.0, 0.0),
        (-5.0, 0.0),
        (0.0, -5.0),
        (-5.0, -5.0),
    ]
    for i in range(4):
        part_info = types.PartInstanceInfo(
            index=i,
            entity="",
            platform_index=0,
            pi_index=i + 1,
            pi_name=f"pi_name{i}",
            pi_guid=f"pi_guid{i}",
            unique_part_index=0,
            unique_part_guid="unique_part_guid",
            transform=pi_transform)

        dx, dy = offsets[i]
        part_contours = csrect(1.0 + dx, 1.0 + dy, 3.0, 3.0)
        inskin = csrect(2.0 + dx, 2.0 + dy, 1.0, 1.0)
        downskin = csrect(1.5 + dx, 2.5 + dy, 1.0, 1.0)
        upskin = csrect(2.5 + dx, 1.5 + dy, 1.0, 1.0)

        slices.append(types.SlicePart(part_info, part_contours, inskin, downskin, upskin))

    job = p.LmJob()
    # job2 = job._replace(platform=p.LmPlatformStrategy(sort_buildOrderMode=p.LmBuildOrderMode.REGION, gasFlow_enable=False))
    job3 = job._replace(platform=p.LmPlatformStrategy(sort_buildOrderMode=p.LmBuildOrderMode.PLATFORM, gasFlow_enable=True))
    # job4 = job._replace(platform=p.LmPlatformStrategy(sort_buildOrderMode=p.LmBuildOrderMode.PLATFORM, gasFlow_enable=False))

    pctx = types.ProcessingContext("", "", None, job3, 0.0).reload_job(job3)
    vs = processing.process_slice(0, 1.0, slices, pctx)

    vector_type_order = vs.get_metadata_item('vector_type_order')[vs.attributes]

    assert np.allclose(vector_type_order, sorted(vector_type_order))


def test_process_all_support_types_except_composed_parts():
    p_platform = p.LmPlatformStrategy(
        log_level=p.LogLevel.INFO,
        multiprocessing=False,
        slice_thickness=0.5)
    job = p.LmJob(platform=p_platform)
    with tempfile.TemporaryDirectory() as tempdir:
    # with KeepResultDirectory("all_support_types_except_composed_parts") as tempdir:
        input_file = os.path.join(_test_data_dir, "AllSupportTypesTestFile_without_ComposedParts.matamx")
        samplelm.process(samplelm.Config(input_file, tempdir, tempdir, job, models.MACHINE_SPEC))
        processing_log_output_file = os.path.join(tempdir, "processing.log")
        assert os.path.exists(processing_log_output_file)
        with open(processing_log_output_file, 'r') as processing_log_file:
            processing_log = processing_log_file.read()
            assert "name='StandaloneSolidSupportforBox', part_type=SolidSupport" in processing_log
            assert "name='StandaloneNonSolidSupportforBox', part_type=NonSolidSupport" in processing_log
            assert "name='StandaloneSolidSupportforBoxWithBoth', part_type=SolidSupport" in processing_log
            assert "name='StandaloneNonSolidSupportforBoxWithBoth', part_type=NonSolidSupport" in processing_log
            assert "name='StandaloneNonSolidHybridSupportforBox', part_type=NonSolidSupport" in processing_log
            assert "name='StandaloneSolidHybridSupportforBox', part_type=SolidSupport" in processing_log


def test_unique_scan_heights():
    bi: typing.Any = None # Dummy
    sl = [
        types.Sliceable(bi,
            np.array([1.0, 2.0, 3.0, 4.0]),
            np.array([1.5, 2.5, 3.5, 4.5]),
            z_min=2.5, z_max=4.5),
        types.Sliceable(bi,
            np.array([5.0, 6.0, 7.0]),
            np.array([5.5, 6.5, 7.5]))
    ]
    # Sliceables with z_min and z_max should not include heights outside this range
    heights = slicing.unique_scan_heights(sl)
    assert np.allclose(heights, [2.5, 3.5, 5.5, 6.5, 7.5])

def test_flat_buffers_enabled():
    p_platform = p.LmPlatformStrategy(
        log_level=p.LogLevel.INFO,
        multiprocessing=False,
        slice_thickness=40.0,
        flat_buffers_enable=True)
    job = p.LmJob(platform=p_platform)
    with tempfile.TemporaryDirectory() as tempdir:
        input_file = os.path.join(tempdir, 'torus.matamx')
        create_input_file(input_file)
        samplelm.process(samplelm.Config(input_file, tempdir, tempdir, job, models.MACHINE_SPEC, quiet=True,fb_output_dir=tempdir))
        flat_buffers_file = os.path.join(tempdir,"Slice0.fb")
        assert os.path.exists(flat_buffers_file)

def test_flat_buffers_disabled():
    p_platform = p.LmPlatformStrategy(
        log_level=p.LogLevel.INFO,
        multiprocessing=False,
        slice_thickness=40.0,
        flat_buffers_enable=False)
    job = p.LmJob(platform=p_platform)
    with tempfile.TemporaryDirectory() as tempdir:
        input_file = os.path.join(tempdir, 'torus.matamx')
        create_input_file(input_file)
        samplelm.process(samplelm.Config(input_file, tempdir, tempdir, job, models.MACHINE_SPEC, quiet=True, fb_output_dir=tempdir))
        processing_log_output_file = os.path.join(tempdir, "processing.log")
        assert os.path.exists(processing_log_output_file)
        assert not os.path.exists(os.path.join(tempdir,"Slice0.fb"))
        assert not os.path.exists(os.path.join(tempdir,"Platform.json"))
        assert not os.path.exists(os.path.join(tempdir,"Metadata.json"))
        assert not os.path.exists(os.path.join(tempdir,"AttributesForSlice0.dat"))

def test_random_start_point_relocation():
    p_platform = p.LmPlatformStrategy(
        log_level=p.LogLevel.INFO,
        multiprocessing=False,
        slice_thickness=10.0)
    p_part = p.LmPartStrategy(
        border_offset=0,
        upskin_enabled=False,
        downskin_enabled=False)
    # Expected default parameter for start point relocation :
    # border_startPointRelocation_type=p.LmStartPointRelocationType.RANDOM
    job = p.LmJob(platform=p_platform, part_default=p_part)
    with tempfile.TemporaryDirectory() as tempdir:
        input_file = os.path.join(_test_data_dir, "Box_and_solidsupport.matamx")
        samplelm.process(samplelm.Config(input_file, tempdir, tempdir, job, models.MACHINE_SPEC))
        job_state = job201.Job201()
        try:
            job_state.load_from_job(os.path.join(tempdir, "all.job"))

            layers = job_state.load_layers2()

            points_layer_1 = layers.vectors[layers.blocks[layers.slices[5,0],0]]

            is_win = sys.platform.startswith('win')
            if is_win:
                expected_points_layer_1 = [60.0, 60.0, 60.0, 10.0]
            else:
                expected_points_layer_1 = [10.0, 60.0, 60.0, 60.0]
            #Check starting point for layer 1
            assert(np.allclose(points_layer_1, expected_points_layer_1,0.01))
        finally:
            job_state.close_state()

def test_generate_preview():
    p_platform = p.LmPlatformStrategy(
        log_level=p.LogLevel.INFO,
        multiprocessing=False,
        slice_thickness=500.0,
        platform_preview_enable=True)
    job = p.LmJob(platform=p_platform)
    with tempfile.TemporaryDirectory() as tempdir:
        input_file = os.path.join(tempdir, 'torus.matamx')
        create_input_file(input_file)
        samplelm.process(samplelm.Config(input_file, tempdir, tempdir, job, models.MACHINE_SPEC))
        expected_preview_file = os.path.join(tempdir, "Platform.png")
        assert os.path.exists(expected_preview_file)
        