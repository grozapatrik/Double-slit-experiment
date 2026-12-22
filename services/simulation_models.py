"""Data models for the double-slit experiment simulation."""

from enum import Enum

from dataclasses import dataclass

from maths_framework.vector import Vector3D

from services.validators import (
    ValidationError,
    validate_int_range,
    validate_range,
    validate_slit_geometry,
)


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

@dataclass(frozen=True)
class SimulationParameters:
    """Validated configuration parameters for a double-slit simulation run."""

    wavelength: float = 0.5
    slit_separation: float = 2.0
    slit_width: float = 0.3
    screen_distance: float = 10.0
    screen_width: float = 10.0
    num_points: int = 200
    detector_enabled: bool = False
    particle_type: ParticleType = ParticleType.PHOTON
    mode: SimulationMode = SimulationMode.BOTH

    def __post_init__(self) -> None:
        """Validate all parameters upon creation."""
        object.__setattr__(
            self, "wavelength", validate_range(self.wavelength, "wavelength", 0.05, 2.0)
        )
        object.__setattr__(
            self,
            "slit_separation",
            validate_range(self.slit_separation, "slit_separation", 0.2, 6.0),
        )
        object.__setattr__(
            self, "slit_width", validate_range(self.slit_width, "slit_width", 0.02, 2.0)
        )
        object.__setattr__(
            self,
            "screen_distance",
            validate_range(self.screen_distance, "screen_distance", 2.0, 30.0),
        )
        object.__setattr__(
            self,
            "screen_width",
            validate_range(self.screen_width, "screen_width", 2.0, 20.0),
        )
        object.__setattr__(
            self, "num_points", validate_int_range(self.num_points, "num_points", 20, 1000)
        )

        if not isinstance(self.detector_enabled, bool):
            raise ValidationError("detector_enabled must be a boolean.")
        if not isinstance(self.particle_type, ParticleType):
            raise ValidationError("particle_type must be a ParticleType enum member.")
        if not isinstance(self.mode, SimulationMode):
            raise ValidationError("mode must be a SimulationMode enum member.")

        validate_slit_geometry(self.slit_width, self.slit_separation)

@dataclass(frozen=True)
class ParticleImpact:
    """Represents a single particle hit on the observation screen."""

    position: Vector3D
    intensity_at_hit: float


@dataclass(frozen=True)
class SimulationResult:
    """Output produced by the simulation service for the GUI layer."""

    parameters: SimulationParameters
    positions_y: list[float]
    quantum_intensities: list[float]
    classical_intensities: list[float]
    active_intensities: list[float]