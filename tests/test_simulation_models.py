"""Unit tests for simulation data models."""

from services.simulation_models import ParticleType, SimulationMode


def test_enums():
    assert ParticleType.PHOTON.value == "photon"
    assert ParticleType.ELECTRON.value == "electron"
    assert ParticleType.NEUTRON.value == "neutron"

    assert SimulationMode.WAVE.value == "wave"
    assert SimulationMode.PARTICLE.value == "particle"
    assert SimulationMode.BOTH.value == "both"