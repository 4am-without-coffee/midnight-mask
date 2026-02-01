"""
Conversation Minigame Components
Emotional regulation minigame components - Adapted from the fishing mechanic
"""

from dataclasses import dataclass, field
from typing import Optional, Callable
from enum import Enum
import random
import math
from arepy.ecs import Component


class CallDifficulty(Enum):
    """How difficult the conversation is"""

    CALM = "calm"  # Easy to keep track
    TENSE = "tense"  # Moving faster
    STRESSFUL = "stressful"  # Very erratic
    OVERWHELMING = "overwhelming"  # Hardest


class CallPhase(Enum):
    """Current phase of the phone call"""

    IDLE = "idle"  # Looking at phone
    DIALING = "dialing"  # Waiting for answer
    WAITING = "waiting"  # Phone ringing
    PICKUP = "pickup"  # Voice on the other side!
    CONVERSATION = "conversation"  # Main minigame - keep composure
    SUCCESS = "success"  # Truth told / Honesty reached
    FAILURE = "failure"  # Call hung up / Mask stayed on


@dataclass
class ConversationTopic:
    """Defines the 'weight' of what is being discussed"""

    name: str
    difficulty: CallDifficulty
    volatility: float = 1.0  # How fast the 'truth' moves
    uncertainty: float = 0.3  # How erratic it is

    @classmethod
    def create_random(
        cls, difficulty: CallDifficulty = CallDifficulty.TENSE
    ) -> "ConversationTopic":
        topics = {
            CallDifficulty.CALM: ["Weather", "Dinner plans", "Greeting"],
            CallDifficulty.TENSE: ["Leaving home", "Recent lies", "The bag"],
            CallDifficulty.STRESSFUL: ["The truth", "Past memories", "Why I'm running"],
            CallDifficulty.OVERWHELMING: [
                "The Trauma",
                "Final goodbye",
                "Pure honesty",
            ],
        }

        name = random.choice(topics.get(difficulty, ["Silence"]))

        volatilities = {
            CallDifficulty.CALM: 0.6,
            CallDifficulty.TENSE: 1.0,
            CallDifficulty.STRESSFUL: 1.5,
            CallDifficulty.OVERWHELMING: 2.2,
        }

        uncertainties = {
            CallDifficulty.CALM: 0.1,
            CallDifficulty.TENSE: 0.3,
            CallDifficulty.STRESSFUL: 0.6,
            CallDifficulty.OVERWHELMING: 0.9,
        }

        return cls(
            name=name,
            difficulty=difficulty,
            volatility=volatilities.get(difficulty, 1.0),
            uncertainty=uncertainties.get(difficulty, 0.3),
        )


@dataclass
class ConversationState(Component):
    """
    Main state for the emotional regulation minigame.
    Player must keep the 'Composure Bar' aligned with the 'Emotional Tension'.
    """

    phase: CallPhase = CallPhase.IDLE
    difficulty: CallDifficulty = CallDifficulty.TENSE

    # Composure Bar (Player)
    composure_height: float = 0.25  # Size of the stable zone
    composure_position: float = 0.5  # 0 to 1
    composure_velocity: float = 0.0
    gravity: float = 2.5  # Natural tendency to lose focus
    focus_force: float = 5.0  # Effort to stay focused (Spacebar)

    # Emotional Tension (The objective)
    tension_position: float = 0.5
    tension_velocity: float = 0.0
    tension_target: float = 0.5
    tension_timer: float = 0.0

    # Progress (Honesty Meter)
    honesty: float = 0.3  # 0 to 1
    gain_rate: float = 0.4
    drain_rate: float = 0.2

    # Current topic
    current_topic: Optional[ConversationTopic] = None

    # Stats
    calls_made: int = 0
    shake_amount: float = 0.0
    time_elapsed: float = 0.0
    wait_time: float = 0.0
    pickup_timer: float = 0.0
    pickup_window: float = 1.0
    _pickup_target: float = 0.0

    # Callbacks
    on_success: Optional[Callable] = None
    on_failure: Optional[Callable] = None
    on_exit: Optional[Callable] = None

    def start_call(self, difficulty: CallDifficulty = CallDifficulty.TENSE):
        self.phase = CallPhase.DIALING
        self.current_topic = ConversationTopic.create_random(difficulty)
        self.honesty = 0.3
        self.composure_position = 0.5
        self.composure_velocity = 0.0
        self.tension_position = 0.5
        self.tension_timer = 0.0
        self.time_elapsed = 0.0

    def is_in_focus(self) -> bool:
        """Check if composure bar covers the emotional tension"""
        half_h = self.composure_height / 2
        return abs(self.composure_position - self.tension_position) <= half_h


@dataclass
class ConversationUI(Component):
    """UI settings for the conversation minigame"""

    # Layout (normalized positions)
    bar_x: int = 240
    bar_y: int = 40
    bar_width: int = 20
    bar_total_height: int = 100

    # Colors
    bg_color: tuple = (20, 20, 30, 255)
    composure_color: tuple = (100, 200, 150, 255)  # Soft green
    tension_color: tuple = (255, 100, 100, 255)  # Stressful red
    focus_glow: tuple = (255, 255, 255, 120)

    # Effects
    vibration: float = 0.0
    text_alpha: float = 255.0
    pulse: float = 0.0
