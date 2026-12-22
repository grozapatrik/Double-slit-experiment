"""Interactive control panel widget for modifying simulation parameters."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from services.simulation_models import (
    ParticleType,
    SimulationMode,
    SimulationParameters,
)
from services.validators import ValidationError


class ControlPanel(QWidget):
    """Side panel with sliders, selectors, checkboxes, and action buttons."""

    parameters_changed = pyqtSignal(object)  # Emits SimulationParameters
    emit_particles_requested = pyqtSignal(int)
    clear_particles_requested = pyqtSignal()
    ghost_curve_toggled = pyqtSignal(bool)

    def __init__(self, parent: QWidget | None = None) -> None:
        """Build the control panel UI and connect signals."""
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

        # --- Quantum Setup Group ---
        quantum_group = QGroupBox("Quantum Setup")
        quantum_layout = QFormLayout(quantum_group)

        self.particle_combo = QComboBox()
        self.particle_combo.addItem("Photon (visible color)", ParticleType.PHOTON)
        self.particle_combo.addItem("Electron", ParticleType.ELECTRON)
        self.particle_combo.addItem("Neutron", ParticleType.NEUTRON)
        quantum_layout.addRow("Source:", self.particle_combo)

        self.mode_combo = QComboBox()
        self.mode_combo.addItem("Both (Wave + Particles)", SimulationMode.BOTH)
        self.mode_combo.addItem("Wave Only", SimulationMode.WAVE)
        self.mode_combo.addItem("Particles Only", SimulationMode.PARTICLE)
        quantum_layout.addRow("Display mode:", self.mode_combo)

        self.detector_checkbox = QCheckBox("Enable which-path detector")
        self.detector_checkbox.setToolTip(
            "When enabled, measuring which slit each particle takes destroys interference."
        )
        quantum_layout.addRow(self.detector_checkbox)

        self.ghost_checkbox = QCheckBox("Show classical comparison curve")
        self.ghost_checkbox.setChecked(True)
        quantum_layout.addRow(self.ghost_checkbox)

        self.root_layout.addWidget(quantum_group)

        # --- Action Buttons ---
        btn_row = QHBoxLayout()
        self.emit_button = QPushButton("Fire 250 Particles")
        self.clear_button = QPushButton("Clear Hits")
        btn_row.addWidget(self.emit_button)
        btn_row.addWidget(self.clear_button)
        self.root_layout.addLayout(btn_row)

        self.reset_button = QPushButton("Reset Defaults")
        self.root_layout.addWidget(self.reset_button)

        # --- Inline Validation Message ---
        self.status_label = QLabel("Ready.")
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet("color: #7ee787; font-size: 12px;")
        self.root_layout.addWidget(self.status_label)

        self.root_layout.addStretch()
        self._connect_signals()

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

    def _connect_signals(self) -> None:
        """Connect all GUI widgets to internal handlers."""
        sliders = (
            (self.wavelength_slider, self.wavelength_label),
            (self.separation_slider, self.separation_label),
            (self.slit_width_slider, self.slit_width_label),
            (self.distance_slider, self.distance_label),
            (self.screen_width_slider, self.screen_width_label),
        )
        for slider, label in sliders:
            slider.valueChanged.connect(
                lambda val, s=slider, lbl=label: self._on_slider_changed(s, lbl, val)
            )

        self.particle_combo.currentIndexChanged.connect(self._emit_parameters)
        self.mode_combo.currentIndexChanged.connect(self._emit_parameters)
        self.detector_checkbox.toggled.connect(self._emit_parameters)
        self.ghost_checkbox.toggled.connect(self.ghost_curve_toggled.emit)

        self.emit_button.clicked.connect(lambda: self.emit_particles_requested.emit(250))
        self.clear_button.clicked.connect(self.clear_particles_requested.emit)
        self.reset_button.clicked.connect(self.reset_defaults)

    def _on_slider_changed(self, slider: QSlider, label: QLabel, value: int) -> None:
        """Update the readout label and emit validated parameters."""
        scale = float(slider.property("scale"))
        unit = str(slider.property("unit"))
        label.setText(f"{value / scale:.2f}{unit}")
        self._emit_parameters()

    def build_parameters(self) -> SimulationParameters:
        """Read current UI controls and construct validated SimulationParameters."""
        return SimulationParameters(
            wavelength=self.wavelength_slider.value() / 100.0,
            slit_separation=self.separation_slider.value() / 100.0,
            slit_width=self.slit_width_slider.value() / 100.0,
            screen_distance=self.distance_slider.value() / 10.0,
            screen_width=self.screen_width_slider.value() / 10.0,
            num_points=240,
            detector_enabled=self.detector_checkbox.isChecked(),
            particle_type=self.particle_combo.currentData(),
            mode=self.mode_combo.currentData(),
        )

    def _emit_parameters(self) -> None:
        """Validate and emit updated parameters, displaying inline errors instead of crashing."""
        try:
            params = self.build_parameters()
        except ValidationError as exc:
            self.status_label.setText(f"Invalid setting: {exc}")
            self.status_label.setStyleSheet("color: #ff7b72; font-size: 12px;")
            return

        state_text = (
            "Detector ON (classical sum)"
            if params.detector_enabled
            else "Quantum interference"
        )
        self.status_label.setText(f"Active: {state_text}")
        self.status_label.setStyleSheet("color: #7ee787; font-size: 12px;")
        self.parameters_changed.emit(params)

    def reset_defaults(self) -> None:
        """Restore all sliders and options to their default values."""
        self.blockSignals(True)
        self.wavelength_slider.setValue(50)
        self.separation_slider.setValue(200)
        self.slit_width_slider.setValue(30)
        self.distance_slider.setValue(100)
        self.screen_width_slider.setValue(100)
        self.particle_combo.setCurrentIndex(0)
        self.mode_combo.setCurrentIndex(0)
        self.detector_checkbox.setChecked(False)
        self.ghost_checkbox.setChecked(True)
        self.blockSignals(False)
        self._emit_parameters()