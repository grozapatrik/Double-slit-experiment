"""Unit tests for simulation data models."""

import pytest

from maths_framework.vector import Vector3D
from services.simulation_models import (
    ParticleImpact,
    ParticleType,
    SimulationMode,
    SimulationParameters,
    SimulationResult,
)
from services.validators import ValidationError

def test_enums():
    assert ParticleType.PHOTON.value == "photon"
    assert ParticleType.ELECTRON.value == "electron"
    assert ParticleType.NEUTRON.value == "neutron"

    assert SimulationMode.WAVE.value == "wave"
    assert SimulationMode.PARTICLE.value == "particle"
    assert SimulationMode.BOTH.value == "both"

def test_default_simulation_parameters():
    params = SimulationParameters()
    assert params.wavelength == 0.5
    assert params.slit_separation == 2.0
    assert params.slit_width == 0.3
    assert params.detector_enabled is False
    assert params.particle_type == ParticleType.PHOTON
    assert params.mode == SimulationMode.BOTH


def test_simulation_parameters_validation():
    with pytest.raises(ValidationError):
        SimulationParameters(wavelength=0.0)
    with pytest.raises(ValidationError):
        SimulationParameters(slit_width=2.0, slit_separation=2.0)
    with pytest.raises(ValidationError):
        SimulationParameters(num_points=5)
    with pytest.raises(ValidationError):
        SimulationParameters(detector_enabled="yes")  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        SimulationParameters(particle_type="photon")  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        SimulationParameters(mode="wave")  # type: ignore[arg-type]


def test_impact_and_result_models():
    params = SimulationParameters(num_points=20)
    impact = ParticleImpact(position=Vector3D(0.0, 0.5, 10.0), intensity_at_hit=0.9)
    assert impact.position == Vector3D(0.0, 0.5, 10.0)
    assert impact.intensity_at_hit == 0.9

    result = SimulationResult(
        parameters=params,
        positions_y=[0.0, 1.0],
        quantum_intensities=[1.0, 0.2],
        classical_intensities=[0.5, 0.5],
        active_intensities=[1.0, 0.2],
    )
    assert result.parameters == params
    assert len(result.positions_y) == 2