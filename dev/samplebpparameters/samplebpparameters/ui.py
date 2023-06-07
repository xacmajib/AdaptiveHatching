from __future__ import annotations
from bpparameter import ui_model
from . import parameters

UI_JOB = ui_model.UiProfile(
    set_def_name=parameters.Job.__name__,
    elements=(
        ui_model.UiTextElement(
            key='job_name',
            label="Job name",
        ),
        ui_model.UiGroupElement(
            label="Job parameter model",
            elements=(
                ui_model.UiProfileElement(
                    key='platform',
                    label="Platform strategy",
                ),
                ui_model.UiProfileElement(
                    key='part_default',
                    label="Part strategy",
                ),
                ui_model.UiTableElement(
                    key='part_overrides',
                    label="Part overrides",
                    columns=(
                        ui_model.UiStringColumnElement(
                            key='Part',
                            label="Entity",
                        ),
                        ui_model.UiProfileColumnElement(
                            key='PartOverrideProfile',
                            label="Part strategy",
                        ),
                    ),
                    is_rows_count_fixed=False,
                    rows_extension_label="ADD PART OVERRIDE",
                    has_draggable_rows=True,
                ),
            ),
        ),
    ),
)

UI_PLATFORM_GENERAL = ui_model.UiGroupElement(
    label="General",
    elements=(
        ui_model.UiTextElement(
            key='material_name',
            label="Material Name",
        ),
        ui_model.UiIntElement(
            key='fan_speed_default',
            label="Default Fan Speed",
            description= "Defines the cooling fan speed.",
        ),
        ui_model.UiTableElement(
            key='fan_speed_overrides',
            label="Fan Speed Overrides",
            columns=(
                ui_model.UiDoubleColumnElement(
                    key='fan_speed_override_z_height',
                    unit="mm",
                    label="From",
                ),
                ui_model.UiIntColumnElement(
                    key='fan_speed_override_fan_speed',
                    unit="%",
                    label="Fan",
                ),
            ),
            is_rows_count_fixed=False,
            rows_extension_label="ADD ZONE",
        ),
    ),
)

UI_PLATFORM_SLICING = ui_model.UiGroupElement(
    label="Slicing",
    elements=(
        ui_model.UiDoubleElement(
            key='layer_thickness',
            label="Layer thickness",
        ),
    ),
)


UI_PLATFORM_STRATEGY = ui_model.UiProfile(
    set_def_name=parameters.PlatformStrategy.__name__,
    elements=(        
        UI_PLATFORM_GENERAL,
        UI_PLATFORM_SLICING,
    ),
)


UI_PART_PROFILE = ui_model.UiProfile(
    set_def_name=parameters.PartProfile.__name__,
    elements=(
        # Borders
        ui_model.UiToggleElement(
            key='border_enabled',
            label="Borders",
        ),
        ui_model.UiGroupElement(
            label=None,
            elements=(
                ui_model.UiDoubleElement(
                    key='border_offset',
                    unit="mm",
                    label="Beam compensation",
                    description="Determines an offset between the original slice contour and the outermost border.",
                ),
                ui_model.UiTableElement(
                    key='border_following',
                    label="Following borders",
                    columns=(
                        ui_model.UiDoubleColumnElement(
                            key='offset',
                            unit="mm",
                            label="Border distance",
                        ),
                    ),
                    is_rows_count_fixed=False,
                    rows_extension_label="ADD FOLLOWING BORDER",
                ),
            ),
        ),
        # ZoneOrder
        ui_model.UiGroupElement(
            label=None,
            elements=(
                ui_model.UiTableElement(
                    key='sort_zonesOrder',
                    label="Zones order",
                    columns=(
                        ui_model.UiComboBoxColumnElement(
                            key='zone_number',
                            label="Zone number",
                            selection_items=(
                                ui_model.SelectionItem(id='Zone1', display_value="Zone 1"),
                                ui_model.SelectionItem(id='Zone2', display_value="Zone 2"),
                                ui_model.SelectionItem(id='Zone3', display_value="Zone 3"),
                            ),
                            # TODO is_readonly=True,
                        ),
                    ),
                    is_rows_count_fixed=True,
                    has_draggable_rows=True,
                    has_order=True,
                    order_label="Zones scanning order",
                ),
            ),
        ),
    ),
)

UI_FILLING_PROFILE = ui_model.UiProfile(
    set_def_name=parameters.FillingProfile.__name__,
    elements=(
        ui_model.UiComboBoxElement(
            key='fill_pattern',
            label="Pattern",
            description="Select a fill pattern.",
            selection_items=(
                ui_model.SelectionItem(id='Pattern1', display_value="Pattern 1"),
                ui_model.SelectionItem(id='Pattern2', display_value="Pattern 2"),
                ui_model.SelectionItem(id='Pattern3', display_value="Pattern 3"),
            ),
        ),
        ui_model.UiGroupElement(
            label="Group 1",
            elements=(                
                ui_model.UiDoubleElement(
                    key='pattern1_distance',
                    unit="mm",
                    label="Distance",
                ),
                ui_model.UiCheckBoxElement(
                    key='pattern1_optimize',
                    label="Optimize",
                ),
            ),
        ),
        ui_model.UiGroupElement(
            label=None,
            elements=(                
                ui_model.UiDoubleElement(
                    key='pattern2_angle',
                    unit="mm",
                    label="Distance",
                ),
                ui_model.UiCheckBoxElement(
                    key='pattern2_optimize',
                    label="Optimize",
                ),
            ),
        ),
        ui_model.UiGroupElement(
            label=None,
            elements=(                
                ui_model.UiDoubleElement(
                    key='pattern3_distance',
                    unit="mm",
                    label="Distance",
                ),
                ui_model.UiCheckBoxElement(
                    key='pattern3_optimize',
                    label="Optimize",
                ),
            ),
        ),
    ),
)

UI_PART_STRATEGY = ui_model.UiProfile(
    set_def_name=parameters.PartStrategy.__name__,
    elements=(
        ui_model.UiGroupElement(
            label="Part strategy",
            elements=(
                ui_model.UiProfileElement(
                    key='part',
                    label="General",
                ),
                ui_model.UiProfileElement(
                    key='filling_default',
                    label="Filling",
                ),
                ui_model.UiTableElement(
                    key='filling_overrides',
                    label="Filling overrides",
                    columns=(
                        ui_model.UiComboBoxColumnElement(
                            key='entity',
                            label="Filling",
                            selection_items=(
                                ui_model.SelectionItem(id='ZONE1', display_value="Zone 1"),
                                ui_model.SelectionItem(id='ZONE2', display_value="Zone 2"),
                                ui_model.SelectionItem(id='ZONE3', display_value="Zone 3"),
                            ),
                        ),
                        ui_model.UiProfileColumnElement(
                            key='filling',
                            label="Filling Profile",
                        ),
                    ),
                    is_rows_count_fixed=False,
                    rows_extension_label="ADD FILLING OVERRIDE",
                    has_draggable_rows=True,
                ),
            ),
        ),
    ),
)


MAPPING = ui_model.UiMapping(
    layout=ui_model.UiProfileEditorLayout(
        settings=ui_model.UiLayoutSettings(
            decimal_places=3,
        ),
        tabs=(
            ui_model.UiTab(
                label="Platform",
                strategy=ui_model.UiStrategyLayout(set_def_name=parameters.PlatformStrategy.__name__),
                profiles=(),
            ),
            ui_model.UiTab(
                label="Part",
                strategy=ui_model.UiStrategyLayout(set_def_name=parameters.PartStrategy.__name__),
                profiles=(
                    ui_model.UiProfileLayout(
                        label="General",
                        set_def_name=parameters.PartProfile.__name__,
                        icon="ProfileIconPlatformGeneral.svg",
                    ),
                    ui_model.UiProfileLayout(
                        label="Filling",
                        set_def_name=parameters.FillingProfile.__name__,
                        icon="ProfileIconFilling.svg",
                    ),
                ),
            ),
        ),
    ),
    profiles=(
        UI_JOB,
        UI_PLATFORM_STRATEGY,
        UI_PART_PROFILE,
        UI_FILLING_PROFILE,
        UI_PART_STRATEGY,
    ),
)

MODEL = ui_model.UiModel(
    name='SampleBpParameters',
    version='0.2.0',
    ui_mapping=MAPPING,
)
