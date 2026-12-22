"""Data models for the double-slit experiment simulation."""

from enum import Enum


class ParticleType(Enum):
    """Supported quantum particles/waves in the simulation."""

    PHOTON = "photon"
    ELECTRON = "electron"
    NEUTRON = "neutron"


class SimulationMode(Enum):
    """Visualization mode for the double-slit experiment."""

    WAVE = "wave"
    PARTICLE = "particle"
    BOTH = "both"