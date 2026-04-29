import math
import random
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum, auto
from collections import deque


class DifficultyLevel(Enum):
    EASY = "easy"
    NORMAL = "normal"
    HARD = "hard"
    EXPERT = "expert"
    NIGHTMARE = "nightmare"


class SkillMetric(Enum):
    JUMP_ACCURACY = "jump_accuracy"
    ENEMY_DEFEAT_RATE = "enemy_defeat_rate"
    COIN_COLLECTION_EFFICIENCY = "coin_efficiency"
    SURVIVAL_TIME = "survival_time"
    SPEED = "speed"
    DAMAGE_AVOIDANCE = "damage_avoidance"
    POWERUP_USAGE = "powerup_usage"


@dataclass
class SkillProfile:
    overall_score: float = 0.5
    metrics: Dict[str, float] = field(default_factory=dict)
    recent_performance: deque = field(default_factory=lambda: deque(maxlen=20))
    play_session_count: int = 0
    total_play_time: float = 0.0
    
    def get_metric(self, metric: str, default: float = 0.5) -> float:
        return self.metrics.get(metric, default)
    
    def update_metric(self, metric: str, value: float, alpha: float = 0.3):
        if metric in self.metrics:
            old_value = self.metrics[metric]
            self.metrics[metric] = old_value * (1 - alpha) + value * alpha
        else:
            self.metrics[metric] = value
            
    def add_performance_sample(self, performance_score: float):
        self.recent_performance.append(performance_score)
        
        if len(self.recent_performance) >= 5:
            recent_avg = sum(self.recent_performance) / len(self.recent_performance)
            self.overall_score = 0.7 * self.overall_score + 0.3 * recent_avg
            
    def get_recent_trend(self) -> float:
        if len(self.recent_performance) < 5:
            return 0.0
            
        recent = list(self.recent_performance)
        first_half = recent[:len(recent)//2]
        second_half = recent[len(recent)//2:]
        
        if not first_half or not second_half:
            return 0.0
            
        return (sum(second_half) / len(second_half)) - (sum(first_half) / len(first_half))


@dataclass
class DifficultyParameters:
    enemy_spawn_rate: float = 1.0
    enemy_aggression: float = 1.0
    enemy_speed_multiplier: float = 1.0
    enemy_health_multiplier: float = 1.0
    
    powerup_spawn_rate: float = 1.0
    powerup_quality: float = 1.0
    
    coin_density: float = 1.0
    coin_value_multiplier: float = 1.0
    
    terrain_danger: float = 1.0
    platform_spacing: float = 1.0
    gap_frequency: float = 1.0
    
    time_limit_multiplier: float = 1.0
    score_multiplier: float = 1.0
    
    damage_multiplier: float = 1.0
    invincibility_duration_multiplier: float = 1.0
    
    def to_dict(self) -> Dict[str, float]:
        return {
            "enemy_spawn_rate": self.enemy_spawn_rate,
            "enemy_aggression": self.enemy_aggression,
            "enemy_speed_multiplier": self.enemy_speed_multiplier,
            "enemy_health_multiplier": self.enemy_health_multiplier,
            "powerup_spawn_rate": self.powerup_spawn_rate,
            "powerup_quality": self.powerup_quality,
            "coin_density": self.coin_density,
            "coin_value_multiplier": self.coin_value_multiplier,
            "terrain_danger": self.terrain_danger,
            "platform_spacing": self.platform_spacing,
            "gap_frequency": self.gap_frequency,
            "time_limit_multiplier": self.time_limit_multiplier,
            "score_multiplier": self.score_multiplier,
            "damage_multiplier": self.damage_multiplier,
            "invincibility_duration_multiplier": self.invincibility_duration_multiplier,
        }


class AdaptiveDifficultyAI:
    DIFFICULTY_BOUNDS = {
        DifficultyLevel.EASY: (0.0, 0.25),
        DifficultyLevel.NORMAL: (0.2, 0.55),
        DifficultyLevel.HARD: (0.45, 0.75),
        DifficultyLevel.EXPERT: (0.65, 0.9),
        DifficultyLevel.NIGHTMARE: (0.8, 1.0),
    }
    
    PARAMETER_CURVES = {
        "enemy_spawn_rate": (0.5, 2.0),
        "enemy_aggression": (0.3, 1.5),
        "enemy_speed_multiplier": (0.7, 1.4),
        "enemy_health_multiplier": (0.8, 1.8),
        "powerup_spawn_rate": (1.5, 0.5),
        "powerup_quality": (1.2, 0.8),
        "coin_density": (1.5, 0.6),
        "coin_value_multiplier": (1.0, 1.0),
        "terrain_danger": (0.4, 1.8),
        "platform_spacing": (1.2, 0.8),
        "gap_frequency": (0.4, 1.5),
        "time_limit_multiplier": (1.5, 0.7),
        "score_multiplier": (0.8, 1.5),
        "damage_multiplier": (0.5, 2.0),
        "invincibility_duration_multiplier": (1.5, 0.7),
    }
    
    def __init__(self, seed: Optional[int] = None):
        self.seed = seed if seed is not None else random.randint(0, 1000000)
        self._random = random.Random(self.seed)
        
        self._skill_profile = SkillProfile()
        self._current_difficulty = DifficultyLevel.NORMAL
        self._parameters = DifficultyParameters()
        
        self._jump_attempts = 0
        self._successful_jumps = 0
        self._perfect_jumps = 0
        
        self._damage_attempts = 0
        self._damage_avoided = 0
        
        self._enemy_encounters = 0
        self._enemies_defeated = 0
        
        self._level_start_time = 0.0
        self._current_level_time = 0.0
        
        self._world_state_modifier = 1.0
        
    def set_world_state_modifier(self, modifier: float):
        self._world_state_modifier = modifier
        
    def start_level(self, current_time: float):
        self._level_start_time = current_time
        self._current_level_time = current_time
        
    def record_jump_attempt(self, successful: bool, perfect: bool = False):
        self._jump_attempts += 1
        if successful:
            self._successful_jumps += 1
            if perfect:
                self._perfect_jumps += 1
                
        if self._jump_attempts >= 5:
            accuracy = self._successful_jumps / self._jump_attempts
            self._skill_profile.update_metric(
                SkillMetric.JUMP_ACCURACY.value, 
                min(1.0, accuracy)
            )
            
    def record_damage_encounter(self, avoided: bool):
        self._damage_attempts += 1
        if avoided:
            self._damage_avoided += 1
            
        if self._damage_attempts >= 3:
            avoidance_rate = self._damage_avoided / self._damage_attempts
            self._skill_profile.update_metric(
                SkillMetric.DAMAGE_AVOIDANCE.value,
                min(1.0, avoidance_rate)
            )
            
    def record_enemy_encounter(self, defeated: bool):
        self._enemy_encounters += 1
        if defeated:
            self._enemies_defeated += 1
            
        if self._enemy_encounters >= 3:
            defeat_rate = self._enemies_defeated / self._enemy_encounters
            self._skill_profile.update_metric(
                SkillMetric.ENEMY_DEFEAT_RATE.value,
                min(1.0, defeat_rate)
            )
            
    def record_coin_collection(self, coins_collected: int, potential_coins: int):
        if potential_coins > 0:
            efficiency = coins_collected / max(1, potential_coins)
            self._skill_profile.update_metric(
                SkillMetric.COIN_COLLECTION_EFFICIENCY.value,
                min(1.0, efficiency)
            )
            
    def record_death(self, session_time: float):
        survival_score = min(1.0, session_time / 120.0)
        self._skill_profile.update_metric(
            SkillMetric.SURVIVAL_TIME.value,
            survival_score
        )
        self._skill_profile.add_performance_sample(0.0)
        
    def record_level_complete(self, time_remaining: float, time_limit: float,
                              enemies_defeated: int, coins_collected: int):
        efficiency_score = 0.0
        
        if time_limit > 0:
            time_efficiency = time_remaining / time_limit
            efficiency_score += time_efficiency * 0.3
            
        if enemies_defeated > 0:
            efficiency_score += min(1.0, enemies_defeated / 10) * 0.35
            
        if coins_collected > 0:
            efficiency_score += min(1.0, coins_collected / 50) * 0.35
            
        self._skill_profile.add_performance_sample(efficiency_score)
        
        performance_trend = self._skill_profile.get_recent_trend()
        if performance_trend > 0:
            self._skill_profile.overall_score = min(1.0, self._skill_profile.overall_score + 0.02)
        elif performance_trend < 0:
            self._skill_profile.overall_score = max(0.0, self._skill_profile.overall_score - 0.02)
            
    def _calculate_effective_skill(self) -> float:
        base_skill = self._skill_profile.overall_score
        
        jump_acc = self._skill_profile.get_metric(SkillMetric.JUMP_ACCURACY.value, 0.5)
        defeat_rate = self._skill_profile.get_metric(SkillMetric.ENEMY_DEFEAT_RATE.value, 0.5)
        avoidance = self._skill_profile.get_metric(SkillMetric.DAMAGE_AVOIDANCE.value, 0.5)
        
        weighted_skill = (
            base_skill * 0.4 +
            jump_acc * 0.2 +
            defeat_rate * 0.25 +
            avoidance * 0.15
        )
        
        weighted_skill *= self._world_state_modifier
        
        return max(0.0, min(1.0, weighted_skill))
    
    def _determine_difficulty_level(self, effective_skill: float) -> DifficultyLevel:
        eligible = []
        for level, (low, high) in self.DIFFICULTY_BOUNDS.items():
            if low <= effective_skill <= high:
                eligible.append(level)
                
        if eligible:
            return eligible[-1]
        elif effective_skill < 0.2:
            return DifficultyLevel.EASY
        else:
            return DifficultyLevel.NIGHTMARE
            
    def _calculate_parameters(self, effective_skill: float) -> DifficultyParameters:
        params = DifficultyParameters()
        
        for param_name, (low, high) in self.PARAMETER_CURVES.items():
            value = low + (high - low) * effective_skill
            
            if hasattr(params, param_name):
                setattr(params, param_name, value)
                
        return params
    
    def update_difficulty(self):
        effective_skill = self._calculate_effective_skill()
        self._current_difficulty = self._determine_difficulty_level(effective_skill)
        self._parameters = self._calculate_parameters(effective_skill)
        
        return {
            "skill_score": effective_skill,
            "difficulty": self._current_difficulty.value,
            "parameters": self._parameters.to_dict()
        }
    
    def get_difficulty_level(self) -> DifficultyLevel:
        return self._current_difficulty
    
    def get_parameters(self) -> DifficultyParameters:
        return self._parameters
    
    def should_spawn_enemy(self, base_chance: float) -> bool:
        adjusted_chance = base_chance * self._parameters.enemy_spawn_rate
        return self._random.random() < adjusted_chance
    
    def should_spawn_powerup(self, base_chance: float) -> bool:
        adjusted_chance = base_chance * self._parameters.powerup_spawn_rate
        return self._random.random() < adjusted_chance
    
    def get_enemy_speed_multiplier(self) -> float:
        return self._parameters.enemy_speed_multiplier
    
    def get_score_multiplier(self) -> float:
        return self._parameters.score_multiplier
    
    def get_gap_frequency(self) -> float:
        return self._parameters.gap_frequency
    
    def get_skill_profile(self) -> SkillProfile:
        return self._skill_profile
    
    def get_status(self) -> Dict[str, Any]:
        return {
            "skill_score": self._calculate_effective_skill(),
            "difficulty": self._current_difficulty.value,
            "jump_accuracy": self._skill_profile.get_metric(SkillMetric.JUMP_ACCURACY.value, 0.5),
            "enemy_defeat_rate": self._skill_profile.get_metric(SkillMetric.ENEMY_DEFEAT_RATE.value, 0.5),
            "damage_avoidance": self._skill_profile.get_metric(SkillMetric.DAMAGE_AVOIDANCE.value, 0.5),
            "world_state_modifier": self._world_state_modifier,
            "parameters": self._parameters.to_dict()
        }
    
    def reset_session_stats(self):
        self._jump_attempts = 0
        self._successful_jumps = 0
        self._perfect_jumps = 0
        self._damage_attempts = 0
        self._damage_avoided = 0
        self._enemy_encounters = 0
        self._enemies_defeated = 0


_difficulty_ai_instance: Optional[AdaptiveDifficultyAI] = None


def get_difficulty_ai() -> AdaptiveDifficultyAI:
    global _difficulty_ai_instance
    if _difficulty_ai_instance is None:
        _difficulty_ai_instance = AdaptiveDifficultyAI()
    return _difficulty_ai_instance


def reset_difficulty_ai(seed: Optional[int] = None):
    global _difficulty_ai_instance
    _difficulty_ai_instance = AdaptiveDifficultyAI(seed)
    return _difficulty_ai_instance
