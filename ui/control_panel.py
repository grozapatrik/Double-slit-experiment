"""Interactive control panel widget for modifying simulation parameters."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget


class ControlPanel(QWidget):
    """Side panel with sliders, selectors, checkboxes, and action buttons."""

    parameters_changed = pyqtSignal(object)  # Emits SimulationParameters
    emit_particles_requested = pyqtSignal(int)
    clear_particles_requested = pyqtSignal()
    ghost_curve_toggled = pyqtSignal(bool)

    def __init__(self, parent: QWidget | None = None) -> None:
        """Build the base layout and title of the control panel."""
        super().__init__(parent)
        self.setFixedWidth(310)

        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(12, 12, 12, 12)
        self.root_layout.setSpacing(12)

        title = QLabel("Double-Slit Controls")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.root_layout.addWidget(title)
        self.root_layout.addStretch()