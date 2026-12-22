"""Unit and integration tests for SimulationService."""

import math
import pytest

from services.simulation_models import ParticleType, SimulationParameters, SimulationResult
from services.simulation_service import SimulationService
from services.validators import ValidationError


def test_run_simulation_quantum_and_detector():
    service = SimulationService()

    params_quantum = SimulationParameters(detector_enabled=False, num_points=40)
    result_q = service.run_simulation(params_quantum)
    assert len(result_q.positions_y) == 40
    assert result_q.active_intensities == result_q.quantum_intensities
    assert math.isclose(max(result_q.quantum_intensities), 1.0)
    assert math.isclose(max(result_q.classical_intensities), 1.0)

    params_detector = SimulationParameters(detector_enabled=True, num_points=40)
    result_d = service.run_simulation(params_detector)
    assert result_d.active_intensities == result_d.classical_intensities

    with pytest.raises(ValidationError):
        service.run_simulation("invalid")  # type: ignore[arg-type]

def test_sample_particle_impacts():
    service = SimulationService()
    params = SimulationParameters(num_points=30, screen_distance=12.0)
    result = service.run_simulation(params)

    impacts = service.sample_particle_impacts(result, count=25, screen_height=4.0, seed=42)
    assert len(impacts) == 25
    for impact in impacts:
        assert math.isclose(impact.position.z, 12.0)
        assert -2.0 <= impact.position.x <= 2.0
        assert 0.0 <= impact.intensity_at_hit <= 1.0

    impacts_repeat = service.sample_particle_impacts(
        result, count=25, screen_height=4.0, seed=42
    )
    assert impacts[0].position == impacts_repeat[0].position

    zero_result = SimulationResult(
        parameters=params,
        positions_y=[-1.0, 0.0, 1.0],
        quantum_intensities=[0.0, 0.0, 0.0],
        classical_intensities=[0.0, 0.0, 0.0],
        active_intensities=[0.0, 0.0, 0.0],
    )
    fallback_impacts = service.sample_particle_impacts(zero_result, count=5, seed=1)
    assert len(fallback_impacts) == 5

    with pytest.raises(ValidationError):
        service.sample_particle_impacts("invalid", count=5)  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        service.sample_particle_impacts(result, count=0)
    with pytest.raises(ValidationError):
        service.sample_particle_impacts(result, count=5, screen_height=0.1)

def test_get_particle_color():
    service = SimulationService()
    assert service.get_particle_color(ParticleType.ELECTRON, 0.5) == (0.2, 0.8, 1.0)
    assert service.get_particle_color(ParticleType.NEUTRON, 0.5) == (0.95, 0.75, 0.2)

    for wl in (0.1, 0.5, 0.8, 1.0, 1.4, 1.9):
        r, g, b = service.get_particle_color(ParticleType.PHOTON, wl)
        assert 0.0 <= r <= 1.0
        assert 0.0 <= g <= 1.0
        assert 0.0 <= b <= 1.0

    with pytest.raises(ValidationError):
        service.get_particle_color("photon", 0.5)  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        service.get_particle_color(ParticleType.PHOTON, 5.0)