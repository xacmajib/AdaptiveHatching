from __future__ import annotations
import logging, os, sys, time, typing
from bpparameter import machine_model
from . import usererror as e, exporting, input, logger, models, parameters as p, pipeline, processor, slicing, types


class Config(typing.NamedTuple):
    input_file: str
    output_dir: str
    logs_dir: str
    job: p.LmJob
    machine_spec: machine_model.MachineSpec
    fb_output_dir: typing.Optional[str] = None
    quiet: bool = False

    def processing_context(self) -> types.ProcessingContext:
        mspec = self.machine_spec
        if type(mspec.envelope) is not machine_model.BoxEnvelope:
            raise e.UserError.invalid_machine_spec("build envelope is not a box")
        if mspec.technology_extension is None:
            raise e.UserError.invalid_machine_spec("technology extension is absent")
        te = mspec.technology_extension
        if te.process_category is not machine_model.ProcessCategory.POWDER_BED_FUSION:
            raise e.UserError.invalid_machine_spec("process category must be 'PowderBedFusion'")
        if te.technology_name is not machine_model.TechnologyName.SLM:
            raise e.UserError.invalid_machine_spec("technology name must be 'SLM'")
        if type(te.gasflow) is not machine_model.HorizontalGasflow:
            raise e.UserError.invalid_machine_spec("gasflow must be horizontal gas flow")

        return types.ProcessingContext(
            output_dir=self.output_dir,
            logs_dir=self.logs_dir,
            fb_output_dir=(self.fb_output_dir if self.job.platform.flat_buffers_enable else None),
            job=p.JOB, # Reload the actual job parameters later
            gasflow_angle=te.gasflow.angle).reload_job(self.job)


def process(config: Config):
    t_start = time.time()

    logger.setup(config.job.platform.log_level)

    # Main logger tracks sdk, writes to processing.log and stderr
    perf = logger.setup_sdk_tracker()
    logger.setup_file_handler(config.logs_dir)
    logger.setup_stream_handler(config.quiet)

    log = logging.getLogger()

    try:
        _process(config)

        log.info(f"Finished processing.")

    finally:
        perf.save_to_file(os.path.join(config.logs_dir, 'tracker.csv'))
        logger.teardown()

        t_end = time.time()
        print(f"Processing took {t_end - t_start:.1f}s", file=sys.stderr)


@logger.track
def _process(config: Config):
    models.log_versions()
    logger.log_psutil(config.output_dir)

    # Validate the machine spec
    pctx = config.processing_context()

    # Load input geometry
    pis, bis = input.process(config.input_file, pctx)

    # Precompute the slice heights
    sliceables = slicing.sliceables(bis, pctx)
    scan_heights = slicing.unique_scan_heights(sliceables)
    pctx = pctx._replace(slice_count=len(scan_heights))

    # Initiate exporting
    exporter = exporting.initiate(
        config.output_dir, pis, scan_heights, pctx.job,
        pctx.fb_output_dir, config.machine_spec)

    # Prepare slice processing context
    with processor.SliceProcessor(pctx) as slice_processor:

        # Process each zchunk
        for zchunk in slicing.zchunks(sliceables, pctx):

            # Slice the sliceables to slice stacks
            stacks = slicing.process(zchunk.sliceables, pctx)

            # Zone and transpose the zchunk
            sources = pipeline.transpose(zchunk, stacks, pctx)

            # Slice processing and exporting
            for slice_index, vs in slice_processor.process(sources):
                exporter.append(slice_index, vs)

    # Finalize exporting
    exporter.seal()
