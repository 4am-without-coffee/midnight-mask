"""
Map Minigame Components
Helping the stranger find the way to the station.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Callable, Tuple
from arepy.ecs import Component
from arepy.math import Vec2


@dataclass
class MapPoint:
    """A point on the map that needs to be connected"""

    position: Vec2
    is_reached: bool = False
    order: int = 0


@dataclass
class MapState(Component):
    """
    Main state for the map/directions minigame.
    Player must connect points in order before time runs out.
    """

    points: List[MapPoint] = field(default_factory=list)
    current_point_index: int = 0
    path: List[Vec2] = field(default_factory=list)

    time_limit: float = 10.0
    time_left: float = 10.0
    is_active: bool = False
    is_completed: bool = False
    is_failed: bool = False

    # Dragging logic
    is_dragging: bool = False
    last_mouse_pos: Vec2 = field(default_factory=lambda: Vec2(0, 0))

    # Callbacks
    on_success: Optional[Callable] = None
    on_failure: Optional[Callable] = None

    def reset(self, difficulty: str = "EASY"):
        self.points = []
        self.path = []
        self.current_point_index = 0
        self.is_active = True
        self.is_completed = False
        self.is_failed = False

        # Configure based on difficulty
        if difficulty == "HARD":
            self.time_limit = 7.0
            num_points = 5
        else:
            self.time_limit = 12.0
            num_points = 3

        self.time_left = self.time_limit

        # Create some random points (normalized 0-1)
        import random

        for i in range(num_points):
            self.points.append(
                MapPoint(
                    position=Vec2(
                        0.2 + random.random() * 0.6, 0.2 + random.random() * 0.6
                    ),
                    order=i,
                )
            )
