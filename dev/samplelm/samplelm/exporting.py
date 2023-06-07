from __future__ import annotations
import logging, numpy as np, os, typing
from bpsdkbase12 import job201
from bpsdk12 import bpmodel
from bpparameter import machine_model
from . import logger, parameters as p, types, fbio, jobio


@logger.track
def initiate(
    output_dir: str,
    pis: typing.List[types.PartInstanceInfo],
    scan_heights: np.ndarray,
    job: p.LmJob,
    fb_output_dir: typing.Optional[str],
    machine_spec: machine_model.MachineSpec,
) -> Exporter:

    log = logging.getLogger()
    log.info("##[startsection] Initiate exporting")
    job_state = jobio.initiate(output_dir, pis, scan_heights, job)
    if fb_output_dir is not None:
        fbio.initiate(fb_output_dir, machine_spec)
    log.info("##[endsection]\n")

    return Exporter(output_dir, fb_output_dir, job_state)


class Exporter(typing.NamedTuple):
    output_dir: str
    fb_output_dir: typing.Optional[str]
    job_state: job201.Job201

    @logger.track
    def append(self, slice_index: int, vs: bpmodel.VectorStack):
        log = logging.getLogger()
        log.debug("##[colorsection] limegreen")
        log.info(f"saving slice {slice_index} at height {vs.heights}")
        jobio.append(self.job_state, vs)
        # fbio.append(self.fb_state, slice_index, vs)

    @logger.track
    def seal(self):
        log = logging.getLogger()
        log.info("##[startsection] Seal exporting")
        jobio.seal(self.job_state)
        fbio.seal(self.fb_output_dir)
        log.info(f"Wrote output to \"{os.path.abspath(self.output_dir)}\"")
        if self.fb_output_dir is not None:
            log.info(f"Wrote flat buffers to \"{os.path.abspath(self.fb_output_dir)}\"")
        log.info("##[endsection]\n")


def savez(stack: typing.Union[bpmodel.VectorStack, bpmodel.ContourStack], file_path: str) -> str:
    metadata = {f"metadata_{key}": stack.get_metadata_item(key) for key in stack.get_metadata_keys()}
    if isinstance(stack, bpmodel.ContourStack):
        np.savez(file_path, points=stack.points, contours=stack.contours, attributes=stack.attributes, slices=stack.slices, heights=stack.heights, **metadata)
    elif isinstance(stack, bpmodel.VectorStack):
        np.savez(file_path, vectors=stack.vectors, blocks=stack.blocks, attributes=stack.attributes, slices=stack.slices, heights=stack.heights, **metadata)
    return file_path

def loadz(file_path: str) -> typing.Union[bpmodel.VectorStack, bpmodel.ContourStack]:
    with np.load(file_path, allow_pickle=False) as fd:
        if 'vectors' in fd and 'blocks' in fd and 'attributes' in fd and 'slices' in fd and 'heights' in fd:
            stack = bpmodel.VectorStack(fd['vectors'], fd['blocks'], fd['attributes'], fd['slices'], fd['heights'])
        elif 'points' in fd and 'contours' in fd and 'attributes' in fd and 'slices' in fd and 'heights' in fd:
            stack = bpmodel.ContourStack(fd['points'], fd['contours'], fd['attributes'], fd['slices'], fd['heights'])
        else:
            raise ValueError('file does not contain bpmodel stack')
        for key in fd.keys():
            if key.startswith('metadata_'):
                stack = stack.set_metadata_item(key[9:], fd[key])
    return stack
