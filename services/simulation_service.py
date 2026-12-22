"""Core simulation service orchestrating the double-slit experiment."""

from maths_framework.wave_math import compute_screen_profile
from services.simulation_models import ParticleType, SimulationParameters, SimulationResult
from services.validators import ValidationError

import random
from typing import Optional

from maths_framework.vector import Vector3D
from services.simulation_models import ParticleImpact, SimulationParameters, SimulationResult
from services.validators import ValidationError, validate_int_range, validate_range


class SimulationService:
    """Business logic layer for running and sampling double-slit simulations."""

    def run_simulation(self, parameters: SimulationParameters) -> SimulationResult:
        """Compute quantum, classical, and active intensity profiles for the screen."""
        if not isinstance(parameters, SimulationParameters):
            raise ValidationError("parameters must be a SimulationParameters instance.")

        positions_y, quantum_intensities = compute_screen_profile(
            slit_separation=parameters.slit_separation,
            screen_distance=parameters.screen_distance,
            screen_width=parameters.screen_width,
            num_points=parameters.num_points,
            wavelength=parameters.wavelength,
            slit_width=parameters.slit_width,
            detector_enabled=False,
            normalize=True,
        )

        _, classical_intensities = compute_screen_profile(
            slit_separation=parameters.slit_separation,
            screen_distance=parameters.screen_distance,
            screen_width=parameters.screen_width,
            num_points=parameters.num_points,
            wavelength=parameters.wavelength,
            slit_width=parameters.slit_width,
            detector_enabled=True,
            normalize=True,
        )

        active_intensities = (
            classical_intensities if parameters.detector_enabled else quantum_intensities
        )

        return SimulationResult(
            parameters=parameters,
            positions_y=positions_y,
            quantum_intensities=quantum_intensities,
            classical_intensities=classical_intensities,
            active_intensities=active_intensities,
        )
    def sample_particle_impacts(
        self,
        result: SimulationResult,
        count: int,
        screen_height: float = 4.0,
        seed: Optional[int] = None,
    ) -> list[ParticleImpact]:
        """Generate particle hit positions on the 3D screen based on active intensities."""
        if not isinstance(result, SimulationResult):
            raise ValidationError("result must be a SimulationResult instance.")

        valid_count = validate_int_range(count, "count", 1, 10000)
        valid_height = validate_range(screen_height, "screen_height", 0.5, 15.0)

        rng = random.Random(seed)
        weights = result.active_intensities
        positions = result.parameters.screen_distance
        half_height = valid_height / 2.0

        if sum(weights) <= 0.0:
            weights = [1.0 for _ in result.positions_y]

        indices = rng.choices(range(len(result.positions_y)), weights=weights, k=valid_count)
        impacts: list[ParticleImpact] = []
        for idx in indices:
            x_pos = max(-half_height, min(half_height, rng.gauss(0.0, half_height * 0.35)))
            y_pos = result.positions_y[idx]
            intensity = result.active_intensities[idx]
            impacts.append(
                ParticleImpact(
                    position=Vector3D(x_pos, y_pos, positions),
                    intensity_at_hit=intensity,
                )
            )
        return impacts
    @staticmethod
    def get_particle_color(
        particle_type: ParticleType,
        wavelength: float,
    ) -> tuple[float, float, float]:
        """Map particle type and wavelength to an RGB color tuple in [0.0, 1.0]."""
        if not isinstance(particle_type, ParticleType):
            raise ValidationError("particle_type must be a ParticleType enum member.")
        lam = validate_range(wavelength, "wavelength", 0.05, 2.0)

        if particle_type == ParticleType.ELECTRON:
            return (0.2, 0.8, 1.0)
        if particle_type == ParticleType.NEUTRON:
            return (0.95, 0.75, 0.2)

        t = (lam - 0.05) / (2.0 - 0.05)
        nm = 380.0 + t * (700.0 - 380.0)

        if nm < 440.0:
            r, g, b = -(nm - 440.0) / 60.0, 0.0, 1.0
        elif nm < 490.0:
            r, g, b = 0.0, (nm - 440.0) / 50.0, 1.0
        elif nm < 510.0:
            r, g, b = 0.0, 1.0, -(nm - 510.0) / 20.0
        elif nm < 580.0:
            r, g, b = (nm - 510.0) / 70.0, 1.0, 0.0
        elif nm < 645.0:
            r, g, b = 1.0, -(nm - 645.0) / 65.0, 0.0
        else:
            r, g, b = 1.0, 0.0, 0.0

        return (r, g, b)