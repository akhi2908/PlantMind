"""The live simulator image installs exactly the releases the pack pins."""
from __future__ import annotations

import re
from pathlib import Path

from shared.packs import load_pack

ROOT = Path(__file__).resolve().parents[1]


def test_simulator_image_matches_pack_pins():
    df = (ROOT / "docker" / "simulator.Dockerfile").read_text()
    core = re.search(r"^ARG CORE_TAG=(\S+)", df, re.M)[1]
    plants = re.search(r'^ARG PLANT_PACKAGES="([^"]+)"', df, re.M)[1].split()
    pin = load_pack(ROOT / "packs" / "ammonia_urea").manifest.simulator
    assert core == pin.core
    assert sorted(s.split(":", 1)[1] for s in plants) == sorted(pin.plants.values())


def test_only_the_simulator_mounts_its_output():
    compose = (ROOT / "docker-compose.yml").read_text()
    assert compose.count("simdata:/") == 1
