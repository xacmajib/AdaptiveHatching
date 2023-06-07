from __future__ import annotations
import logging, uuid
from bpparameter import machine_model, model, pipeline_model
from . import parameters as p, ui

PARAMETER = model.build('SampleLM', '1.2.0', p.LmJob)

UI = ui.MODEL

MACHINE_GUID = uuid.UUID("e3ad971f-deb6-4500-a6f9-4b72befb99d4")

PIPELINE = pipeline_model.PipelineModel(
    name='SampleLM',
    version='1.2.0',
    producer="Materialise",
    cli_api_version=pipeline_model.CliApiVersion.V4_0_0,
    supported_os_platforms=("LINUX", "WINDOWS"),
    release_info=pipeline_model.BpReleaseStatus(
        state=pipeline_model.BpReleaseState.PROTOTYPE),
    # supported_machines=pipeline_model.AllMachinesCollection(),
    supported_machines=pipeline_model.MachineSpecificCollection(
        machines=(MACHINE_GUID,)),
    # supported_machines=pipeline_model.TechnologySpecificMachineCollection(
    #     technologies=("SLM",)),
    capabilities={
        'Pipeline': {
            'Input': {
                'MatAmx': {},
            },
            'Output': {
                'Toolpath': {
                    'MatJob': {},
                    'FB': {},
                },
            },
        },
    })

MIGRATION = None

MACHINE_SPEC = machine_model.MachineSpec(
    envelope=machine_model.BoxEnvelope(
        position=(0.0, 0.0, 0.0),
        dimensions=(250.0, 250.0, 200.0)),
    technology_extension=machine_model.TechnologyExtension(
        process_category=machine_model.ProcessCategory.POWDER_BED_FUSION,
        technology_name=machine_model.TechnologyName.SLM,
        recoater=machine_model.StandardRecoater(
            start_side=machine_model.StartSide.LEFT,
            cycle=machine_model.Cycle.ZIG_ZAG),
        gasflow=machine_model.HorizontalGasflow(
            start_side=machine_model.StartSide.LEFT,
            angle=0.0),
        scan_fields=(
            machine_model.ScanField(
                id="1",
                name="Scan Field",
                area=machine_model.ScanFieldArea(
                    x_min=0.0,
                    y_min=0.0,
                    width=250.0,
                    height=250.0)),
        ),
    ))

MACHINES = machine_model.MachineModels(
    models=(
        machine_model.MachineModel(
            id=MACHINE_GUID,
            name="SampleLMMachine",
            manufacturer="Materialise",
            image="images/GenericMachine.png",
            specification=MACHINE_SPEC,
        ),
    ))

def log_versions():
    log = logging.getLogger()
    log.info(f"##[startsection] Models info")
    log.info(f"ParameterModel: {PARAMETER.name} v{PARAMETER.version}")
    log.info(f"UiModel:        {UI.name} v{UI.version}")
    log.info(f"PipelineModel:  {PIPELINE.name} v{PIPELINE.version}")
    log.info("##[endsection]\n")
