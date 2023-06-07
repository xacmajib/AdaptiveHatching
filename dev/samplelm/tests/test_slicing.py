import numpy as np
import bpsdk12.bpmodel as bpmodel
import samplelm.slicing as slicing
import samplelm.parameters as p

# https://tfs.materialise.net/tfs/Software/MtlsAPI/_sprints?workitem=1045074
def test_point_reduction_does_not_create_degenerate_contours():
    # Three problem contours which form very small triangles
    ppoints = np.array([
        [ 3.4277, 38.3827], [ 3.426,  38.3893], [ 3.4287, 38.4206], [ 3.4277, 38.3827],
        [96.5694, 61.6303], [96.5706, 61.6258], [96.5687, 61.602 ], [96.5694, 61.6303],
        [96.574,  38.3893], [96.5723, 38.3827], [96.5713, 38.4206], [96.574,  38.3893]],
        dtype=np.float64)
    pcontours = np.array([[ 0,  4], [ 4,  8], [ 8, 12]], dtype=np.uint64)
    pattrs = np.full(len(pcontours), 0, dtype=np.uint64)
    pslices = np.array([[0, len(pcontours)]], dtype=np.uint64)
    pheights = np.array([0.0], dtype=np.uint64)

    # Prepare parameters
    cs = bpmodel.ContourStack(ppoints, pcontours, pattrs, pslices, pheights)
    p_platform = p.LmPlatformStrategy(
        fix_gapFill_enable=True,
        fix_gapFill_maxSize=0.1,
        fix_unify_enable=True,
        fix_unify_mergeSize=0.0,
        optimize_pointReduction_enable=True,
        optimize_pointReduction_tolerance=0.01,
        optimize_contourFilter_enable=False,
    )

    # Subject under test
    fixed_cs = slicing._fix_contour_stack(cs, p_platform)

    # After point reduction the input contours have been collapsed into a line
    # Unify then removes these degenerate contours
    assert len(fixed_cs.points) == 0
    assert len(fixed_cs.contours) == 0
    assert len(fixed_cs.slices) == 1
