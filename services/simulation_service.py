"""Core simulation service orchestrating the double-slit experiment."""

from maths_framework.wave_math import compute_screen_profile
from services.simulation_models import SimulationParameters, SimulationResult
from services.validators import ValidationError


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