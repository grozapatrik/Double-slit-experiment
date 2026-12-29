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