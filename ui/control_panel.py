"""Interactive control panel widget for modifying simulation parameters."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QSlider,
    QVBoxLayout,
    QWidget,
)


class ControlPanel(QWidget):
    """Side panel with sliders, selectors, checkboxes, and action buttons."""

    parameters_changed = pyqtSignal(object)  # Emits SimulationParameters
    emit_particles_requested = pyqtSignal(int)
    clear_particles_requested = pyqtSignal()
    ghost_curve_toggled = pyqtSignal(bool)

    def __init__(self, parent: QWidget | None = None) -> None:
        """Build the base layout, title, and geometry sliders of the control panel."""
        super().__init__(parent)
        self.setFixedWidth(310)

        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(12, 12, 12, 12)
        self.root_layout.setSpacing(12)

        title = QLabel("Double-Slit Controls")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.root_layout.addWidget(title)

        # --- Wave & Geometry Group ---
        geom_group = QGroupBox("Wave & Slit Geometry")
        geom_layout = QFormLayout(geom_group)

        self.wavelength_slider, self.wavelength_label = self._create_slider_row(
            min_val=5, max_val=200, initial=50, scale=100.0, unit=""
        )
        geom_layout.addRow(
            "Wavelength (λ):",
            self._wrap_slider(self.wavelength_slider, self.wavelength_label),
        )

        self.separation_slider, self.separation_label = self._create_slider_row(
            min_val=20, max_val=600, initial=200, scale=100.0, unit=""
        )
        geom_layout.addRow(
            "Slit separation (d):",
            self._wrap_slider(self.separation_slider, self.separation_label),
        )

        self.slit_width_slider, self.slit_width_label = self._create_slider_row(
            min_val=2, max_val=200, initial=30, scale=100.0, unit=""
        )
        geom_layout.addRow(
            "Slit width (a):",
            self._wrap_slider(self.slit_width_slider, self.slit_width_label),
        )

        self.distance_slider, self.distance_label = self._create_slider_row(
            min_val=20, max_val=300, initial=100, scale=10.0, unit=""
        )
        geom_layout.addRow(
            "Screen distance (L):",
            self._wrap_slider(self.distance_slider, self.distance_label),
        )

        self.screen_width_slider, self.screen_width_label = self._create_slider_row(
            min_val=20, max_val=200, initial=100, scale=10.0, unit=""
        )
        geom_layout.addRow(
            "Screen width:",
            self._wrap_slider(self.screen_width_slider, self.screen_width_label),
        )

        self.root_layout.addWidget(geom_group)
        self.root_layout.addStretch()

    @staticmethod
    def _create_slider_row(
        min_val: int, max_val: int, initial: int, scale: float, unit: str
    ) -> tuple[QSlider, QLabel]:
        """Create a horizontal slider paired with a live value label."""
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(min_val, max_val)
        slider.setValue(initial)
        slider.setProperty("scale", scale)
        slider.setProperty("unit", unit)

        label = QLabel(f"{initial / scale:.2f}{unit}")
        label.setFixedWidth(48)
        label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        return slider, label

    @staticmethod
    def _wrap_slider(slider: QSlider, label: QLabel) -> QWidget:
        """Pack a slider and its readout label into a single row widget."""
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(slider)
        layout.addWidget(label)
        return container