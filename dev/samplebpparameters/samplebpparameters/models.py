from __future__ import annotations
import uuid
from bpparameter import machine_model, model, pipeline_model
from . import parameters as p, ui

PARAMETER = model.build('SampleBpParameters', '0.2.0', p.Job)

UI = ui.MODEL

MACHINE_GUID = uuid.UUID("c1b8e8af-52ae-44a7-9d86-c55c4e347638")

PIPELINE = pipeline_model.PipelineModel(
    name='SampleBpParameters',
    version='0.2.0',
    producer="Materialise",
    cli_api_version=pipeline_model.CliApiVersion.V4_0_0,
    supported_os_platforms=("LINUX", "WINDOWS"),
    release_info=pipeline_model.BpReleaseStatus(
        state=pipeline_model.BpReleaseState.PROTOTYPE),
    # supported_machines=pipeline_model.AllMachinesCollection(),
    supported_machines=pipeline_model.MachineSpecificCollection(
        machines=(MACHINE_GUID,)),
    capabilities={
        'Pipeline': {
            'Input': {
                'MatAmx': {},
            },
            'Output': {
                'Toolpath': {
                    'MatJob': {},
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
        process_category=machine_model.ProcessCategory.UNSPECIFIED,
        technology_name=machine_model.TechnologyName.UNSPECIFIED,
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
            name="SampleBPParameter",
            manufacturer="Materialise",
            image="images/GenericMachine.png",
            specification=MACHINE_SPEC,
        ),
    ))
