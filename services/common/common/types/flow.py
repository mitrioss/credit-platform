from enum import Enum


class FlowType(str, Enum):
    repeater = 'repeater'
    pioneer = 'pioneer'