"""Sprite tools for Age of Empires II DE mods, working on SLX projects."""
from .farms import FarmOutlines
from .frame import Frame
from .icon import Icon
from .label import Label, Labels, Overlay, find_label, find_overlay
from .pipeline import EachFrame, process_slx, run
from .player_ring import PlayerRing
from .range_ring import RangeRing
from .retime import each, evenly, retime, synced
from .scale import Moved, Scale
from .tile_shadow import ShadowStrength, TileShadow

__all__ = ["EachFrame", "FarmOutlines", "Frame", "Icon", "Label", "Labels", "Moved", "Overlay",
           "PlayerRing", "RangeRing", "Scale", "ShadowStrength", "TileShadow", "each", "evenly",
           "find_label", "find_overlay", "process_slx", "retime", "run", "synced"]
