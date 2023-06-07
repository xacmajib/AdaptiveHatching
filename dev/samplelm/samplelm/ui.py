from __future__ import annotations
from bpparameter import ui_model
from . import parameters as p

UI_JOB = ui_model.UiProfile(
    set_def_name=p.LmJob.__name__,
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

UI_ADVANCED = ui_model.UiGroupElement(
    label="Advanced Settings",
    elements=(
        ui_model.UiComboBoxElement(
            key='log_level',
            label='Log level',
            selection_items=(
                ui_model.SelectionItem(id='Info', display_value='Info'),
                ui_model.SelectionItem(id='Debug', display_value='Debug'),
                ui_model.SelectionItem(id='Warn', display_value='Warning'),
                ui_model.SelectionItem(id='Error', display_value='Error'),
            ),
        ),
        ui_model.UiCheckBoxElement(
            key="multiprocessing",
            label="Multiprocessing",
        ),
        ui_model.UiIntElement(
            key="multiprocessing_max_workers",
            label="Multiprocessing max workers",
        ),
        ui_model.UiIntElement(
            key="multiprocessing_max_concurrency",
            label="Multiprocessing max concurrency",
        ),
        ui_model.UiComboBoxElement(
            key='zchunk_strategy',
            label="Z-chunk strategy",
            selection_items=(
                ui_model.SelectionItem(id='Disable', display_value="Disable"),
                ui_model.SelectionItem(id='LayersPerZChunk', display_value="Layers per z-chunk"),
                ui_model.SelectionItem(id='DebugSlices', display_value="Debug slices"),
            ),
        ),
        ui_model.UiIntElement(
            key='layers_per_zchunk',
            label="Layers per Z-chunk",
            description="Reduces memory pressure from small slice thickness by splitting the work in batches of z-chunks.",
        ),
        ui_model.UiDoubleElement(
            key='chunk_z_min',
            unit="mm",
            label="Chunk z-min",
            description="Skip processing layers below this height.",
        ),
        ui_model.UiDoubleElement(
            key='chunk_z_max',
            unit="mm",
            label="Chunk z-max",
            description="Skip processing layers above this height.",
        ),
        ui_model.UiCheckBoxElement(
            key="flat_buffers_enable",
            label="Generate input for web viewer",
            description="If disabled, suppresses flatbuffers output. Slice preview in other applications may not be available. Has an impact on the overall job processing time.",
        ),
        ui_model.UiCheckBoxElement(
            key="platform_preview_enable",
            label="Generate platform preview (png)",
            description="If enabled, creates the platform preview in the output folder (png).",
        ),
    ),
)

UI_SORTING = ui_model.UiGroupElement(
    label="Sorting",
    elements=(
        ui_model.UiComboBoxElement(
            key='sort_buildOrderMode',
            label="Build order mode",
            selection_items=(
                ui_model.SelectionItem(id='Platform', display_value="Platform"),
                ui_model.SelectionItem(id='Region', display_value="Region"),
            ),
        ),
        ui_model.UiCheckBoxElement(
            key='gasFlow_enable',
            label="Sorting against gas flow",
        ),
        ui_model.UiTableElement(
            key='sort_vectorTypeOrder',
            label="Vector type order",
            columns=(
                ui_model.UiComboBoxColumnElement(
                    key='vector_type',
                    label="Vector type",
                    selection_items=(
                        ui_model.SelectionItem(id='UpskinBorder', display_value="Upskin | Border"),
                        ui_model.SelectionItem(id='UpskinHatching', display_value="Upskin | Hatching"),

                        ui_model.SelectionItem(id='InskinBorder', display_value="Inskin | Border"),
                        ui_model.SelectionItem(id='InskinFollowingBorder', display_value="Inskin | Following border"),
                        ui_model.SelectionItem(id='InskinHatching', display_value="Inskin | Hatching"),

                        ui_model.SelectionItem(id='DownskinBorder', display_value="Downskin | Border"),
                        ui_model.SelectionItem(id='DownskinHatching', display_value="Downskin | Hatching"),

                        ui_model.SelectionItem(id='SolidSupportBorder', display_value="Solid support | Border"),
                        ui_model.SelectionItem(id='SolidSupportHatching', display_value="Solid support | Hatching"),

                        ui_model.SelectionItem(id='NonSolidSupport', display_value="Non-solid support"),
                    ),
                    is_read_only=True,
                ),
            ),
            is_rows_count_fixed=True,
            has_draggable_rows=True,
            has_order=True,
            order_label="Scanning order",
        ),
    ),
)

UI_SLICING = ui_model.UiGroupElement(
    label="Slicing",
    elements=(
        ui_model.UiDoubleElement(
            key='slice_thickness',
            unit="mm",
            label="Slice thickness",
            description="Defines the distance between two layers. In other software it might be named as Layer thickness.",
        ),
        # Gap fill
        ui_model.UiCheckBoxElement(
            key='fix_gapFill_enable',
            label="Gap fill",
            description="If enabled, fills in gaps in open contours.",
        ),
        ui_model.UiDoubleElement(
            key='fix_gapFill_maxSize',
            unit="mm",
            label="Max size",
            description="The threshold distance value for the gap fill.",
            inactive_visibility_types={
                'fix_gapFill_enable': ui_model.InactiveVisibilityType.DISABLED,
            },
        ),
        # Point reduction
        ui_model.UiCheckBoxElement(
            key='optimize_pointReduction_enable',
            label="Point reduction",
            description="If enabled, the point reduction algorithm is used to reduce the amount of vectors. It works by merging successive vectors that lie on one line (within a given tolerance).",
        ),
        ui_model.UiDoubleElement(
            key='optimize_pointReduction_tolerance',
            label="Point reduction tolerance",
            description="Points whose distance to a given vector is smaller than this value will be removed.",
            inactive_visibility_types={
                'optimize_pointReduction_enable': ui_model.InactiveVisibilityType.DISABLED,
            },
        ),
        # Contour filter
        ui_model.UiCheckBoxElement(
            key='optimize_contourFilter_enable',
            label="Contour filter",
            description="If enabled, automatically removes contours that are too small, e.g. Because they can not be represented accurately.",
        ),
        ui_model.UiDoubleElement(
            key='optimize_contourFilter_minLengthInnerClosed',
            unit="mm",
            label="Min. length inner closed",
            description="Closed inner contours whose length is smaller than this value will be removed.",
            inactive_visibility_types={
                'optimize_contourFilter_enable': ui_model.InactiveVisibilityType.DISABLED,
            },
        ),
        ui_model.UiDoubleElement(
            key='optimize_contourFilter_minLengthOuterClosed',
            unit="mm",
            label="Min. length outer closed",
            description="Closed outer contours whose length is smaller than this value will be removed.",
            inactive_visibility_types={
                'optimize_contourFilter_enable': ui_model.InactiveVisibilityType.DISABLED,
            },
        ),
    ),
)

UI_PLATFORM_STRATEGY = ui_model.UiProfile(
    set_def_name=p.LmPlatformStrategy.__name__,
    elements=(
        UI_SLICING,
        UI_SORTING,
        UI_ADVANCED,
    ),
)

UI_PART_STRATEGY = ui_model.UiProfile(
    set_def_name=p.LmPartStrategy.__name__,
    elements=(

        # Borders
        ui_model.UiToggleElement(
            key='border_enabled',
            label="Borders",
            description="Enables borders for a complete part.",
        ),
        ui_model.UiGroupElement(
            label="",
            elements=(
                ui_model.UiGroupElement(
                    label="",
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
                                    key='border_offset',
                                    unit="mm",
                                    label="Border offset",
                                ),
                            ),
                            is_rows_count_fixed=False,
                            has_draggable_rows=True,
                            has_order=True,
                            order_label="Index",
                        ),
                    ),
                ),
            ),
        ),
        # Upskin
        ui_model.UiToggleElement(
            key='upskin_enabled',
            label="Upskin",
            description="If enabled, the top layers of a part would be treated as a separate zone - Upskin.",
        ),
        ui_model.UiGroupElement(
            label="",
            elements=(
                ui_model.UiGroupElement(
                    label="Skin generation",
                    elements=(
                        ui_model.UiIntElement(
                            key='upskin_count',
                            label="Number of layers",
                            description="It defines how deep (how many layers) the Up Skin treatment will penetrate into the part.",
                        ),
                        ui_model.UiCheckBoxElement(
                            key='upskin_remelting',
                            label="Remelting",
                            description="If enabled, up-skin area will be additionally scanned with the in-skin hatching parameters.",
                        ),
                        ui_model.UiDoubleElement(
                            key='upskin_overlap_transition_area',
                            unit="mm",
                            label="Overlap transition area",
                            description="The Up Skin area will be enlarged into the In Skin area. In this area both Up Skin and In Skin hatches are overlapping. This ensures a solid lamination of the Up Skin and In Skin areas.",
                        ),
                        ui_model.UiDoubleElement(
                            key='upskin_offset_transition_area',
                            unit="mm",
                            label="Offset transition area",
                            description="The Up Skin area will be enlarged into the In Skin area. In Skins will be removed from this area to become Up Skin area only.",
                        ),
                        ui_model.UiDoubleElement(
                            key='upskin_tolerance',
                            unit="mm",
                            label="Area tolerance",
                            description="It is used to limit and enhance the calculation of the Up Skin Area. It filters out narrow sections regardless of the fact that single vectors may fit into the calculated area.",
                        ),
                    ),
                ),
                ui_model.UiGroupElement(
                    label="Filling",
                    elements=(
                        ui_model.UiDoubleElement(
                            key='upskin_fill_offset',
                            unit="mm",
                            label="Offset",
                            description="Defines by how much the zone is reduced (positive values) or enlarged (negative values) compared to the initially calculated skin size.",
                        ),
                        ui_model.UiComboBoxElement(
                            key='upskin_fill_pattern',
                            label="Pattern",
                            description="Select a fill pattern (no pattern, stripe).",
                            selection_items=(
                                ui_model.SelectionItem(id='NoPattern', display_value="No pattern"),
                                ui_model.SelectionItem(id='Stripe', display_value="Stripe"),
                                ui_model.SelectionItem(id='Chess', display_value="Chess"),
                            ),
                        ),
                        ui_model.UiGroupElement(
                            label="No pattern",
                            elements=(
                                ui_model.UiComboBoxElement(
                                    key='upskin_fill_pattern_noPattern',
                                    label="Hatch style",
                                    description="Select a hatch style (single, cross, offset).",
                                    selection_items=(
                                        ui_model.SelectionItem(id='Hatch', display_value="Single"),
                                        ui_model.SelectionItem(id='Cross', display_value="Cross"),
                                    ),
                                ),
                                ui_model.UiGroupElement(
                                    label="Hatch fill",
                                    elements=(
                                        ui_model.UiDoubleElement(
                                            key='upskin_hatchFill_hatchDistance',
                                            unit="mm",
                                            label="Distance",
                                        ),
                                        ui_model.UiComboBoxElement(
                                            key='upskin_hatchFill_sorting',
                                            label="Order",
                                            selection_items=(
                                                ui_model.SelectionItem(id='ZigZag', display_value="ZigZag"),
                                                ui_model.SelectionItem(id='ZigZig', display_value="ZigZig"),
                                                ui_model.SelectionItem(id='Optimized', display_value="Optimized sorting"),
                                            ),
                                        ),
                                        ui_model.UiDoubleElement(
                                            key='upskin_hatchFill_angle',
                                            unit="°",
                                            label="Rotation start angle",
                                        ),
                                        ui_model.UiDoubleElement(
                                            key='upskin_hatchFill_incrementAngle',
                                            unit="°",
                                            label="Rotation increment angle",
                                        ),
                                        ui_model.UiCheckBoxElement(
                                            key='upskin_hatchFill_shift_enabled',
                                            label="Shift",
                                        ),
                                    ),
                                ),
                                ui_model.UiGroupElement(
                                    label="Cross fill",
                                    elements=(
                                        ui_model.UiDoubleElement(
                                            key='upskin_crossFill_hatchDistance',
                                            unit="mm",
                                            label="Distance",
                                        ),
                                        ui_model.UiComboBoxElement(
                                            key='upskin_crossFill_sorting',
                                            label="Order",
                                            selection_items=(
                                                ui_model.SelectionItem(id='ZigZag', display_value="ZigZag"),
                                                ui_model.SelectionItem(id='ZigZig', display_value="ZigZig"),
                                                ui_model.SelectionItem(id='Optimized', display_value="Optimized sorting"),
                                            ),
                                        ),
                                        ui_model.UiDoubleElement(
                                            key='upskin_crossFill_angle',
                                            unit="°",
                                            label="Rotation start angle",
                                        ),
                                        ui_model.UiDoubleElement(
                                            key='upskin_crossFill_incrementAngle',
                                            unit="°",
                                            label="Rotation increment angle",
                                        ),
                                        ui_model.UiCheckBoxElement(
                                            key='upskin_crossFill_shift_enabled',
                                            label="Shift",
                                        ),
                                    ),
                                ),
                            ),
                        ),
                        ui_model.UiGroupElement(
                            label="Stripe fill",
                            elements=(
                                ui_model.UiDoubleElement(
                                    key='upskin_stripeFill_hatchDistance',
                                    unit="mm",
                                    label="Hatch distance",
                                ),
                                ui_model.UiDoubleElement(
                                    key='upskin_stripeFill_patternSize',
                                    unit="mm",
                                    label="Stripe size",
                                ),
                                ui_model.UiDoubleElement(
                                    key='upskin_stripeFill_patternOffset',
                                    unit="mm",
                                    label="Stripe offset",
                                ),
                                ui_model.UiComboBoxElement(
                                    key='upskin_stripeFill_sorting',
                                    label="Hatch sorting",
                                    selection_items=(
                                        ui_model.SelectionItem(id='ZigZag', display_value="ZigZag"),
                                        ui_model.SelectionItem(id='ZigZig', display_value="ZigZig"),
                                        ui_model.SelectionItem(id='Optimized', display_value="Optimized sorting"),
                                    ),
                                ),
                                ui_model.UiDoubleElement(
                                    key='upskin_stripeFill_angle',
                                    unit="°",
                                    label="Rotation start angle",
                                ),
                                ui_model.UiDoubleElement(
                                    key='upskin_stripeFill_incrementAngle',
                                    unit="°",
                                    label="Rotation increment",
                                ),
                                ui_model.UiCheckBoxElement(
                                    key='upskin_stripeFill_shift_enabled',
                                    label="Shift",
                                ),
                                ui_model.UiCheckBoxElement(
                                    key='upskin_stripeFill_shortVectorOptimization_enabled',
                                    label="Short vector optimization",
                                ),
                                ui_model.UiDoubleElement(
                                    key='upskin_stripeFill_shortVectorOptimization_thresholdLength',
                                    unit="mm",
                                    label="Merge length",
                                ),
                            ),
                        ),
                        ui_model.UiGroupElement(
                            label="Chess fill",
                            elements=(
                                ui_model.UiDoubleElement(
                                    key='upskin_chessFill_hatchDistance',
                                    unit="mm",
                                    label="Hatch distance",
                                ),
                                ui_model.UiDoubleElement(
                                    key='upskin_chessFill_patternSizeX',
                                    unit="mm",
                                    label="Size X",
                                ),
                                ui_model.UiDoubleElement(
                                    key='upskin_chessFill_patternSizeY',
                                    unit="mm",
                                    label="Size Y",
                                ),
                                ui_model.UiDoubleElement(
                                    key='upskin_chessFill_patternOffset',
                                    unit="mm",
                                    label="Field offset",
                                ),
                                ui_model.UiComboBoxElement(
                                    key='upskin_chessFill_sorting',
                                    label="Hatch sorting",
                                    selection_items=(
                                        ui_model.SelectionItem(id='ZigZag', display_value="ZigZag"),
                                        ui_model.SelectionItem(id='ZigZig', display_value="ZigZig"),
                                        ui_model.SelectionItem(id='Optimized', display_value="Optimized sorting"),
                                    ),
                                ),
                                ui_model.UiDoubleElement(
                                    key='upskin_chessFill_startAngle',
                                    unit="°",
                                    label="Rotation start angle",
                                ),
                                ui_model.UiDoubleElement(
                                    key='upskin_chessFill_incrementAngle',
                                    unit="°",
                                    label="Rotation increment",
                                ),
                                ui_model.UiIntElement(
                                    key='upskin_chessFill_shift',
                                    label="Shift factor",
                                ),
                                ui_model.UiComboBoxElement(
                                    key='upskin_chessFill_orientation',
                                    label="Filling orientation",
                                    selection_items=(
                                        ui_model.SelectionItem(id='NinetyZero', display_value=u"90°/0°"),
                                        ui_model.SelectionItem(id='ZeroNinety', display_value=u"0°/90°"),
                                        ui_model.SelectionItem(id='NinetyNinety', display_value=u"90°/90°"),
                                        ui_model.SelectionItem(id='ZeroZero', display_value=u"0°/0°"),
                                    ),
                                ),
                                ui_model.UiComboBoxElement(
                                    key='upskin_chessFill_order',
                                    label="Field output order",
                                    selection_items=(
                                        ui_model.SelectionItem(id='FieldBased', display_value="Field based"),
                                        ui_model.SelectionItem(id='LineBased', display_value="Line based"),
                                        ui_model.SelectionItem(id='In2Out', display_value="In2Out"),
                                        ui_model.SelectionItem(id='Out2In', display_value="Out2In"),
                                    ),
                                ),
                                ui_model.UiCheckBoxElement(
                                    key='upskin_chessFill_smallAreaOptimization_enabled',
                                    label="Small area optimization",
                                ),
                                ui_model.UiDoubleElement(
                                    key='upskin_chessFill_minimalFieldSize',
                                    unit="mm",
                                    label="Minimal field size",
                                ),
                            ),
                        ),
                    ),
                ),
            ),
        ),
        # Inskin
        ui_model.UiGroupElement(
            label="Inskin",
            elements=(
                ui_model.UiGroupElement(
                    label="Filling",
                    elements=(
                        ui_model.UiDoubleElement(
                            key='inskin_fill_offset',
                            unit="mm",
                            label="Offset",
                            description="Defines by how much the zone is reduced (positive values) or enlarged (negative values) compared to the initially calculated skin size.",
                        ),
                        ui_model.UiComboBoxElement(
                            key='inskin_fill_pattern',
                            label="Pattern",
                            description="Select a fill pattern (no pattern, stripe).",
                            selection_items=(
                                ui_model.SelectionItem(id='NoPattern', display_value="No pattern"),
                                ui_model.SelectionItem(id='Stripe', display_value="Stripe"),
                                ui_model.SelectionItem(id='Chess', display_value="Chess"),
                            ),
                        ),
                        ui_model.UiGroupElement(
                            label="No pattern",
                            elements=(
                                ui_model.UiComboBoxElement(
                                    key='inskin_fill_pattern_noPattern',
                                    label="Hatch style",
                                    description="Select a hatch style (single, cross, offset).",
                                    selection_items=(
                                        ui_model.SelectionItem(id='Hatch', display_value="Single"),
                                        ui_model.SelectionItem(id='Cross', display_value="Cross"),
                                    ),
                                ),
                                ui_model.UiGroupElement(
                                    label="Hatch fill",
                                    elements=(
                                        ui_model.UiDoubleElement(
                                            key='inskin_hatchFill_hatchDistance',
                                            unit="mm",
                                            label="Distance",
                                        ),
                                        ui_model.UiComboBoxElement(
                                            key='inskin_hatchFill_sorting',
                                            label="Order",
                                            selection_items=(
                                                ui_model.SelectionItem(id='ZigZag', display_value="ZigZag"),
                                                ui_model.SelectionItem(id='ZigZig', display_value="ZigZig"),
                                                ui_model.SelectionItem(id='Optimized', display_value="Optimized sorting"),
                                            ),
                                        ),
                                        ui_model.UiDoubleElement(
                                            key='inskin_hatchFill_angle',
                                            unit="°",
                                            label="Rotation start angle",
                                        ),
                                        ui_model.UiDoubleElement(
                                            key='inskin_hatchFill_incrementAngle',
                                            unit="°",
                                            label="Rotation increment angle",
                                        ),
                                        ui_model.UiCheckBoxElement(
                                            key='inskin_hatchFill_shift_enabled',
                                            label="Shift",
                                        ),
                                    ),
                                ),
                                ui_model.UiGroupElement(
                                    label="Cross fill",
                                    elements=(
                                        ui_model.UiDoubleElement(
                                            key='inskin_crossFill_hatchDistance',
                                            unit="mm",
                                            label="Distance",
                                        ),
                                        ui_model.UiComboBoxElement(
                                            key='inskin_crossFill_sorting',
                                            label="Order",
                                            selection_items=(
                                                ui_model.SelectionItem(id='ZigZag', display_value="ZigZag"),
                                                ui_model.SelectionItem(id='ZigZig', display_value="ZigZig"),
                                                ui_model.SelectionItem(id='Optimized', display_value="Optimized sorting"),
                                            ),
                                        ),
                                        ui_model.UiDoubleElement(
                                            key='inskin_crossFill_angle',
                                            unit="°",
                                            label="Rotation start angle",
                                        ),
                                        ui_model.UiDoubleElement(
                                            key='inskin_crossFill_incrementAngle',
                                            unit="°",
                                            label="Rotation increment angle",
                                        ),
                                        ui_model.UiCheckBoxElement(
                                            key='inskin_crossFill_shift_enabled',
                                            label="Shift",
                                        ),
                                    ),
                                ),
                            ),
                        ),
                        ui_model.UiGroupElement(
                            label="Stripe fill",
                            elements=(
                                ui_model.UiDoubleElement(
                                    key='inskin_stripeFill_hatchDistance',
                                    unit="mm",
                                    label="Hatch distance",
                                ),
                                ui_model.UiDoubleElement(
                                    key='inskin_stripeFill_patternSize',
                                    unit="mm",
                                    label="Stripe size",
                                ),
                                ui_model.UiDoubleElement(
                                    key='inskin_stripeFill_patternOffset',
                                    unit="mm",
                                    label="Stripe offset",
                                ),
                                ui_model.UiComboBoxElement(
                                    key='inskin_stripeFill_sorting',
                                    label="Hatch sorting",
                                    selection_items=(
                                        ui_model.SelectionItem(id='ZigZag', display_value="ZigZag"),
                                        ui_model.SelectionItem(id='ZigZig', display_value="ZigZig"),
                                        ui_model.SelectionItem(id='Optimized', display_value="Optimized sorting"),
                                    ),
                                ),
                                ui_model.UiDoubleElement(
                                    key='inskin_stripeFill_angle',
                                    unit="°",
                                    label="Rotation start angle",
                                ),
                                ui_model.UiDoubleElement(
                                    key='inskin_stripeFill_incrementAngle',
                                    unit="°",
                                    label="Rotation increment",
                                ),
                                ui_model.UiCheckBoxElement(
                                    key='inskin_stripeFill_shift_enabled',
                                    label="Shift",
                                ),
                                ui_model.UiCheckBoxElement(
                                    key='inskin_stripeFill_shortVectorOptimization_enabled',
                                    label="Short vector optimization",
                                ),
                                ui_model.UiDoubleElement(
                                    key='inskin_stripeFill_shortVectorOptimization_thresholdLength',
                                    unit="mm",
                                    label="Merge length",
                                ),
                            ),
                        ),
                        ui_model.UiGroupElement(
                            label="Chess fill",
                            elements=(
                                ui_model.UiDoubleElement(
                                    key='inskin_chessFill_hatchDistance',
                                    unit="mm",
                                    label="Hatch distance",
                                ),
                                ui_model.UiDoubleElement(
                                    key='inskin_chessFill_patternSizeX',
                                    unit="mm",
                                    label="Size X",
                                ),
                                ui_model.UiDoubleElement(
                                    key='inskin_chessFill_patternSizeY',
                                    unit="mm",
                                    label="Size Y",
                                ),
                                ui_model.UiDoubleElement(
                                    key='inskin_chessFill_patternOffset',
                                    unit="mm",
                                    label="Field offset",
                                ),
                                ui_model.UiComboBoxElement(
                                    key='inskin_chessFill_sorting',
                                    label="Hatch sorting",
                                    selection_items=(
                                        ui_model.SelectionItem(id='ZigZag', display_value="ZigZag"),
                                        ui_model.SelectionItem(id='ZigZig', display_value="ZigZig"),
                                        ui_model.SelectionItem(id='Optimized', display_value="Optimized sorting"),
                                    ),
                                ),
                                ui_model.UiDoubleElement(
                                    key='inskin_chessFill_startAngle',
                                    unit="°",
                                    label="Rotation start angle",
                                ),
                                ui_model.UiDoubleElement(
                                    key='inskin_chessFill_incrementAngle',
                                    unit="°",
                                    label="Rotation increment",
                                ),
                                ui_model.UiIntElement(
                                    key='inskin_chessFill_shift',
                                    label="Shift factor",
                                ),
                                ui_model.UiComboBoxElement(
                                    key='inskin_chessFill_orientation',
                                    label="Filling orientation",
                                    selection_items=(
                                        ui_model.SelectionItem(id='NinetyZero', display_value=u"90°/0°"),
                                        ui_model.SelectionItem(id='ZeroNinety', display_value=u"0°/90°"),
                                        ui_model.SelectionItem(id='NinetyNinety', display_value=u"90°/90°"),
                                        ui_model.SelectionItem(id='ZeroZero', display_value=u"0°/0°"),
                                    ),
                                ),
                                ui_model.UiComboBoxElement(
                                    key='inskin_chessFill_order',
                                    label="Field output order",
                                    selection_items=(
                                        ui_model.SelectionItem(id='FieldBased', display_value="Field based"),
                                        ui_model.SelectionItem(id='LineBased', display_value="Line based"),
                                        ui_model.SelectionItem(id='In2Out', display_value="In2Out"),
                                        ui_model.SelectionItem(id='Out2In', display_value="Out2In"),
                                    ),
                                ),
                                ui_model.UiCheckBoxElement(
                                    key='inskin_chessFill_smallAreaOptimization_enabled',
                                    label="Small area optimization",
                                ),
                                ui_model.UiDoubleElement(
                                    key='inskin_chessFill_minimalFieldSize',
                                    unit="mm",
                                    label="Minimal field size",
                                ),
                            ),
                        ),
                    ),
                ),
            ),
        ),
        # Downskin
        ui_model.UiToggleElement(
            key='downskin_enabled',
            label="Downskin",
            description="If enabled, the bottom layers of a part would be treated as a separate zone - Downskin.",
        ),
        ui_model.UiGroupElement(
            label="",
            elements=(
                ui_model.UiGroupElement(
                    label="Skin generation",
                    elements=(
                        ui_model.UiIntElement(
                            key='downskin_count',
                            label="Number of layers",
                            description="It defines how deep (how many layers) the Down Skin treatment will penetrate into the part.",
                        ),
                        ui_model.UiDoubleElement(
                            key='downskin_overlap_transition_area',
                            unit="mm",
                            label="Overlap transition area",
                            description="The Down Skin area will be enlarged into the In Skin area. In this area both Down Skin and In Skin hatches are overlapping. This ensures a solid lamination of the Down Skin and In Skin areas.",
                        ),
                        ui_model.UiDoubleElement(
                            key='downskin_offset_transition_area',
                            unit="mm",
                            label="Offset transition area",
                            description="The Down Skin area will be enlarged into the In Skin area. In Skins will be removed from this area to become Down Skin area only.",
                        ),
                        ui_model.UiDoubleElement(
                            key='downskin_tolerance',
                            unit="mm",
                            label="Area tolerance",
                            description="It is used to limit and enhance the calculation of the Down Skin Area. It filters out narrow sections regardless of the fact that single vectors may fit into the calculated area.",
                        ),
                    ),
                ),
                ui_model.UiGroupElement(
                    label="Filling",
                    elements=(
                        ui_model.UiDoubleElement(
                            key='downskin_fill_offset',
                            unit="mm",
                            label="Offset",
                            description="Defines by how much the zone is reduced (positive values) or enlarged (negative values) compared to the initially calculated skin size.",
                        ),
                        ui_model.UiComboBoxElement(
                            key='downskin_fill_pattern',
                            label="Pattern",
                            description="Select a fill pattern (no pattern, stripe).",
                            selection_items=(
                                ui_model.SelectionItem(id='NoPattern', display_value="No pattern"),
                                ui_model.SelectionItem(id='Stripe', display_value="Stripe"),
                                ui_model.SelectionItem(id='Chess', display_value="Chess"),
                            ),
                        ),
                        ui_model.UiGroupElement(
                            label="No pattern",
                            elements=(
                                ui_model.UiComboBoxElement(
                                    key='downskin_fill_pattern_noPattern',
                                    label="Hatch style",
                                    description="Select a hatch style (single, cross, offset).",
                                    selection_items=(
                                        ui_model.SelectionItem(id='Hatch', display_value="Single"),
                                        ui_model.SelectionItem(id='Cross', display_value="Cross"),
                                    ),
                                ),
                                ui_model.UiGroupElement(
                                    label="Hatch fill",
                                    elements=(
                                        ui_model.UiDoubleElement(
                                            key='downskin_hatchFill_hatchDistance',
                                            unit="mm",
                                            label="Distance",
                                        ),
                                        ui_model.UiComboBoxElement(
                                            key='downskin_hatchFill_sorting',
                                            label="Order",
                                            selection_items=(
                                                ui_model.SelectionItem(id='ZigZag', display_value="ZigZag"),
                                                ui_model.SelectionItem(id='ZigZig', display_value="ZigZig"),
                                                ui_model.SelectionItem(id='Optimized', display_value="Optimized sorting"),
                                            ),
                                        ),
                                        ui_model.UiDoubleElement(
                                            key='downskin_hatchFill_angle',
                                            unit="°",
                                            label="Rotation start angle",
                                        ),
                                        ui_model.UiDoubleElement(
                                            key='downskin_hatchFill_incrementAngle',
                                            unit="°",
                                            label="Rotation increment angle",
                                        ),
                                        ui_model.UiCheckBoxElement(
                                            key='downskin_hatchFill_shift_enabled',
                                            label="Shift",
                                        ),
                                    ),
                                ),
                                ui_model.UiGroupElement(
                                    label="Cross fill",
                                    elements=(
                                        ui_model.UiDoubleElement(
                                            key='downskin_crossFill_hatchDistance',
                                            unit="mm",
                                            label="Distance",
                                        ),
                                        ui_model.UiComboBoxElement(
                                            key='downskin_crossFill_sorting',
                                            label="Order",
                                            selection_items=(
                                                ui_model.SelectionItem(id='ZigZag', display_value="ZigZag"),
                                                ui_model.SelectionItem(id='ZigZig', display_value="ZigZig"),
                                                ui_model.SelectionItem(id='Optimized', display_value="Optimized sorting"),
                                            ),
                                        ),
                                        ui_model.UiDoubleElement(
                                            key='downskin_crossFill_angle',
                                            unit="°",
                                            label="Rotation start angle",
                                        ),
                                        ui_model.UiDoubleElement(
                                            key='downskin_crossFill_incrementAngle',
                                            unit="°",
                                            label="Rotation increment angle",
                                        ),
                                        ui_model.UiCheckBoxElement(
                                            key='downskin_crossFill_shift_enabled',
                                            label="Shift",
                                        ),
                                    ),
                                ),
                            ),
                        ),
                        ui_model.UiGroupElement(
                            label="Stripe fill",
                            elements=(
                                ui_model.UiDoubleElement(
                                    key='downskin_stripeFill_hatchDistance',
                                    unit="mm",
                                    label="Hatch distance",
                                ),
                                ui_model.UiDoubleElement(
                                    key='downskin_stripeFill_patternSize',
                                    unit="mm",
                                    label="Stripe size",
                                ),
                                ui_model.UiDoubleElement(
                                    key='downskin_stripeFill_patternOffset',
                                    unit="mm",
                                    label="Stripe offset",
                                ),
                                ui_model.UiComboBoxElement(
                                    key='downskin_stripeFill_sorting',
                                    label="Hatch sorting",
                                    selection_items=(
                                        ui_model.SelectionItem(id='ZigZag', display_value="ZigZag"),
                                        ui_model.SelectionItem(id='ZigZig', display_value="ZigZig"),
                                        ui_model.SelectionItem(id='Optimized', display_value="Optimized sorting"),
                                    ),
                                ),
                                ui_model.UiDoubleElement(
                                    key='downskin_stripeFill_angle',
                                    unit="°",
                                    label="Rotation start angle",
                                ),
                                ui_model.UiDoubleElement(
                                    key='downskin_stripeFill_incrementAngle',
                                    unit="°",
                                    label="Rotation increment",
                                ),
                                ui_model.UiCheckBoxElement(
                                    key='downskin_stripeFill_shift_enabled',
                                    label="Shift",
                                ),
                                ui_model.UiCheckBoxElement(
                                    key='downskin_stripeFill_shortVectorOptimization_enabled',
                                    label="Short vector optimization",
                                ),
                                ui_model.UiDoubleElement(
                                    key='downskin_stripeFill_shortVectorOptimization_thresholdLength',
                                    unit="mm",
                                    label="Merge length",
                                ),
                            ),
                        ),
                        ui_model.UiGroupElement(
                            label="Chess fill",
                            elements=(
                                ui_model.UiDoubleElement(
                                    key='downskin_chessFill_hatchDistance',
                                    unit="mm",
                                    label="Hatch distance",
                                ),
                                ui_model.UiDoubleElement(
                                    key='downskin_chessFill_patternSizeX',
                                    unit="mm",
                                    label="Size X",
                                ),
                                ui_model.UiDoubleElement(
                                    key='downskin_chessFill_patternSizeY',
                                    unit="mm",
                                    label="Size Y",
                                ),
                                ui_model.UiDoubleElement(
                                    key='downskin_chessFill_patternOffset',
                                    unit="mm",
                                    label="Field offset",
                                ),
                                ui_model.UiComboBoxElement(
                                    key='downskin_chessFill_sorting',
                                    label="Hatch sorting",
                                    selection_items=(
                                        ui_model.SelectionItem(id='ZigZag', display_value="ZigZag"),
                                        ui_model.SelectionItem(id='ZigZig', display_value="ZigZig"),
                                        ui_model.SelectionItem(id='Optimized', display_value="Optimized sorting"),
                                    ),
                                ),
                                ui_model.UiDoubleElement(
                                    key='downskin_chessFill_startAngle',
                                    unit="°",
                                    label="Rotation start angle",
                                ),
                                ui_model.UiDoubleElement(
                                    key='downskin_chessFill_incrementAngle',
                                    unit="°",
                                    label="Rotation increment",
                                ),
                                ui_model.UiIntElement(
                                    key='downskin_chessFill_shift',
                                    label="Shift factor",
                                ),
                                ui_model.UiComboBoxElement(
                                    key='downskin_chessFill_orientation',
                                    label="Filling orientation",
                                    selection_items=(
                                        ui_model.SelectionItem(id='NinetyZero', display_value=u"90°/0°"),
                                        ui_model.SelectionItem(id='ZeroNinety', display_value=u"0°/90°"),
                                        ui_model.SelectionItem(id='NinetyNinety', display_value=u"90°/90°"),
                                        ui_model.SelectionItem(id='ZeroZero', display_value=u"0°/0°"),
                                    ),
                                ),
                                ui_model.UiComboBoxElement(
                                    key='downskin_chessFill_order',
                                    label="Field output order",
                                    selection_items=(
                                        ui_model.SelectionItem(id='FieldBased', display_value="Field based"),
                                        ui_model.SelectionItem(id='LineBased', display_value="Line based"),
                                        ui_model.SelectionItem(id='In2Out', display_value="In2Out"),
                                        ui_model.SelectionItem(id='Out2In', display_value="Out2In"),
                                    ),
                                ),
                                ui_model.UiCheckBoxElement(
                                    key='downskin_chessFill_smallAreaOptimization_enabled',
                                    label="Small area optimization",
                                ),
                                ui_model.UiDoubleElement(
                                    key='downskin_chessFill_minimalFieldSize',
                                    unit="mm",
                                    label="Minimal field size",
                                ),
                            ),
                        ),
                    ),
                ),
            ),
        ),
        ui_model.UiGroupElement(
            label="Support",
            elements=(
                ui_model.UiGroupElement(
                label="Border",
                elements=(
                    ui_model.UiDoubleElement(
                        key='supports_border_offset',
                        unit="mm",
                        label="Beam compensation",
                        description="Determines an offset between the original slice contour and the outermost border.",
                    ),
                ),
            ),
            ui_model.UiGroupElement(
                label="Filling",
                elements=(
                    ui_model.UiDoubleElement(
                        key='supports_fill_offset',
                        unit="mm",
                        label="Offset",
                        description="Defines by how much the fill area is reduced (positive values) or enlarged (negative values) compared to the border.",
                    ),
                    ui_model.UiDoubleElement(
                        key='supports_hatchFill_hatchDistance',
                        unit="mm",
                        label="Distance",
                    ),
                    ui_model.UiDoubleElement(
                        key='supports_hatchFill_angle',
                        unit="°",
                        label="Rotation start angle",
                    ),
                    ui_model.UiDoubleElement(
                        key='supports_hatchFill_incrementAngle',
                        unit="°",
                        label="Rotation increment angle",
                    ),
                ),
            ),
        ),
        ),
        ui_model.UiGroupElement(
            label="Scanning",
            elements=(
                ui_model.UiGroupElement(
                    label="",
                    elements=(
                        ui_model.UiTableElement(
                            key='scanning_table',
                            label="",
                            columns=(
                                ui_model.UiComboBoxColumnElement(
                                    key='entity',
                                    label="Scanning type",
                                    selection_items=(
                                        ui_model.SelectionItem(id='UpskinBorder', display_value="Upskin | Border"),
                                        ui_model.SelectionItem(id='UpskinHatching', display_value="Upskin | Hatching"),

                                        ui_model.SelectionItem(id='InskinBorder', display_value="Inskin | Border"),
                                        ui_model.SelectionItem(id='InskinFollowingBorder', display_value="Inskin | Following border"),
                                        ui_model.SelectionItem(id='InskinHatching', display_value="Inskin | Hatching"),

                                        ui_model.SelectionItem(id='DownskinBorder', display_value="Downskin | Border"),
                                        ui_model.SelectionItem(id='DownskinHatching', display_value="Downskin | Hatching"),

                                        ui_model.SelectionItem(id='SolidSupportBorder', display_value="Solid support | Border"),
                                        ui_model.SelectionItem(id='SolidSupportHatching', display_value="Solid support | Hatching"),

                                        ui_model.SelectionItem(id='NonSolidSupport', display_value="Non-solid support"),
                                    ),
                                    is_read_only=True,
                                ),
                                ui_model.UiDoubleColumnElement(
                                    key='scan_power',
                                    unit="W",
                                    label="Power",
                                ),
                                ui_model.UiDoubleColumnElement(
                                    key='scan_speed',
                                    unit="mm/sec",
                                    label="Speed",
                                ),
                                ui_model.UiDoubleColumnElement(
                                    key='scan_diameter',
                                    unit="mm",
                                    label="Diameter",
                                ),
                            ),
                            is_rows_count_fixed=True,
                            has_draggable_rows=False,
                        ),
                    ),
                ),
            ),
        ),
    ),
)

MAPPING = ui_model.UiMapping(
    layout=ui_model.UiProfileEditorLayout(
        settings=ui_model.UiLayoutSettings(
            decimal_places=4,
        ),
        tabs=(
            ui_model.UiTab(
                label="Platform",
                strategy=ui_model.UiStrategyLayout(set_def_name=p.LmPlatformStrategy.__name__),
                profiles=(),
            ),
            ui_model.UiTab(
                label="Part",
                strategy=ui_model.UiStrategyLayout(set_def_name=p.LmPartStrategy.__name__),
                profiles=(),
            ),
        ),
    ),
    profiles=(
        UI_JOB,
        UI_PLATFORM_STRATEGY,
        UI_PART_STRATEGY,
    ),
)

MODEL = ui_model.UiModel(
    name='SampleLM',
    version='1.2.0',
    ui_mapping=MAPPING,
)
