from __future__ import annotations
import enum, typing, uuid
from bpparameter import meta_model

ZERO_UUID = uuid.UUID(hex='00000000-0000-0000-0000-000000000000')

class FanspeedOverrides(typing.NamedTuple):
    fan_speed_override_z_height: float = 25.0
    fan_speed_override_fan_speed: int = 0

    @staticmethod
    def validation_rules() -> typing.Dict[str, meta_model.ValidationRule]:
        return {
            'fan_speed_override_z_height': meta_model.DoubleValidationRule(min=0.0,max=1000.0),
            'fan_speed_override_fan_speed': meta_model.IntValidationRule(min=0,max=100)}

class PlatformStrategy(typing.NamedTuple):
    # General
    material_name: str = 'Plastic'
    fan_speed_default: int = 0
    fan_speed_overrides: typing.Tuple[FanspeedOverrides, ...] = ()
    # Slicing
    layer_thickness: float = 0.1 

    @staticmethod
    def validation_rules() -> typing.Dict[str, meta_model.ValidationRule]:
        return {
            'fan_speed_default': meta_model.IntValidationRule(min=0,max=100)}

PLATFORM_STRATEGY = PlatformStrategy()

class ZoneOrder(str, enum.Enum):
    value: str
    ZONE1 = 'Zone1'
    ZONE2 = 'Zone2'
    ZONE3 = 'Zone3'

class ZoneOrderRecord(typing.NamedTuple):
    zone_number: ZoneOrder = ZoneOrder.ZONE1

class FollowingBorder(typing.NamedTuple):
    offset: float = 0.05

class PartProfile(typing.NamedTuple):
    border_enabled: bool = True
    border_offset: float = 0.05
    border_following: typing.Tuple[FollowingBorder, ...] = ()

    # Zone Order
    sort_zonesOrder: typing.Tuple[ZoneOrderRecord, ...] = (
        ZoneOrderRecord(ZoneOrder.ZONE1),
        ZoneOrderRecord(ZoneOrder.ZONE2),
        ZoneOrderRecord(ZoneOrder.ZONE3))

    @staticmethod
    def triggers() -> typing.Mapping[str, meta_model.Trigger]:
        border_enabled = meta_model.KeyTrigger('border_enabled', True)
        return {
            'border_offset': border_enabled,
            'border_following': border_enabled,
        }                

    @staticmethod
    def validation_rules() -> typing.Dict[str, meta_model.ValidationRule]:
        return {
            'border_offset': meta_model.DoubleValidationRule(min=0.0)
        }

PART_PROFILE = PartProfile()

class FillPattern(str, enum.Enum):
    value: str
    PATTERN1 = 'Pattern1'
    PATTERN2 = 'Pattern2'
    PATTERN3 = 'Pattern3'

class FillingProfile(typing.NamedTuple):
    fill_pattern: FillPattern = FillPattern.PATTERN1
    fill_offset: float = 0.05

    # Pattern1
    pattern1_distance: float = 0.05
    pattern1_optimize: bool = True
    
    # Pattern2
    pattern2_angle: float = 0.05
    pattern2_optimize: bool = True
    
    # Pattern3
    pattern3_distance: float = 0.05
    pattern3_optimize: bool = True

    @staticmethod
    def validation_rules() -> typing.Dict[str, meta_model.ValidationRule]:
        return {
            'pattern1_distance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True),
            'pattern2_angle': meta_model.DoubleValidationRule(min=0.0, max=360.0),
            'pattern3_distance': meta_model.DoubleValidationRule(min=0.0, min_exclude=True)}

    @staticmethod
    def triggers() -> typing.Mapping[str, meta_model.Trigger]:
        fill_pattern1 = meta_model.KeyTrigger('fill_pattern', FillPattern.PATTERN1.value)
        fill_pattern2 = meta_model.KeyTrigger('fill_pattern', FillPattern.PATTERN2.value)
        fill_pattern3 = meta_model.KeyTrigger('fill_pattern', FillPattern.PATTERN3.value)
        return {
            'pattern1_distance': fill_pattern1,
            'pattern1_optimize': fill_pattern1,

            'pattern2_angle': fill_pattern2,
            'pattern2_optimize': fill_pattern2,

            'pattern3_distance': fill_pattern3,
            'pattern3_optimize': fill_pattern3,
        }

FILLING_PROFILE = FillingProfile()

class FillingEntity(str, enum.Enum):
    value: str
    ZONE1 = 'ZONE1'
    ZONE2 = 'ZONE2'
    ZONE3 = 'ZONE3'

class FillingOverride(typing.NamedTuple):
    entity: FillingEntity = FillingEntity.ZONE1
    filling: FillingProfile = FILLING_PROFILE

class PartStrategy(typing.NamedTuple):
    part: PartProfile = PART_PROFILE
    filling_default: FillingProfile = FILLING_PROFILE
    filling_overrides: typing.Tuple[FillingOverride, ...] = ()

    def filling(self, entity: str) -> FillingProfile:
        for s in self.filling_overrides:
            if s.entity == entity:
                return s.filling
        return self.filling_default

PART_STRATEGY = PartStrategy()

class PartOverride(typing.NamedTuple):
    entity: str = ""
    part_strategy: PartStrategy = PART_STRATEGY

    @staticmethod
    def rename_keys() -> typing.Dict[str, str]:
        return {
            'entity': 'Part',
            'part_strategy': 'PartOverrideProfile',
        }

class Job(typing.NamedTuple):
    job_name: str = "output"
    platform: PlatformStrategy = PLATFORM_STRATEGY
    part_default: PartStrategy = PART_STRATEGY
    part_overrides: typing.Tuple[PartOverride, ...] = ()

    def part_strategy(self, entity: str) -> PartStrategy:
        # Part entity guids are lowercased in the parameters
        # However when read from MatAMX files the guids are uppercased
        entity = entity.lower()
        for s in self.part_overrides:
            if s.entity.lower() == entity:
                return s.part_strategy
        return self.part_default

JOB = Job()
