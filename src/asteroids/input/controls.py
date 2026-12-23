from dataclasses import dataclass


@dataclass(frozen=True)
class PlayerControls:
    rotate_left: bool = False
    rotate_right: bool = False
    accelerate: bool = False
    reverse: bool = False
    shoot: bool = False
