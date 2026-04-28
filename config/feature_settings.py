from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum, auto


class FeatureState(Enum):
    ENABLED = auto()
    DISABLED = auto()
    DEBUG = auto()


@dataclass
class FeatureConfig:
    state: FeatureState = FeatureState.ENABLED
    description: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_enabled(self) -> bool:
        return self.state == FeatureState.ENABLED or self.state == FeatureState.DEBUG
    
    def is_debug(self) -> bool:
        return self.state == FeatureState.DEBUG


class FeatureSettings:
    def __init__(self):
        self._features: Dict[str, FeatureConfig] = {}
        self._load_default_features()
        
    def _load_default_features(self):
        self._features = {
            "time_rewind": FeatureConfig(
                state=FeatureState.ENABLED,
                description="时空回溯机制 - 按R键倒带时间"
            ),
            "inertia_system": FeatureConfig(
                state=FeatureState.ENABLED,
                description="惯性动量系统 - 平滑加减速手感"
            ),
            "particle_system": FeatureConfig(
                state=FeatureState.ENABLED,
                description="粒子特效系统 - 跳跃/落地/破坏粒子"
            ),
            "sound_synthesizer": FeatureConfig(
                state=FeatureState.ENABLED,
                description="程序化音效合成 - 实时生成动态音效"
            ),
            "dynamic_tiles": FeatureConfig(
                state=FeatureState.ENABLED,
                description="动态环境互动 - 可破坏/弹跳/冰面/弹簧"
            ),
            "advanced_physics": FeatureConfig(
                state=FeatureState.ENABLED,
                description="高级物理引擎 - 状态机/固定时间步长"
            ),
            "debug_overlay": FeatureConfig(
                state=FeatureState.DISABLED,
                description="调试信息覆盖层"
            ),
            "invincibility_cheat": FeatureConfig(
                state=FeatureState.DISABLED,
                description="无敌作弊模式"
            ),
            "infinite_lives": FeatureConfig(
                state=FeatureState.DISABLED,
                description="无限生命作弊"
            ),
            "show_hitboxes": FeatureConfig(
                state=FeatureState.DISABLED,
                description="显示碰撞箱调试"
            )
        }
        
    def enable(self, feature_name: str) -> bool:
        if feature_name in self._features:
            self._features[feature_name].state = FeatureState.ENABLED
            return True
        return False
    
    def disable(self, feature_name: str) -> bool:
        if feature_name in self._features:
            self._features[feature_name].state = FeatureState.DISABLED
            return True
        return False
    
    def set_debug(self, feature_name: str) -> bool:
        if feature_name in self._features:
            self._features[feature_name].state = FeatureState.DEBUG
            return True
        return False
    
    def is_enabled(self, feature_name: str) -> bool:
        if feature_name in self._features:
            return self._features[feature_name].is_enabled()
        return False
    
    def is_disabled(self, feature_name: str) -> bool:
        if feature_name in self._features:
            return not self._features[feature_name].is_enabled()
        return True
    
    def get_feature(self, feature_name: str) -> Optional[FeatureConfig]:
        return self._features.get(feature_name)
    
    def get_all_features(self) -> Dict[str, FeatureConfig]:
        return self._features.copy()
    
    def get_enabled_features(self) -> Dict[str, FeatureConfig]:
        return {k: v for k, v in self._features.items() if v.is_enabled()}
    
    def register_feature(self, feature_name: str, config: FeatureConfig):
        self._features[feature_name] = config
    
    def unregister_feature(self, feature_name: str) -> bool:
        if feature_name in self._features:
            del self._features[feature_name]
            return True
        return False
    
    def load_from_dict(self, config: Dict[str, Any]):
        for feature_name, feature_data in config.items():
            if isinstance(feature_data, dict):
                state_str = feature_data.get("state", "disabled")
                description = feature_data.get("description", "")
                metadata = feature_data.get("metadata", {})
                
                if state_str == "enabled":
                    state = FeatureState.ENABLED
                elif state_str == "debug":
                    state = FeatureState.DEBUG
                else:
                    state = FeatureState.DISABLED
                    
                self._features[feature_name] = FeatureConfig(
                    state=state,
                    description=description,
                    metadata=metadata
                )
    
    def to_dict(self) -> Dict[str, Any]:
        result = {}
        for name, config in self._features.items():
            state_str = "enabled" if config.state == FeatureState.ENABLED else \
                       "debug" if config.state == FeatureState.DEBUG else "disabled"
            result[name] = {
                "state": state_str,
                "description": config.description,
                "metadata": config.metadata
            }
        return result
    
    @property
    def time_rewind_enabled(self) -> bool:
        return self.is_enabled("time_rewind")
    
    @property
    def inertia_system_enabled(self) -> bool:
        return self.is_enabled("inertia_system")
    
    @property
    def particle_system_enabled(self) -> bool:
        return self.is_enabled("particle_system")
    
    @property
    def sound_synthesizer_enabled(self) -> bool:
        return self.is_enabled("sound_synthesizer")
    
    @property
    def dynamic_tiles_enabled(self) -> bool:
        return self.is_enabled("dynamic_tiles")
    
    @property
    def advanced_physics_enabled(self) -> bool:
        return self.is_enabled("advanced_physics")
    
    @property
    def debug_overlay_enabled(self) -> bool:
        return self.is_enabled("debug_overlay")


_feature_settings_instance: Optional[FeatureSettings] = None


def get_feature_settings() -> FeatureSettings:
    global _feature_settings_instance
    if _feature_settings_instance is None:
        _feature_settings_instance = FeatureSettings()
    return _feature_settings_instance
