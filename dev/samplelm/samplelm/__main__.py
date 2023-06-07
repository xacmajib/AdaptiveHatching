from __future__ import annotations

import argparse, json, os, sys, typing
from traceback import print_exception
from datetime import datetime

import bpparameter as bpp

from . import models, parameters as p, process as process_next, Config, usererror as e


def process(*,
    input_file: typing.Optional[str],
    output_dir: typing.Optional[str],
    parameters_file: typing.Optional[str],
    fb_output_dir: typing.Optional[str],
    job_name: typing.Optional[str],
    sub_folder: bool,
    machine_spec_file: typing.Optional[str],
    export_parameters: bool) -> None:

    # Parse the machine specification if provided
    if machine_spec_file is None:
        machine_spec = models.MACHINE_SPEC
    else:
        with open(machine_spec_file, mode='r', encoding='utf-8-sig') as fd:
            machine_spec_json = json.load(fd)
            machine_spec = bpp.dto.parse(bpp.machine_model.MachineSpec, machine_spec_json)

    if not isinstance(output_dir, str) or not os.path.isdir(output_dir):
        raise e.UserError.invalid_output_directory(str(output_dir))

    if sub_folder:
        subdir = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_dir = os.path.join(output_dir, subdir)
        os.mkdir(output_dir)

    # Output directory must be empty
    if len(os.listdir(output_dir)) != 0:
        raise e.UserError.invalid_output_directory(output_dir)

    logs_dir = os.path.join(output_dir, "_diagnostics")
    os.mkdir(logs_dir)

    if fb_output_dir is not None:
        # If absolute path it must already exist
        if os.path.isabs(fb_output_dir):
            if not os.path.isdir(fb_output_dir):
                raise e.UserError.invalid_output_directory(str(fb_output_dir))
        # Otherwise we'll make it a subdir of our output dir
        else:
            fb_output_dir = os.path.join(output_dir, fb_output_dir)
            os.mkdir(fb_output_dir)

    if not isinstance(input_file, str) or not os.path.isfile(input_file):
        raise e.UserError.invalid_input_file(str(input_file))

    if parameters_file is None:
        job = p.JOB
    else:
        if not os.path.isfile(parameters_file):
            raise e.UserError.invalid_parameters_file(str(parameters_file))

        with open(parameters_file, mode='r', encoding='utf-8-sig') as fd:
            parameters = json.load(fd)

        job = bpp.loads(p.LmJob, models.PARAMETER, parameters)

    # Override job_name if passed via CLI
    if job_name is not None:
        job = job._replace(job_name=job_name)

    if export_parameters or os.getenv('BPSDK_EXPORT_PARAMETERS'):
        with open(os.path.join(logs_dir, "parameters.json"), mode="w") as fd:
            parameter_dto = bpp.model_dto.serialize(models.PARAMETER, job)
            json.dump(parameter_dto, fd, indent=2, sort_keys=False)
        with open(os.path.join(logs_dir, "machine_spec.json"), mode="w") as fd:
            json.dump(machine_spec.to_dto(), fd, indent=2, sort_keys=False)

    process_next(Config(input_file, output_dir, logs_dir, job, machine_spec, fb_output_dir))

def generate(target: str) -> None:
    if target == 'defaults':
        opts = bpp.model_dto.SerializeOptions(
            filter_inactive_parameters=False)
        print(json.dumps(bpp.model_dto.serialize(models.PARAMETER, p.JOB, opts)))
    elif target == 'defaults-pretty':
        opts = bpp.model_dto.SerializeOptions(
            filter_inactive_parameters=False)
        print(json.dumps(bpp.model_dto.serialize(models.PARAMETER, p.JOB, opts), indent=2))
    elif target == 'parameter-model':
        data1 = bpp.meta_model_dto.parameter_model2dto(models.PARAMETER)
        json.dump(data1, sys.stdout, sort_keys=False, indent=2)
    elif target == 'ui-model':
        ui_model: bpp.ui_model.UiModel = models.UI
        json.dump(ui_model.to_dto(), sys.stdout, sort_keys=False, indent=2)
    elif target == 'pipeline-model':
        pipeline_model: bpp.pipeline_model.PipelineModel = models.PIPELINE
        json.dump(pipeline_model.to_dto(), sys.stdout, sort_keys=False, indent=2)
    elif target == 'migration-model':
        if models.MIGRATION is not None:
            migration_model: bpp.migration_model.MigrationModel = models.MIGRATION
            json.dump(migration_model.to_dto(), sys.stdout, sort_keys=False, indent=2)
    elif target == 'machine-spec':
        if models.MACHINE_SPEC is not None:
            machine_spec: bpp.machine_model.MachineSpec = models.MACHINE_SPEC
            json.dump(machine_spec.to_dto(), sys.stdout, sort_keys=False, indent=2)
    elif target == 'machine-models':
        if models.MACHINES is not None:
            machine_models: bpp.machine_model.MachineModels = models.MACHINES
            json.dump(machine_models.to_dto(), sys.stdout, sort_keys=False, indent=2)
    else:
        raise e.UserError.invalid_generate_target(target)

def main() -> int:
    sys.stdout.reconfigure(encoding='utf8') # type: ignore
    sys.stderr.reconfigure(encoding='utf8') # type: ignore

    parser = argparse.ArgumentParser('python -m samplelm' if __file__ == sys.argv[0] else os.path.basename(sys.argv[0]))

    subparsers = parser.add_subparsers(dest='subparser')

    parser_process = subparsers.add_parser('process', help="Run the build processor.")
    parser_process.add_argument('-i', '--input', dest='input', type=str, help="Input file to preprocess.")
    parser_process.add_argument('-o', '--output', dest='output', type=str, help="Output folder.")
    parser_process.add_argument('-p', '--parameters', dest='parameters', type=str, help="Input parameters file.")
    parser_process.add_argument('--flat-buffers-output', '--flatBuffersOutput', dest='fb_output', type=str, help="Path to the FlatBuffers output directory (optional).")
    parser_process.add_argument('--job-name', '--jobName', dest='job_name', type=str, help="Input job name, overrides the job_name from parameters if set (optional).")
    parser_process.add_argument('--sub-folder', '--subFolder', dest='sub_folder', action='store_true', help="Create a dedicated subfolder with timestamp in the output folder (optional).")
    parser_process.add_argument('--machine-specification', '--machineSpecification', dest='machine_spec', type=str, help="Path to JSON-file with machine specification in it (optional).")
    parser_process.add_argument('--export-parameters', '--exportParameters', dest='export_parameters', action='store_true', help="Export the input parameters to the output folder")

    parser_generate = subparsers.add_parser('generate', help="Generate a specified model.")
    parser_generate.add_argument('target', type=str, help="One of the following: defaults, defaults-pretty, parameter-model, ui-model, pipeline-model, migration-model, machine-spec, machine-models")

    parser_generate_models = subparsers.add_parser('generate-models', help="Generate all models.")
    parser_generate_models.add_argument('output_dir', type=str, help="Output folder.")
    parser_generate_models.add_argument('--images-dir', dest='images_dirs', action = 'append', type=str, help="Images folder (multiple folders can be provided). It is used to check if all image names and references are correct (optional).")

    try:
        args = parser.parse_args()
        if args.subparser == 'process':
            process(
                input_file=args.input,
                output_dir=args.output,
                parameters_file=args.parameters,
                fb_output_dir=args.fb_output,
                job_name=args.job_name,
                sub_folder=args.sub_folder,
                machine_spec_file=args.machine_spec,
                export_parameters=args.export_parameters)
        elif args.subparser == 'generate':
            generate(args.target)
        elif args.subparser == 'generate-models':
            bpp.generate_models(args.output_dir,
                parameter_model=models.PARAMETER,
                ui_model=models.UI,
                pipeline_model=models.PIPELINE,
                migration_model=models.MIGRATION,
                machine_models=models.MACHINES,
                images_dirs=args.images_dirs)
        elif args.subparser is None:
            print("This is the SampleLM pipeline, run with -h to see the available options.")
        else:
            raise NotImplementedError(f"The action '{args.subparser}' is not implemented, run with -h to see the available options.")
        return 0
    except e.UserError as ex:
        print(ex, file=sys.stderr)
        print(ex.message)
        return 1
    except Exception as ex:
        print_exception(type(ex), ex, ex.__traceback__, file=sys.stderr)
        print(e.UserError.internal_error().message)
        return 1


if __name__ == '__main__':
    sys.exit(main())
