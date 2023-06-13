from __future__ import annotations
import enum, typing, uuid
from bpparameter import meta_model

ZERO_UUID = uuid.UUID(hex='00000000-0000-0000-0000-000000000000')

class LmBuildOrderMode(str, enum.Enum):
    value: str
    REGION = 'Region'
    PLATFORM = 'Platform'

class LmVectorTypeOrderType(str, enum.Enum):
    value: str
    DOWNSKIN_BORDER = 'DownskinBorder'
    DOWNSKIN_HATCHING = 'DownskinHatching'

    INSKIN_BORDER = 'InskinBorder'
    INSKIN_FOLLOWING_BORDER = 'InskinFollowingBorder'
    INSKIN_HATCHING = 'InskinHatching'

    UPSKIN_BORDER = 'UpskinBorder'
    UPSKIN_HATCHING = 'UpskinHatching'

    SOLID_SUPPORT_BORDER = 'SolidSupportBorder'
    SOLID_SUPPORT_HATCHING = 'SolidSupportHatching'

    NON_SOLID_SUPPORT = 'NonSolidSupport'

class LmVectorTypeOrderRecord(typing.NamedTuple):
    vector_type: LmVectorTypeOrderType = LmVectorTypeOrderType.INSKIN_HATCHING

class LogLevel(str, enum.Enum):
    value: str
    INFO = 'Info'
    DEBUG = 'Debug'
    WARN = 'Warn'
    ERROR = 'Error'

class ZChunkStrategy(str, enum.Enum):
    value: str
    DISABLE = 'Disable'
    LAYERS_PER_ZCHUNK = 'LayersPerZChunk'
    DEBUG_SLICES = 'DebugSlices'

class LmPlatformStrategy(typing.NamedTuple):

    ### ADVANCED ###

    log_level: LogLevel = LogLevel.DEBUG

    # Enable multiprocessing by default
    # Can be disabled to investigate bugs
    multiprocessing: bool = True
    multiprocessing_max_workers: int = 0
    multiprocessing_max_concurrency: int = 32

    # ZChunk strategy and debugging
    zchunk_strategy: ZChunkStrategy = ZChunkStrategy.LAYERS_PER_ZCHUNK
    layers_per_zchunk: int = 256
    chunk_z_min: float = 0.0
    chunk_z_max: float = 1.0

    ### SORTING ###

    sort_buildOrderMode: LmBuildOrderMode = LmBuildOrderMode.REGION
    sort_vectorTypeOrder: typing.Tuple[LmVectorTypeOrderRecord, ...] = (
        LmVectorTypeOrderRecord(LmVectorTypeOrderType.DOWNSKIN_BORDER),
        LmVectorTypeOrderRecord(LmVectorTypeOrderType.DOWNSKIN_HATCHING),

        LmVectorTypeOrderRecord(LmVectorTypeOrderType.INSKIN_BORDER),
        LmVectorTypeOrderRecord(LmVectorTypeOrderType.INSKIN_FOLLOWING_BORDER),
        LmVectorTypeOrderRecord(LmVectorTypeOrderType.INSKIN_HATCHING),

        LmVectorTypeOrderRecord(LmVectorTypeOrderType.UPSKIN_BORDER),
        LmVectorTypeOrderRecord(LmVectorTypeOrderType.UPSKIN_HATCHING),

        LmVectorTypeOrderRecord(LmVectorTypeOrderType.SOLID_SUPPORT_BORDER),
        LmVectorTypeOrderRecord(LmVectorTypeOrderType.SOLID_SUPPORT_HATCHING),

        LmVectorTypeOrderRecord(LmVectorTypeOrderType.NON_SOLID_SUPPORT),
    )

    # GasFlow parameters
    gasFlow_enable: bool = True
    gasFlow_group_enable: bool = False

    ### SLICING ###

    slice_thickness: float = 0.1

    fix_gapFill_enable: bool = False
    fix_gapFill_maxSize: float = 0.1

    fix_unify_enable: bool = True
    fix_unify_mergeSize: float = 0.0

    optimize_pointReduction_enable: bool = False
    optimize_pointReduction_tolerance: float = 0.01

    optimize_contourFilter_enable: bool = False
    optimize_contourFilter_minLengthInnerClosed: float = 0.01
    optimize_contourFilter_minLengthOuterClosed: float = 0.01

    # Region detection may be flaky
    # This setting inflates the reference contours to make detection less sensitive
    regionDetection_inflate: float = 0.0

    # Flat buffers
    flat_buffers_enable: bool = False

    # Platform preview
    platform_preview_enable: bool = False

    @staticmethod
    def validation_rules() -> typing.Mapping[str, meta_model.ValidationRule]:
        return {
            'slice_thickness': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'fix_gapFill_maxSize': meta_model.DoubleValidationRule(min=0.0),
            'fix_unify_mergeSize': meta_model.DoubleValidationRule(min=0.0),
            'optimize_pointReduction_tolerance': meta_model.DoubleValidationRule(min=0.0),
            'optimize_contourFilter_minLengthInnerClosed': meta_model.DoubleValidationRule(min=0.0),
            'optimize_contourFilter_minLengthOuterClosed': meta_model.DoubleValidationRule(min=0.0),
            'regionDetection_inflate': meta_model.DoubleValidationRule(min = 0.0),
        }

    @staticmethod
    def triggers() -> typing.Mapping[str, meta_model.Trigger]:
        optimize_pointReduction_enable = meta_model.KeyTrigger('optimize_pointReduction_enable', True)
        optimize_contourFilter_enable = meta_model.KeyTrigger('optimize_contourFilter_enable', True)
        fix_gapFill_enable = meta_model.KeyTrigger('fix_gapFill_enable', True)
        fix_unify_enable = meta_model.KeyTrigger('fix_unify_enable', True)
        zchunk_strategy_layers_per_zchunk = meta_model.KeyTrigger('zchunk_strategy', 'LayersPerZChunk')
        zchunk_strategy_debug_slices = meta_model.KeyTrigger('zchunk_strategy', 'DebugSlices')
        return {
            'fix_gapFill_maxSize': fix_gapFill_enable,
            'fix_unify_mergeSize': fix_unify_enable,
            'optimize_pointReduction_tolerance': optimize_pointReduction_enable,
            'optimize_contourFilter_minLengthInnerClosed': optimize_contourFilter_enable,
            'optimize_contourFilter_minLengthOuterClosed': optimize_contourFilter_enable,
            'layers_per_zchunk': zchunk_strategy_layers_per_zchunk,
            'chunk_z_min': zchunk_strategy_debug_slices,
            'chunk_z_max': zchunk_strategy_debug_slices,
        }

PLATFORM_STRATEGY = LmPlatformStrategy()

class BorderOffset(typing.NamedTuple):
    border_offset: float = 0.0

    @staticmethod
    def validation_rules() -> typing.Mapping[str, meta_model.ValidationRule]:
        return {
            'border_offset': meta_model.DoubleValidationRule(min=0.0),
        }

class LmStartPointRelocationType(str, enum.Enum):
    value: str
    NONE = 'None'
    RANDOM = 'Random'

class LmFillPattern(str, enum.Enum):
    value: str
    NO_PATTERN = 'NoPattern'
    STRIPE = 'Stripe'
    CHESS = 'Chess'

class LmFillPatternNoPattern(str, enum.Enum):
    value: str
    HATCH = 'Hatch'
    CROSS = 'Cross'

class LmNoPatternHatchSorting(str, enum.Enum):
    value: str
    ZIG_ZAG = 'ZigZag'
    ZIG_ZIG = 'ZigZig'
    OPTIMIZED = 'Optimized'

class LmChessFillOrientation(str, enum.Enum):
    value: str
    NINETY_ZERO = 'NinetyZero'
    ZERO_NINETY = 'ZeroNinety'
    NINETY_NINETY = 'NinetyNinety'
    ZERO_ZERO = 'ZeroZero'

class LmChessFillOrder(str, enum.Enum):
    value: str
    LINE_BASED = 'LineBased'
    FIELD_BASED = 'FieldBased'
    IN2OUT = 'In2Out'
    OUT2IN = 'Out2In'

class LmFillingEntity(str, enum.Enum):
    DOWNSKIN = 'Downskin'
    INSKIN = 'Inskin'
    UPSKIN = 'Upskin'

class LmFilling(typing.NamedTuple):
    entity: LmFillingEntity = LmFillingEntity.INSKIN

    fill_pattern: LmFillPattern = LmFillPattern.NO_PATTERN
    fill_pattern_noPattern: LmFillPatternNoPattern = LmFillPatternNoPattern.HATCH
    fill_offset: float = 0.05

    # Single (hatch) fill
    hatchFill_hatchDistance: float = 1.0
    hatchFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    hatchFill_angle: float = 0.0
    hatchFill_incrementAngle: float = 67.0
    hatchFill_shift_enabled: bool = True

    # Cross fill
    crossFill_hatchDistance: float = 0.1
    crossFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    crossFill_angle: float = 0.0
    crossFill_incrementAngle: float = 67.0
    crossFill_shift_enabled: bool = True

    # Chess fill
    chessFill_hatchDistance: float = 0.05
    chessFill_patternSizeX: float = 2.0
    chessFill_patternSizeY: float = 2.0
    chessFill_patternOffset: float = 0.05
    chessFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    chessFill_startAngle: float = 0.0
    chessFill_incrementAngle: float = 67.0
    chessFill_shift: int = 1
    chessFill_orientation: LmChessFillOrientation = LmChessFillOrientation.NINETY_ZERO
    chessFill_order: LmChessFillOrder = LmChessFillOrder.FIELD_BASED
    chessFill_smallAreaOptimization_enabled: bool = False
    chessFill_minimalFieldSize: float = 1.0

    # Stripe fill
    stripeFill_hatchDistance: float = 0.05
    stripeFill_patternSize: float = 10.0
    stripeFill_patternOffset: float = 0.05
    stripeFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    stripeFill_angle: float = 0.0
    stripeFill_incrementAngle: float = 67.0
    stripeFill_shift_enabled: bool = True
    stripeFill_shortVectorOptimization_enabled: bool = False
    stripeFill_shortVectorOptimization_thresholdLength: float = 1.0

class LmScanningEntity(str, enum.Enum):
    value: str
    DOWNSKIN_BORDER = 'DownskinBorder'
    DOWNSKIN_HATCHING = 'DownskinHatching'

    INSKIN_BORDER = 'InskinBorder'
    INSKIN_FOLLOWING_BORDER = 'InskinFollowingBorder'
    INSKIN_HATCHING = 'InskinHatching'

    UPSKIN_BORDER = 'UpskinBorder'
    UPSKIN_HATCHING = 'UpskinHatching'

    SOLID_SUPPORT_BORDER = 'SolidSupportBorder'
    SOLID_SUPPORT_HATCHING = 'SolidSupportHatching'

    NON_SOLID_SUPPORT = 'NonSolidSupport'

class LmScanning(typing.NamedTuple):
    scan_speed: float = 4000.0
    scan_diameter: float = 0.6
    scan_power: float = 35.0

class LmScanningRecord(typing.NamedTuple):
    entity: LmScanningEntity = LmScanningEntity.INSKIN_HATCHING
    scan_speed: float = 4000.0
    scan_diameter: float = 0.6
    scan_power: float = 35.0

    def scanning(self) -> LmScanning:
        return LmScanning(
            self.scan_speed,
            self.scan_diameter,
            self.scan_power)

class LmPartStrategy(typing.NamedTuple):
    adaptive_hatching_enabled: bool = True
    # Zoning
    border_enabled: bool = True
    border_offset: float = 0.05 # Beam compensation
    border_following: typing.Tuple[BorderOffset, ...] = ()
    border_startPointRelocation_type: LmStartPointRelocationType = LmStartPointRelocationType.RANDOM

    ##########
    # Upskin #
    ##########

    upskin_enabled: bool = True
    upskin_count: int = 1
    upskin_remelting: bool = False
    upskin_overlap_transition_area: float = 0.0
    upskin_offset_transition_area: float = 0.0
    upskin_tolerance: float = 0.25

    upskin_fill_pattern: LmFillPattern = LmFillPattern.NO_PATTERN
    upskin_fill_pattern_noPattern: LmFillPatternNoPattern = LmFillPatternNoPattern.HATCH
    upskin_fill_offset: float = 0.05

    # Single (hatch) fill
    upskin_hatchFill_hatchDistance: float = 0.05
    upskin_hatchFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    upskin_hatchFill_angle: float = 0.0
    upskin_hatchFill_incrementAngle: float = 67.0
    upskin_hatchFill_shift_enabled: bool = True

    # Cross fill
    upskin_crossFill_hatchDistance: float = 0.05
    upskin_crossFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    upskin_crossFill_angle: float = 0.0
    upskin_crossFill_incrementAngle: float = 67.0
    upskin_crossFill_shift_enabled: bool = True

    # Chess fill
    upskin_chessFill_hatchDistance: float = 0.05
    upskin_chessFill_patternSizeX: float = 2.0
    upskin_chessFill_patternSizeY: float = 2.0
    upskin_chessFill_patternOffset: float = 0.05
    upskin_chessFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    upskin_chessFill_startAngle: float = 0.0
    upskin_chessFill_incrementAngle: float = 67.0
    upskin_chessFill_shift: int = 1
    upskin_chessFill_orientation: LmChessFillOrientation = LmChessFillOrientation.NINETY_ZERO
    upskin_chessFill_order: LmChessFillOrder = LmChessFillOrder.FIELD_BASED
    upskin_chessFill_smallAreaOptimization_enabled: bool = False
    upskin_chessFill_minimalFieldSize: float = 1.0

    # Stripe fill
    upskin_stripeFill_hatchDistance: float = 0.05
    upskin_stripeFill_patternSize: float = 10.0
    upskin_stripeFill_patternOffset: float = 0.05
    upskin_stripeFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    upskin_stripeFill_angle: float = 0.0
    upskin_stripeFill_incrementAngle: float = 67.0
    upskin_stripeFill_shift_enabled: bool = True
    upskin_stripeFill_shortVectorOptimization_enabled: bool = False
    upskin_stripeFill_shortVectorOptimization_thresholdLength: float = 1.0

    def filling_upskin(self) -> LmFilling:
        return LmFilling(
            LmFillingEntity.UPSKIN,
            self.upskin_fill_pattern,
            self.upskin_fill_pattern_noPattern,
            self.upskin_fill_offset,
            self.upskin_hatchFill_hatchDistance,
            self.upskin_hatchFill_sorting,
            self.upskin_hatchFill_angle,
            self.upskin_hatchFill_incrementAngle,
            self.upskin_hatchFill_shift_enabled,
            self.upskin_crossFill_hatchDistance,
            self.upskin_crossFill_sorting,
            self.upskin_crossFill_angle,
            self.upskin_crossFill_incrementAngle,
            self.upskin_crossFill_shift_enabled,
            self.upskin_chessFill_hatchDistance,
            self.upskin_chessFill_patternSizeX,
            self.upskin_chessFill_patternSizeY,
            self.upskin_chessFill_patternOffset,
            self.upskin_chessFill_sorting,
            self.upskin_chessFill_startAngle,
            self.upskin_chessFill_incrementAngle,
            self.upskin_chessFill_shift,
            self.upskin_chessFill_orientation,
            self.upskin_chessFill_order,
            self.upskin_chessFill_smallAreaOptimization_enabled,
            self.upskin_chessFill_minimalFieldSize,
            self.upskin_stripeFill_hatchDistance,
            self.upskin_stripeFill_patternSize,
            self.upskin_stripeFill_patternOffset,
            self.upskin_stripeFill_sorting,
            self.upskin_stripeFill_angle,
            self.upskin_stripeFill_incrementAngle,
            self.upskin_stripeFill_shift_enabled,
            self.upskin_stripeFill_shortVectorOptimization_enabled,
            self.upskin_stripeFill_shortVectorOptimization_thresholdLength,
        )

    ##########
    # Inskin #
    ##########

    inskin_fill_pattern: LmFillPattern = LmFillPattern.NO_PATTERN
    inskin_fill_pattern_noPattern: LmFillPatternNoPattern = LmFillPatternNoPattern.HATCH
    inskin_fill_offset: float = 0.05

    # Single (hatch) fill
    inskin_hatchFill_hatchDistance: float = 0.05
    inskin_hatchFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    inskin_hatchFill_angle: float = 0.0
    inskin_hatchFill_incrementAngle: float = 67.0
    inskin_hatchFill_shift_enabled: bool = True

    # Cross fill
    inskin_crossFill_hatchDistance: float = 0.05
    inskin_crossFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    inskin_crossFill_angle: float = 0.0
    inskin_crossFill_incrementAngle: float = 67.0
    inskin_crossFill_shift_enabled: bool = True

    # Chess fill
    inskin_chessFill_hatchDistance: float = 0.05
    inskin_chessFill_patternSizeX: float = 2.0
    inskin_chessFill_patternSizeY: float = 2.0
    inskin_chessFill_patternOffset: float = 0.05
    inskin_chessFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    inskin_chessFill_startAngle: float = 0.0
    inskin_chessFill_incrementAngle: float = 67.0
    inskin_chessFill_shift: int = 1
    inskin_chessFill_orientation: LmChessFillOrientation = LmChessFillOrientation.NINETY_ZERO
    inskin_chessFill_order: LmChessFillOrder = LmChessFillOrder.FIELD_BASED
    inskin_chessFill_smallAreaOptimization_enabled: bool = False
    inskin_chessFill_minimalFieldSize: float = 1.0

    # Stripe fill
    inskin_stripeFill_hatchDistance: float = 0.05
    inskin_stripeFill_patternSize: float = 10.0
    inskin_stripeFill_patternOffset: float = 0.05
    inskin_stripeFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    inskin_stripeFill_angle: float = 0.0
    inskin_stripeFill_incrementAngle: float = 67.0
    inskin_stripeFill_shift_enabled: bool = True
    inskin_stripeFill_shortVectorOptimization_enabled: bool = False
    inskin_stripeFill_shortVectorOptimization_thresholdLength: float = 1.0

    def filling_inskin(self) -> LmFilling:
        return LmFilling(
            LmFillingEntity.INSKIN,
            self.inskin_fill_pattern,
            self.inskin_fill_pattern_noPattern,
            self.inskin_fill_offset,
            self.inskin_hatchFill_hatchDistance,
            self.inskin_hatchFill_sorting,
            self.inskin_hatchFill_angle,
            self.inskin_hatchFill_incrementAngle,
            self.inskin_hatchFill_shift_enabled,
            self.inskin_crossFill_hatchDistance,
            self.inskin_crossFill_sorting,
            self.inskin_crossFill_angle,
            self.inskin_crossFill_incrementAngle,
            self.inskin_crossFill_shift_enabled,
            self.inskin_chessFill_hatchDistance,
            self.inskin_chessFill_patternSizeX,
            self.inskin_chessFill_patternSizeY,
            self.inskin_chessFill_patternOffset,
            self.inskin_chessFill_sorting,
            self.inskin_chessFill_startAngle,
            self.inskin_chessFill_incrementAngle,
            self.inskin_chessFill_shift,
            self.inskin_chessFill_orientation,
            self.inskin_chessFill_order,
            self.inskin_chessFill_smallAreaOptimization_enabled,
            self.inskin_chessFill_minimalFieldSize,
            self.inskin_stripeFill_hatchDistance,
            self.inskin_stripeFill_patternSize,
            self.inskin_stripeFill_patternOffset,
            self.inskin_stripeFill_sorting,
            self.inskin_stripeFill_angle,
            self.inskin_stripeFill_incrementAngle,
            self.inskin_stripeFill_shift_enabled,
            self.inskin_stripeFill_shortVectorOptimization_enabled,
            self.inskin_stripeFill_shortVectorOptimization_thresholdLength,
        )

    ############
    # Downskin #
    ############

    downskin_enabled: bool = True
    downskin_count: int = 1
    downskin_overlap_transition_area: float = 0.0
    downskin_offset_transition_area: float = 0.0
    downskin_tolerance: float = 0.25

    downskin_fill_pattern: LmFillPattern = LmFillPattern.NO_PATTERN
    downskin_fill_pattern_noPattern: LmFillPatternNoPattern = LmFillPatternNoPattern.HATCH
    downskin_fill_offset: float = 0.05

    # Single (hatch) fill
    downskin_hatchFill_hatchDistance: float = 0.05
    downskin_hatchFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    downskin_hatchFill_angle: float = 0.0
    downskin_hatchFill_incrementAngle: float = 67.0
    downskin_hatchFill_shift_enabled: bool = True

    # Cross fill
    downskin_crossFill_hatchDistance: float = 0.05
    downskin_crossFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    downskin_crossFill_angle: float = 0.0
    downskin_crossFill_incrementAngle: float = 67.0
    downskin_crossFill_shift_enabled: bool = True

    # Chess fill
    downskin_chessFill_hatchDistance: float = 0.05
    downskin_chessFill_patternSizeX: float = 2.0
    downskin_chessFill_patternSizeY: float = 2.0
    downskin_chessFill_patternOffset: float = 0.05
    downskin_chessFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    downskin_chessFill_startAngle: float = 0.0
    downskin_chessFill_incrementAngle: float = 67.0
    downskin_chessFill_shift: int = 1
    downskin_chessFill_orientation: LmChessFillOrientation = LmChessFillOrientation.NINETY_ZERO
    downskin_chessFill_order: LmChessFillOrder = LmChessFillOrder.FIELD_BASED
    downskin_chessFill_smallAreaOptimization_enabled: bool = False
    downskin_chessFill_minimalFieldSize: float = 1.0

    # Stripe fill
    downskin_stripeFill_hatchDistance: float = 0.05
    downskin_stripeFill_patternSize: float = 10.0
    downskin_stripeFill_patternOffset: float = 0.05
    downskin_stripeFill_sorting: LmNoPatternHatchSorting = LmNoPatternHatchSorting.ZIG_ZAG
    downskin_stripeFill_angle: float = 0.0
    downskin_stripeFill_incrementAngle: float = 67.0
    downskin_stripeFill_shift_enabled: bool = True
    downskin_stripeFill_shortVectorOptimization_enabled: bool = False
    downskin_stripeFill_shortVectorOptimization_thresholdLength: float = 1.0

    def filling_downskin(self) -> LmFilling:
        return LmFilling(
            LmFillingEntity.DOWNSKIN,
            self.downskin_fill_pattern,
            self.downskin_fill_pattern_noPattern,
            self.downskin_fill_offset,
            self.downskin_hatchFill_hatchDistance,
            self.downskin_hatchFill_sorting,
            self.downskin_hatchFill_angle,
            self.downskin_hatchFill_incrementAngle,
            self.downskin_hatchFill_shift_enabled,
            self.downskin_crossFill_hatchDistance,
            self.downskin_crossFill_sorting,
            self.downskin_crossFill_angle,
            self.downskin_crossFill_incrementAngle,
            self.downskin_crossFill_shift_enabled,
            self.downskin_chessFill_hatchDistance,
            self.downskin_chessFill_patternSizeX,
            self.downskin_chessFill_patternSizeY,
            self.downskin_chessFill_patternOffset,
            self.downskin_chessFill_sorting,
            self.downskin_chessFill_startAngle,
            self.downskin_chessFill_incrementAngle,
            self.downskin_chessFill_shift,
            self.downskin_chessFill_orientation,
            self.downskin_chessFill_order,
            self.downskin_chessFill_smallAreaOptimization_enabled,
            self.downskin_chessFill_minimalFieldSize,
            self.downskin_stripeFill_hatchDistance,
            self.downskin_stripeFill_patternSize,
            self.downskin_stripeFill_patternOffset,
            self.downskin_stripeFill_sorting,
            self.downskin_stripeFill_angle,
            self.downskin_stripeFill_incrementAngle,
            self.downskin_stripeFill_shift_enabled,
            self.downskin_stripeFill_shortVectorOptimization_enabled,
            self.downskin_stripeFill_shortVectorOptimization_thresholdLength,
        )

    # Scanning
    scanning_table: typing.Tuple[LmScanningRecord, ...] = (
        LmScanningRecord(LmScanningEntity.DOWNSKIN_BORDER),
        LmScanningRecord(LmScanningEntity.DOWNSKIN_HATCHING),

        LmScanningRecord(LmScanningEntity.INSKIN_BORDER),
        LmScanningRecord(LmScanningEntity.INSKIN_FOLLOWING_BORDER),
        LmScanningRecord(LmScanningEntity.INSKIN_HATCHING),

        LmScanningRecord(LmScanningEntity.UPSKIN_BORDER),
        LmScanningRecord(LmScanningEntity.UPSKIN_HATCHING),

        LmScanningRecord(LmScanningEntity.SOLID_SUPPORT_BORDER),
        LmScanningRecord(LmScanningEntity.SOLID_SUPPORT_HATCHING),

        LmScanningRecord(LmScanningEntity.NON_SOLID_SUPPORT),
    )

    def scanning_map(self) -> typing.Mapping[LmScanningEntity, LmScanning]:
        return {record.entity: LmScanning(record.scan_speed, record.scan_diameter, record.scan_power) for record in self.scanning_table}

    # Supports
    supports_border_offset: float = 0.05  # beam compensation
    supports_fill_offset: float = 0.05    # fill area offset
    supports_hatchFill_hatchDistance: float = 0.05
    supports_hatchFill_angle: float = 0.0
    supports_hatchFill_incrementAngle: float = 67.0

    @staticmethod
    def validation_rules() -> typing.Mapping[str, meta_model.ValidationRule]:
        return {
            'border_offset': meta_model.DoubleValidationRule(min=0.0),
            'upskin_count': meta_model.IntValidationRule(min=1, max=50),
            'upskin_tolerance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'downskin_count': meta_model.IntValidationRule(min=1, max=50),
            'downskin_tolerance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'supports_border_offset': meta_model.DoubleValidationRule(min=0.0),
            'supports_hatchFill_hatchDistance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'supports_hatchFill_angle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'supports_hatchFill_incrementAngle': meta_model.DoubleValidationRule(min=-360.0, max=360.0),

            'upskin_hatchFill_hatchDistance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'upskin_hatchFill_angle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'upskin_hatchFill_incrementAngle': meta_model.DoubleValidationRule(min=-360.0, max=360.0),
            'upskin_crossFill_hatchDistance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'upskin_crossFill_angle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'upskin_crossFill_incrementAngle': meta_model.DoubleValidationRule(min=-360.0, max=360.0),
            'upskin_chessFill_hatchDistance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'upskin_chessFill_patternSizeX': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'upskin_chessFill_patternSizeY': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'upskin_chessFill_patternOffset': meta_model.DoubleValidationRule(min=0.0),
            'upskin_chessFill_startAngle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'upskin_chessFill_incrementAngle': meta_model.DoubleValidationRule(min=-360.0, max=360.0),
            'upskin_chessFill_shift': meta_model.IntValidationRule(min=0),
            'upskin_chessFill_minimalFieldSize': meta_model.DoubleValidationRule(min=0.0),
            'upskin_stripeFill_hatchDistance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'upskin_stripeFill_patternSize': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'upskin_stripeFill_patternOffset': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'upskin_stripeFill_angle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'upskin_stripeFill_incrementAngle': meta_model.DoubleValidationRule(min=-360.0, max=360.0),
            'upskin_stripeFill_shortVectorOptimization_thresholdLength': meta_model.DoubleValidationRule(min=0.0),

            'inskin_hatchFill_hatchDistance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'inskin_hatchFill_angle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'inskin_hatchFill_incrementAngle': meta_model.DoubleValidationRule(min=-360.0, max=360.0),
            'inskin_crossFill_hatchDistance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'inskin_crossFill_angle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'inskin_crossFill_incrementAngle': meta_model.DoubleValidationRule(min=-360.0, max=360.0),
            'inskin_chessFill_hatchDistance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'inskin_chessFill_patternSizeX': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'inskin_chessFill_patternSizeY': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'inskin_chessFill_patternOffset': meta_model.DoubleValidationRule(min=0.0),
            'inskin_chessFill_startAngle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'inskin_chessFill_incrementAngle': meta_model.DoubleValidationRule(min=-360.0, max=360.0),
            'inskin_chessFill_shift': meta_model.IntValidationRule(min=0),
            'inskin_chessFill_minimalFieldSize': meta_model.DoubleValidationRule(min=0.0),
            'inskin_stripeFill_hatchDistance':  meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'inskin_stripeFill_patternSize': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'inskin_stripeFill_patternOffset': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'inskin_stripeFill_angle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'inskin_stripeFill_incrementAngle': meta_model.DoubleValidationRule(min=-360.0, max=360.0),
            'inskin_stripeFill_shortVectorOptimization_thresholdLength': meta_model.DoubleValidationRule(min=0.0),

            'downskin_hatchFill_hatchDistance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'downskin_hatchFill_angle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'downskin_hatchFill_incrementAngle': meta_model.DoubleValidationRule(min=-360.0, max=360.0),
            'downskin_crossFill_hatchDistance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'downskin_crossFill_angle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'downskin_crossFill_incrementAngle': meta_model.DoubleValidationRule(min=-360.0, max=360.0),
            'downskin_chessFill_hatchDistance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'downskin_chessFill_patternSizeX': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'downskin_chessFill_patternSizeY': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'downskin_chessFill_patternOffset': meta_model.DoubleValidationRule(min=0.0),
            'downskin_chessFill_startAngle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'downskin_chessFill_incrementAngle': meta_model.DoubleValidationRule(min=-360.0, max=360.0),
            'downskin_chessFill_shift': meta_model.IntValidationRule(min=0),
            'downskin_chessFill_minimalFieldSize': meta_model.DoubleValidationRule(min=0.0),
            'downskin_stripeFill_hatchDistance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'downskin_stripeFill_patternSize': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'downskin_stripeFill_patternOffset': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'downskin_stripeFill_angle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'downskin_stripeFill_incrementAngle': meta_model.DoubleValidationRule(min=-360.0, max=360.0),
            'downskin_stripeFill_shortVectorOptimization_thresholdLength': meta_model.DoubleValidationRule(min=0.0),
        }

    @staticmethod
    def triggers() -> typing.Mapping[str, meta_model.Trigger]:
        group_and = meta_model.group_and

        border_enabled = meta_model.KeyTrigger('border_enabled', True)

        upskin_enabled = meta_model.KeyTrigger('upskin_enabled', True)
        upskin_fill_pattern_NO_PATTERN = group_and(upskin_enabled,
            meta_model.KeyTrigger('upskin_fill_pattern', LmFillPattern.NO_PATTERN.value))
        upskin_hatchFill = group_and(upskin_fill_pattern_NO_PATTERN,
            meta_model.KeyTrigger('upskin_fill_pattern_noPattern', LmFillPatternNoPattern.HATCH.value))
        upskin_crossFill = group_and(upskin_fill_pattern_NO_PATTERN,
            meta_model.KeyTrigger('upskin_fill_pattern_noPattern', LmFillPatternNoPattern.CROSS.value))
        upskin_chessFill = group_and(upskin_enabled,
            meta_model.KeyTrigger('upskin_fill_pattern', LmFillPattern.CHESS.value))
        upskin_chessFill_smallAreaOptimization_enabled = group_and(upskin_chessFill,
            meta_model.KeyTrigger('upskin_chessFill_smallAreaOptimization_enabled', True))
        upskin_stripeFill = group_and(upskin_enabled,
            meta_model.KeyTrigger('upskin_fill_pattern', LmFillPattern.STRIPE.value))
        upskin_stripeFill_shortVectorOptimization_enabled = group_and(upskin_stripeFill,
            meta_model.KeyTrigger('upskin_stripeFill_shortVectorOptimization_enabled', True))

        inskin_fill_pattern_NO_PATTERN = meta_model.KeyTrigger('inskin_fill_pattern', LmFillPattern.NO_PATTERN.value)
        inskin_hatchFill = group_and(inskin_fill_pattern_NO_PATTERN,
            meta_model.KeyTrigger('inskin_fill_pattern_noPattern', LmFillPatternNoPattern.HATCH.value))
        inskin_crossFill = group_and(inskin_fill_pattern_NO_PATTERN,
            meta_model.KeyTrigger('inskin_fill_pattern_noPattern', LmFillPatternNoPattern.CROSS.value))
        inskin_chessFill = meta_model.KeyTrigger('inskin_fill_pattern', LmFillPattern.CHESS.value)
        inskin_chessFill_smallAreaOptimization_enabled = group_and(inskin_chessFill,
            meta_model.KeyTrigger('inskin_chessFill_smallAreaOptimization_enabled', True))
        inskin_stripeFill = meta_model.KeyTrigger('inskin_fill_pattern', LmFillPattern.STRIPE.value)
        inskin_stripeFill_shortVectorOptimization_enabled = group_and(inskin_stripeFill,
            meta_model.KeyTrigger('inskin_stripeFill_shortVectorOptimization_enabled', True))

        downskin_enabled = meta_model.KeyTrigger('downskin_enabled', True)
        downskin_fill_pattern_NO_PATTERN = group_and(downskin_enabled,
            meta_model.KeyTrigger('downskin_fill_pattern', LmFillPattern.NO_PATTERN.value))
        downskin_hatchFill = group_and(downskin_fill_pattern_NO_PATTERN,
            meta_model.KeyTrigger('downskin_fill_pattern_noPattern', LmFillPatternNoPattern.HATCH.value))
        downskin_crossFill = group_and(downskin_fill_pattern_NO_PATTERN,
            meta_model.KeyTrigger('downskin_fill_pattern_noPattern', LmFillPatternNoPattern.CROSS.value))
        downskin_chessFill = group_and(downskin_enabled,
            meta_model.KeyTrigger('downskin_fill_pattern', LmFillPattern.CHESS.value))
        downskin_chessFill_smallAreaOptimization_enabled = group_and(downskin_chessFill,
            meta_model.KeyTrigger('downskin_chessFill_smallAreaOptimization_enabled', True))
        downskin_stripeFill = group_and(downskin_enabled,
            meta_model.KeyTrigger('downskin_fill_pattern', LmFillPattern.STRIPE.value))
        downskin_stripeFill_shortVectorOptimization_enabled = group_and(downskin_stripeFill,
            meta_model.KeyTrigger('downskin_stripeFill_shortVectorOptimization_enabled', True))

        return {
            'border_offset': border_enabled,
            'border_following': border_enabled,
            'border_startPointRelocation_type': border_enabled,

            'upskin_count': upskin_enabled,
            'upskin_remelting': upskin_enabled,
            'upskin_overlap_transition_area': upskin_enabled,
            'upskin_offset_transition_area': upskin_enabled,
            'upskin_tolerance': upskin_enabled,

            'upskin_fill_pattern': upskin_enabled,
            'upskin_fill_pattern_noPattern': upskin_fill_pattern_NO_PATTERN,
            'upskin_fill_offset': upskin_enabled,

            'upskin_hatchFill_hatchDistance': upskin_hatchFill,
            'upskin_hatchFill_sorting': upskin_hatchFill,
            'upskin_hatchFill_angle': upskin_hatchFill,
            'upskin_hatchFill_incrementAngle': upskin_hatchFill,
            'upskin_hatchFill_shift_enabled': upskin_hatchFill,

            'upskin_crossFill_hatchDistance': upskin_crossFill,
            'upskin_crossFill_sorting': upskin_crossFill,
            'upskin_crossFill_angle': upskin_crossFill,
            'upskin_crossFill_incrementAngle': upskin_crossFill,
            'upskin_crossFill_shift_enabled': upskin_crossFill,

            'upskin_chessFill_hatchDistance': upskin_chessFill,
            'upskin_chessFill_patternSizeX': upskin_chessFill,
            'upskin_chessFill_patternSizeY': upskin_chessFill,
            'upskin_chessFill_patternOffset': upskin_chessFill,
            'upskin_chessFill_sorting': upskin_chessFill,
            'upskin_chessFill_startAngle': upskin_chessFill,
            'upskin_chessFill_incrementAngle': upskin_chessFill,
            'upskin_chessFill_shift': upskin_chessFill,
            'upskin_chessFill_orientation': upskin_chessFill,
            'upskin_chessFill_order': upskin_chessFill,
            'upskin_chessFill_smallAreaOptimization_enabled': upskin_chessFill,
            'upskin_chessFill_minimalFieldSize': upskin_chessFill_smallAreaOptimization_enabled,

            'upskin_stripeFill_hatchDistance': upskin_stripeFill,
            'upskin_stripeFill_patternSize': upskin_stripeFill,
            'upskin_stripeFill_patternOffset': upskin_stripeFill,
            'upskin_stripeFill_sorting': upskin_stripeFill,
            'upskin_stripeFill_angle': upskin_stripeFill,
            'upskin_stripeFill_incrementAngle': upskin_stripeFill,
            'upskin_stripeFill_shift_enabled': upskin_stripeFill,
            'upskin_stripeFill_shortVectorOptimization_enabled': upskin_stripeFill,
            'upskin_stripeFill_shortVectorOptimization_thresholdLength': upskin_stripeFill_shortVectorOptimization_enabled,

            'inskin_fill_pattern_noPattern': inskin_fill_pattern_NO_PATTERN,

            'inskin_hatchFill_hatchDistance': inskin_hatchFill,
            'inskin_hatchFill_sorting': inskin_hatchFill,
            'inskin_hatchFill_angle': inskin_hatchFill,
            'inskin_hatchFill_incrementAngle': inskin_hatchFill,
            'inskin_hatchFill_shift_enabled': inskin_hatchFill,

            'inskin_crossFill_hatchDistance': inskin_crossFill,
            'inskin_crossFill_sorting': inskin_crossFill,
            'inskin_crossFill_angle': inskin_crossFill,
            'inskin_crossFill_incrementAngle': inskin_crossFill,
            'inskin_crossFill_shift_enabled': inskin_crossFill,

            'inskin_chessFill_hatchDistance': inskin_chessFill,
            'inskin_chessFill_patternSizeX': inskin_chessFill,
            'inskin_chessFill_patternSizeY': inskin_chessFill,
            'inskin_chessFill_patternOffset': inskin_chessFill,
            'inskin_chessFill_sorting': inskin_chessFill,
            'inskin_chessFill_startAngle': inskin_chessFill,
            'inskin_chessFill_incrementAngle': inskin_chessFill,
            'inskin_chessFill_shift': inskin_chessFill,
            'inskin_chessFill_orientation': inskin_chessFill,
            'inskin_chessFill_order': inskin_chessFill,
            'inskin_chessFill_smallAreaOptimization_enabled': inskin_chessFill,
            'inskin_chessFill_minimalFieldSize': inskin_chessFill_smallAreaOptimization_enabled,

            'inskin_stripeFill_hatchDistance': inskin_stripeFill,
            'inskin_stripeFill_patternSize': inskin_stripeFill,
            'inskin_stripeFill_patternOffset': inskin_stripeFill,
            'inskin_stripeFill_sorting': inskin_stripeFill,
            'inskin_stripeFill_angle': inskin_stripeFill,
            'inskin_stripeFill_incrementAngle': inskin_stripeFill,
            'inskin_stripeFill_shift_enabled': inskin_stripeFill,
            'inskin_stripeFill_shortVectorOptimization_enabled': inskin_stripeFill,
            'inskin_stripeFill_shortVectorOptimization_thresholdLength': inskin_stripeFill_shortVectorOptimization_enabled,

            'downskin_count': downskin_enabled,
            'downskin_overlap_transition_area': downskin_enabled,
            'downskin_offset_transition_area': downskin_enabled,
            'downskin_tolerance': downskin_enabled,

            'downskin_fill_pattern': downskin_enabled,
            'downskin_fill_pattern_noPattern': downskin_fill_pattern_NO_PATTERN,
            'downskin_fill_offset': downskin_enabled,

            'downskin_hatchFill_hatchDistance': downskin_hatchFill,
            'downskin_hatchFill_sorting': downskin_hatchFill,
            'downskin_hatchFill_angle': downskin_hatchFill,
            'downskin_hatchFill_incrementAngle': downskin_hatchFill,
            'downskin_hatchFill_shift_enabled': downskin_hatchFill,

            'downskin_crossFill_hatchDistance': downskin_crossFill,
            'downskin_crossFill_sorting': downskin_crossFill,
            'downskin_crossFill_angle': downskin_crossFill,
            'downskin_crossFill_incrementAngle': downskin_crossFill,
            'downskin_crossFill_shift_enabled': downskin_crossFill,

            'downskin_chessFill_hatchDistance': downskin_chessFill,
            'downskin_chessFill_patternSizeX': downskin_chessFill,
            'downskin_chessFill_patternSizeY': downskin_chessFill,
            'downskin_chessFill_patternOffset': downskin_chessFill,
            'downskin_chessFill_sorting': downskin_chessFill,
            'downskin_chessFill_startAngle': downskin_chessFill,
            'downskin_chessFill_incrementAngle': downskin_chessFill,
            'downskin_chessFill_shift': downskin_chessFill,
            'downskin_chessFill_orientation': downskin_chessFill,
            'downskin_chessFill_order': downskin_chessFill,
            'downskin_chessFill_smallAreaOptimization_enabled': downskin_chessFill,
            'downskin_chessFill_minimalFieldSize': downskin_chessFill_smallAreaOptimization_enabled,

            'downskin_stripeFill_hatchDistance': downskin_stripeFill,
            'downskin_stripeFill_patternSize': downskin_stripeFill,
            'downskin_stripeFill_patternOffset': downskin_stripeFill,
            'downskin_stripeFill_sorting': downskin_stripeFill,
            'downskin_stripeFill_angle': downskin_stripeFill,
            'downskin_stripeFill_incrementAngle': downskin_stripeFill,
            'downskin_stripeFill_shift_enabled': downskin_stripeFill,
            'downskin_stripeFill_shortVectorOptimization_enabled': downskin_stripeFill,
            'downskin_stripeFill_shortVectorOptimization_thresholdLength': downskin_stripeFill_shortVectorOptimization_enabled,
        }

PART_STRATEGY = LmPartStrategy()

class LmPartOverride(typing.NamedTuple):
    entity: str = ""
    part_strategy: LmPartStrategy = PART_STRATEGY

    @staticmethod
    def rename_keys() -> typing.Mapping[str, str]:
        return {
            'entity': 'Part',
            'part_strategy': 'PartOverrideProfile',
        }

class LmJob(typing.NamedTuple):
    job_name: str = "output"
    platform: LmPlatformStrategy = PLATFORM_STRATEGY
    part_default: LmPartStrategy = PART_STRATEGY
    part_overrides: typing.Tuple[LmPartOverride, ...] = ()

    def add_part_override(self, entity: str, part_strategy: LmPartStrategy) -> LmJob:
        return self._replace(part_overrides=(*self.part_overrides, LmPartOverride(entity, part_strategy)))

JOB = LmJob()
