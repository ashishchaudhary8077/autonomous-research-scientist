from enum import Enum, auto

class ResearchState(Enum):
    INITIAL = auto()
    PLANNING = auto()
    SEARCHING = auto()
    CRITICIZING = auto()
    FOLLOWUP = auto()
    SYNTHESIZING = auto()
    COMPLETED = auto()
    FAILED = auto()
    STOPPED = auto()
