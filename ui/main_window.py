"""Main application window combining the control panel and 3D viewport."""

from PyQt6.QtWidgets import QHBoxLayout, QMainWindow, QWidget

from ui.control_panel import ControlPanel
from ui.viewport_3d import Viewport3D
from services.simulation_service import SimulationService


class MainWindow(QMainWindow):
    """Top-level window orchestrating the double-slit 3D simulation."""

    def __init__(self) -> None:
        """Initialize the service layer, control panel, and 3D viewport."""
        super().__init__()
        self.setWindowTitle("3D Double-Slit Experiment Simulator")
        self.resize(1360, 820)

        self._service = SimulationService()
        self._control_panel = ControlPanel(self)
        self._viewport = Viewport3D(self)

        central = QWidget(self)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._control_panel)
        layout.addWidget(self._viewport, stretch=1)

        self.setCentralWidget(central)
        self.statusBar().showMessage("Ready.")
"""Main application window combining the control panel and 3D viewport."""

from PyQt6.QtWidgets import QHBoxLayout, QMainWindow, QWidget

from ui.control_panel import ControlPanel
from ui.viewport_3d import Viewport3D
from services.simulation_models import SimulationParameters, SimulationResult
from services.simulation_service import SimulationService


class MainWindow(QMainWindow):
    """Top-level window orchestrating the double-slit 3D simulation."""

    def __init__(self) -> None:
        """Initialize the service layer, UI widgets, and parameter signals."""
        super().__init__()
        self.setWindowTitle("3D Double-Slit Experiment Simulator")
        self.resize(1360, 820)

        self._service = SimulationService()
        self._current_result: SimulationResult | None = None
        self._current_rgb: tuple[float, float, float] = (0.3, 0.85, 1.0)

        self._control_panel = ControlPanel(self)
        self._viewport = Viewport3D(self)

        central = QWidget(self)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._control_panel)
        layout.addWidget(self._viewport, stretch=1)

        self.setCentralWidget(central)
        self.statusBar().showMessage("Ready.")

        self._connect_signals()
        self._on_parameters_changed(self._control_panel.build_parameters())

    def _connect_signals(self) -> None:
        """Wire control panel signals to simulation handlers."""
        self._control_panel.parameters_changed.connect(self._on_parameters_changed)
        self._control_panel.ghost_curve_toggled.connect(
            self._viewport.set_ghost_curve_visible
        )

    def _on_parameters_changed(self, parameters: SimulationParameters) -> None:
        """Recompute the simulation profile and update the 3D scene."""
        result = self._service.run_simulation(parameters)
        rgb = self._service.get_particle_color(
            parameters.particle_type, parameters.wavelength
        )
        self._current_result = result
        self._current_rgb = rgb

        self._viewport.update_simulation(result, rgb)
        mode_text = (
            "Detector ON (classical sum)"
            if parameters.detector_enabled
            else "Quantum interference"
        )
        self.statusBar().showMessage(f"Mode: {mode_text}")
        """Main application window combining the control panel and 3D viewport."""

from PyQt6.QtWidgets import QHBoxLayout, QMainWindow, QWidget

from ui.control_panel import ControlPanel
from ui.viewport_3d import Viewport3D
from services.simulation_models import SimulationParameters, SimulationResult
from services.simulation_service import SimulationService


class MainWindow(QMainWindow):
    """Top-level window orchestrating the double-slit 3D simulation."""

    def __init__(self) -> None:
        """Initialize the service layer, UI widgets, and simulation signals."""
        super().__init__()
        self.setWindowTitle("3D Double-Slit Experiment Simulator")
        self.resize(1360, 820)

        self._service = SimulationService()
        self._current_result: SimulationResult | None = None
        self._current_rgb: tuple[float, float, float] = (0.3, 0.85, 1.0)
        self._total_impacts: int = 0

        self._control_panel = ControlPanel(self)
        self._viewport = Viewport3D(self)

        central = QWidget(self)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._control_panel)
        layout.addWidget(self._viewport, stretch=1)

        self.setCentralWidget(central)

        self._connect_signals()
        self._on_parameters_changed(self._control_panel.build_parameters())

    def _connect_signals(self) -> None:
        """Wire control panel signals to simulation and particle handlers."""
        self._control_panel.parameters_changed.connect(self._on_parameters_changed)
        self._control_panel.ghost_curve_toggled.connect(
            self._viewport.set_ghost_curve_visible
        )
        self._control_panel.emit_particles_requested.connect(self._on_emit_particles)
        self._control_panel.clear_particles_requested.connect(self._on_clear_particles)

    def _on_parameters_changed(self, parameters: SimulationParameters) -> None:
        """Recompute the simulation profile and update the 3D scene."""
        result = self._service.run_simulation(parameters)
        rgb = self._service.get_particle_color(
            parameters.particle_type, parameters.wavelength
        )
        self._current_result = result
        self._current_rgb = rgb

        self._viewport.update_simulation(result, rgb)
        self._update_status_bar()

    def _on_emit_particles(self, count: int) -> None:
        """Sample new particle impacts and display them on the 3D screen."""
        if self._current_result is None:
            return
        impacts = self._service.sample_particle_impacts(
            self._current_result, count=count
        )
        self._viewport.add_particle_impacts(impacts, self._current_rgb)
        self._total_impacts += len(impacts)
        self._update_status_bar()

    def _on_clear_particles(self) -> None:
        """Clear all recorded particle impacts from the 3D screen."""
        self._viewport.clear_particles()
        self._total_impacts = 0
        self._update_status_bar()

    def _update_status_bar(self) -> None:
        """Refresh the bottom status bar with detector state and hit count."""
        if self._current_result is None:
            self.statusBar().showMessage("Ready.")
            return
        mode_text = (
            "Detector ON (classical sum)"
            if self._current_result.parameters.detector_enabled
            else "Quantum interference"
        )
        self.statusBar().showMessage(
            f"Mode: {mode_text}  |  Particle hits: {self._total_impacts}"
        )
        """Main application window combining the control panel and 3D viewport."""

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QHBoxLayout, QMainWindow, QWidget

from ui.control_panel import ControlPanel
from ui.viewport_3d import Viewport3D
from services.simulation_models import SimulationParameters, SimulationResult
from services.simulation_service import SimulationService


class MainWindow(QMainWindow):
    """Top-level window orchestrating the double-slit 3D simulation."""

    def __init__(self) -> None:
        """Initialize the service layer, UI widgets, signals, and animation timer."""
        super().__init__()
        self.setWindowTitle("3D Double-Slit Experiment Simulator")
        self.resize(1360, 820)

        self._service = SimulationService()
        self._current_result: SimulationResult | None = None
        self._current_rgb: tuple[float, float, float] = (0.3, 0.85, 1.0)
        self._total_impacts: int = 0

        self._control_panel = ControlPanel(self)
        self._viewport = Viewport3D(self)

        central = QWidget(self)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._control_panel)
        layout.addWidget(self._viewport, stretch=1)

        self.setCentralWidget(central)

        self._connect_signals()
        self._on_parameters_changed(self._control_panel.build_parameters())

        # Animate wave propagation at ~25 FPS
        self._wave_timer = QTimer(self)
        self._wave_timer.timeout.connect(self._on_animation_tick)
        self._wave_timer.start(40)

    def _connect_signals(self) -> None:
        """Wire control panel signals to simulation and particle handlers."""
        self._control_panel.parameters_changed.connect(self._on_parameters_changed)
        self._control_panel.ghost_curve_toggled.connect(
            self._viewport.set_ghost_curve_visible
        )
        self._control_panel.emit_particles_requested.connect(self._on_emit_particles)
        self._control_panel.clear_particles_requested.connect(self._on_clear_particles)

    def _on_parameters_changed(self, parameters: SimulationParameters) -> None:
        """Recompute the simulation profile and update the 3D scene."""
        result = self._service.run_simulation(parameters)
        rgb = self._service.get_particle_color(
            parameters.particle_type, parameters.wavelength
        )
        self._current_result = result
        self._current_rgb = rgb

        self._viewport.update_simulation(result, rgb)
        self._update_status_bar()

    def _on_emit_particles(self, count: int) -> None:
        """Sample new particle impacts and display them on the 3D screen."""
        if self._current_result is None:
            return
        impacts = self._service.sample_particle_impacts(
            self._current_result, count=count
        )
        self._viewport.add_particle_impacts(impacts, self._current_rgb)
        self._total_impacts += len(impacts)
        self._update_status_bar()

    def _on_clear_particles(self) -> None:
        """Clear all recorded particle impacts from the 3D screen."""
        self._viewport.clear_particles()
        self._total_impacts = 0
        self._update_status_bar()

    def _on_animation_tick(self) -> None:
        """Advance the wave phase on each animation frame."""
        self._viewport.advance_phase(0.22)

    def _update_status_bar(self) -> None:
        """Refresh the bottom status bar with detector state and hit count."""
        if self._current_result is None:
            self.statusBar().showMessage("Ready.")
            return
        mode_text = (
            "Detector ON (classical sum)"
            if self._current_result.parameters.detector_enabled
            else "Quantum interference"
        )
        self.statusBar().showMessage(
            f"Mode: {mode_text}  |  Particle hits: {self._total_impacts}"
        )