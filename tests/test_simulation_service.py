"""Unit and integration tests for SimulationService."""

import math
import pytest

from services.simulation_models import SimulationParameters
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