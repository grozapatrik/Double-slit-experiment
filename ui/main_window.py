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

from gui.control_panel import ControlPanel
from gui.viewport_3d import Viewport3D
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