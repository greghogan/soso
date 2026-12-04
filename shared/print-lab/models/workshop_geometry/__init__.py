"""Millimetres. Centred stock on the build plane and a common pin fit."""
import cadquery as cq


def plate(length, width, height):
    if min(length, width, height) <= 0:
        raise ValueError(f'Expected positive stock dimensions, got {length, width, height}')
    return cq.Workplane("XY").box(length, width, height, centered=(True, True, False))


def clearance(stem, play):
    if stem <= 0 or play < 0:
        raise ValueError(f'Invalid stem {stem} or diametral play {play}')
    return stem + play


# Mating dimensions in mm. Diametral play belongs to the printed bore.
import json
from pathlib import Path
INTERFACES = json.loads(Path(__file__).with_name("interfaces.json").read_text())
STATION_PIN = INTERFACES["station"]["pin_mm"]
STATION_PLAY = INTERFACES["station"]["diametral_play_mm"]
GAUGE_PIN = INTERFACES["gauge"]["pin_mm"]
GAUGE_ALLOWANCES = tuple(INTERFACES["gauge"]["allowances_mm"])
GAUGE_PITCH = INTERFACES["gauge"]["pitch_mm"]
GAUGE_WIDTH = INTERFACES["gauge"]["width_mm"]
GAUGE_HEAD_HEIGHT = INTERFACES["gauge"]["head_height_mm"]
