import os
from typing import Dict, Optional
from dataclasses import dataclass


@dataclass
class AssetPath:
    path: str
    fallback: Optional[str] = None


@dataclass
class FontAsset:
    name: str
    size: int
    bold: bool = False


@dataclass
class AudioAsset:
    filename: str
    volume: float = 1.0


class AssetSettings:
    def __init__(self):
        self._base_path = self._get_base_path()
        self._assets: Dict[str, AssetPath] = {}
        self._fonts: Dict[str, FontAsset] = {}
        self._audio: Dict[str, AudioAsset] = {}
        self._load_default_paths()
        
    def _get_base_path(self) -> str:
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    def _load_default_paths(self):
        self._assets = {
            "config_dir": AssetPath("config"),
            "data_dir": AssetPath("config/data"),
            "sprites_dir": AssetPath("sprites"),
            "audio_dir": AssetPath("audio"),
            "fonts_dir": AssetPath("fonts"),
        }
        
        self._fonts = {
            "default": FontAsset(name="Arial", size=24, bold=False),
            "large": FontAsset(name="Arial", size=48, bold=False),
            "small": FontAsset(name="Arial", size=16, bold=False),
        }
        
        self._audio = {
            "bgm_main": AudioAsset(filename="bgm_main.wav", volume=0.5),
            "sfx_jump": AudioAsset(filename="sfx_jump.wav", volume=0.7),
            "sfx_coin": AudioAsset(filename="sfx_coin.wav", volume=0.7),
        }
        
    def get_full_path(self, asset_key: str, filename: str) -> str:
        if asset_key in self._assets:
            base = self._assets[asset_key].path
            return os.path.join(self._base_path, base, filename)
        return os.path.join(self._base_path, filename)
    
    def get_config_path(self, filename: str) -> str:
        return os.path.join(self._base_path, "config", "data", filename)
    
    def get_sprite_path(self, filename: str) -> str:
        return self.get_full_path("sprites_dir", filename)
    
    def get_audio_path(self, filename: str) -> str:
        return self.get_full_path("audio_dir", filename)
    
    def get_font(self, font_key: str = "default") -> FontAsset:
        return self._fonts.get(font_key, self._fonts["default"])
    
    def get_audio_config(self, audio_key: str) -> AudioAsset:
        return self._audio.get(audio_key)
    
    def register_asset(self, key: str, path: str, fallback: Optional[str] = None):
        self._assets[key] = AssetPath(path=path, fallback=fallback)
    
    def register_font(self, key: str, font: FontAsset):
        self._fonts[key] = font
    
    def register_audio(self, key: str, audio: AudioAsset):
        self._audio[key] = audio
    
    def has_asset(self, key: str) -> bool:
        return key in self._assets
    
    def has_font(self, key: str) -> bool:
        return key in self._fonts
    
    def has_audio(self, key: str) -> bool:
        return key in self._audio
    
    @property
    def base_path(self) -> str:
        return self._base_path
    
    @property
    def sprites_dir(self) -> str:
        return os.path.join(self._base_path, self._assets["sprites_dir"].path)
    
    @property
    def audio_dir(self) -> str:
        return os.path.join(self._base_path, self._assets["audio_dir"].path)
    
    @property
    def fonts_dir(self) -> str:
        return os.path.join(self._base_path, self._assets["fonts_dir"].path)
    
    @property
    def data_dir(self) -> str:
        return os.path.join(self._base_path, "config", "data")


_asset_settings_instance: Optional[AssetSettings] = None


def get_asset_settings() -> AssetSettings:
    global _asset_settings_instance
    if _asset_settings_instance is None:
        _asset_settings_instance = AssetSettings()
    return _asset_settings_instance
