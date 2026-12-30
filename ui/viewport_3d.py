"""3D OpenGL viewport for visualizing the double-slit experiment."""

import math
import random

import numpy as np
import pyqtgraph.opengl as gl
from PyQt6.QtGui import QVector3D

from services.simulation_models import ParticleImpact, SimulationMode, SimulationResult


class Viewport3D(gl.GLViewWidget):
    """Interactive 3D scene rendering the emitter, double-slit barrier, waves, particles, and screen."""

    def __init__(self, parent=None) -> None:
        """Initialize the OpenGL viewport and all 3D visual elements."""
        super().__init__(parent)
        self.setBackgroundColor("#0d1117")
        self.setCameraPosition(distance=24, elevation=22, azimuth=-42)
        self.opts["center"] = QVector3D(0.0, 0.0, 4.0)

        self._current_result: SimulationResult | None = None
        self._show_ghost_curve: bool = True
        self._phase: float = 0.0
        self._current_color: tuple[float, float, float] = (0.3, 0.85, 1.0)
        self._impact_points: list[list[float]] = []
        self._impact_colors: list[list[float]] = []

        # Particles currently traveling from emitter -> slit -> screen
        # Each dict stores: target, slit_y, progress, speed, delay, rgb, alpha
        self._in_flight: list[dict] = []

        # Floor grid for spatial reference
        grid = gl.GLGridItem()
        grid.setSize(x=24, y=36, z=0)
        grid.setSpacing(x=2, y=2, z=2)
        grid.translate(0.0, 0.0, 4.0)
        grid.setColor((70, 80, 100, 90))
        self.addItem(grid)

        # Particle/wave emitter placed at z = -4.0
        self._emitter = gl.GLScatterPlotItem(
            pos=np.array([[0.0, 0.0, -4.0]], dtype=np.float32),
            color=np.array([[1.0, 0.9, 0.3, 1.0]], dtype=np.float32),
            size=16,
            pxMode=True,
        )
        self.addItem(self._emitter)

        # Double-slit barrier segments (left, middle, right) at z = 0
        self._barrier_segments: list[gl.GLBoxItem] = []
        for _ in range(3):
            box = gl.GLBoxItem(color=(90, 105, 130, 210))
            self._barrier_segments.append(box)
            self.addItem(box)

        # Which-path detector indicator markers near each slit
        self._detector_markers = gl.GLScatterPlotItem(size=14, pxMode=True)
        self.addItem(self._detector_markers)

        # Observation screen outline
        self._screen_frame = gl.GLLinePlotItem(
            color=(0.65, 0.75, 0.9, 0.8),
            width=2.0,
            mode="line_strip",
        )
        self.addItem(self._screen_frame)

        # Active intensity curve and optional classical "ghost" comparison curve
        self._active_curve = gl.GLLinePlotItem(width=3.0, mode="line_strip")
        self._ghost_curve = gl.GLLinePlotItem(
            color=(0.8, 0.8, 0.85, 0.45),
            width=1.8,
            mode="line_strip",
        )
        self.addItem(self._active_curve)
        self.addItem(self._ghost_curve)

        # Propagating wave rays from both slits toward the screen
        self._wave_slit1 = gl.GLLinePlotItem(width=2.0, mode="line_strip")
        self._wave_slit2 = gl.GLLinePlotItem(width=2.0, mode="line_strip")
        self.addItem(self._wave_slit1)
        self.addItem(self._wave_slit2)

        # Moving particles traveling through 3D space
        self._flight_scatter = gl.GLScatterPlotItem(size=8, pxMode=True)
        self.addItem(self._flight_scatter)

        # Accumulated particle hits on the screen
        self._impacts_scatter = gl.GLScatterPlotItem(size=6, pxMode=True)
        self.addItem(self._impacts_scatter)

        self._rebuild_barrier(slit_separation=2.0, slit_width=0.3, detector_enabled=False)
        self._rebuild_screen_frame(screen_distance=10.0, screen_width=10.0)

    def _rebuild_barrier(
        self,
        slit_separation: float,
        slit_width: float,
        detector_enabled: bool,
        wall_width: float = 10.0,
        wall_height: float = 4.0,
        wall_thickness: float = 0.25,
    ) -> None:
        """Position the three solid wall segments around the two open slits."""
        half_wall = wall_width / 2.0
        half_d = slit_separation / 2.0
        half_a = slit_width / 2.0
        half_h = wall_height / 2.0
        half_t = wall_thickness / 2.0

        spans = [
            (-half_wall, -half_d - half_a),
            (-half_d + half_a, half_d - half_a),
            (half_d + half_a, half_wall),
        ]
        for box, (y_start, y_end) in zip(self._barrier_segments, spans):
            width = max(0.01, y_end - y_start)
            box.resetTransform()
            box.setSize(x=wall_height, y=width, z=wall_thickness)
            box.translate(-half_h, y_start, -half_t)

        if detector_enabled:
            pts = np.array(
                [
                    [half_h + 0.25, -half_d, 0.0],
                    [half_h + 0.25, half_d, 0.0],
                ],
                dtype=np.float32,
            )
            colors = np.array(
                [
                    [1.0, 0.25, 0.25, 1.0],
                    [1.0, 0.25, 0.25, 1.0],
                ],
                dtype=np.float32,
            )
            self._detector_markers.setData(pos=pts, color=colors)
        else:
            self._detector_markers.setData(
                pos=np.empty((0, 3), dtype=np.float32),
                color=np.empty((0, 4), dtype=np.float32),
            )

    def _rebuild_screen_frame(
        self, screen_distance: float, screen_width: float, screen_height: float = 4.0
    ) -> None:
        """Update the rectangular wireframe representing the observation screen."""
        hx = screen_height / 2.0
        hy = screen_width / 2.0
        z = screen_distance
        corners = np.array(
            [
                [-hx, -hy, z],
                [hx, -hy, z],
                [hx, hy, z],
                [-hx, hy, z],
                [-hx, -hy, z],
            ],
            dtype=np.float32,
        )
        self._screen_frame.setData(pos=corners)

    def _update_intensity_curves(
        self, result: SimulationResult, rgb: tuple[float, float, float]
    ) -> None:
        """Render the active and classical comparison intensity curves along the screen."""
        z_base = result.parameters.screen_distance
        scale_x = 3.2

        active_pts = np.array(
            [
                [intensity * scale_x, y, z_base]
                for y, intensity in zip(result.positions_y, result.active_intensities)
            ],
            dtype=np.float32,
        )
        self._active_curve.setData(pos=active_pts, color=(rgb[0], rgb[1], rgb[2], 1.0))

        if self._show_ghost_curve:
            ghost_pts = np.array(
                [
                    [intensity * scale_x, y, z_base + 0.05]
                    for y, intensity in zip(result.positions_y, result.classical_intensities)
                ],
                dtype=np.float32,
            )
            self._ghost_curve.setData(pos=ghost_pts)
        else:
            self._ghost_curve.setData(pos=np.empty((0, 3), dtype=np.float32))

    def _update_wave_rays(
        self, result: SimulationResult, rgb: tuple[float, float, float]
    ) -> None:
        """Draw animated sinusoidal waves propagating from each slit to the screen."""
        params = result.parameters
        if params.mode == SimulationMode.PARTICLE:
            empty = np.empty((0, 3), dtype=np.float32)
            self._wave_slit1.setData(pos=empty)
            self._wave_slit2.setData(pos=empty)
            return

        half_d = params.slit_separation / 2.0
        length = params.screen_distance
        k = (2.0 * math.pi) / params.wavelength
        samples = 140
        amp = 0.28

        pts1 = np.array(
            [
                [
                    amp * math.sin(k * (i / samples * length) - self._phase),
                    -half_d,
                    i / samples * length,
                ]
                for i in range(samples + 1)
            ],
            dtype=np.float32,
        )
        pts2 = np.array(
            [
                [
                    amp * math.sin(k * (i / samples * length) - self._phase),
                    half_d,
                    i / samples * length,
                ]
                for i in range(samples + 1)
            ],
            dtype=np.float32,
        )
        color = (rgb[0], rgb[1], rgb[2], 0.8)
        self._wave_slit1.setData(pos=pts1, color=color)
        self._wave_slit2.setData(pos=pts2, color=color)

    def update_simulation(
        self, result: SimulationResult, rgb: tuple[float, float, float]
    ) -> None:
        """Refresh geometry, intensity profiles, and wave visuals from a simulation result."""
        self._current_result = result
        self._current_color = rgb
        params = result.parameters

        self._rebuild_barrier(
            slit_separation=params.slit_separation,
            slit_width=params.slit_width,
            detector_enabled=params.detector_enabled,
        )
        self._rebuild_screen_frame(
            screen_distance=params.screen_distance,
            screen_width=params.screen_width,
        )
        self._emitter.setData(
            pos=np.array([[0.0, 0.0, -4.0]], dtype=np.float32),
            color=np.array([[rgb[0], rgb[1], rgb[2], 1.0]], dtype=np.float32),
        )
        self._update_intensity_curves(result, rgb)
        self._update_wave_rays(result, rgb)

        if params.mode == SimulationMode.WAVE:
            self._impacts_scatter.setData(
                pos=np.empty((0, 3), dtype=np.float32),
                color=np.empty((0, 4), dtype=np.float32),
            )
            self._flight_scatter.setData(
                pos=np.empty((0, 3), dtype=np.float32),
                color=np.empty((0, 4), dtype=np.float32),
            )
        else:
            self._refresh_impacts_buffer()

    def add_particle_impacts(
        self, impacts: list[ParticleImpact], rgb: tuple[float, float, float]
    ) -> None:
        """Queue newly sampled particles to fly from emitter through slits to the screen."""
        if self._current_result:
            half_d = self._current_result.parameters.slit_separation / 2.0
            half_a = self._current_result.parameters.slit_width / 2.0
        else:
            half_d = 1.0
            half_a = 0.15

        for idx, impact in enumerate(impacts):
            p = impact.position
            alpha = max(0.35, min(1.0, 0.35 + 0.65 * impact.intensity_at_hit))
            slit_center_y = -half_d if random.random() < 0.5 else half_d
            # Random position inside the actual slit opening
            slit_y = slit_center_y + random.uniform(-half_a, half_a)
            slit_x = random.uniform(-1.6, 1.6)
            self._in_flight.append(
                {
                    "target": [p.x, p.y, p.z],
                    "slit_x": slit_x,
                    "slit_y": slit_y,
                    "progress": 0.0,
                    "speed": random.uniform(0.028, 0.045),
                    "delay": idx * 0.008,
                    "rgb": rgb,
                    "alpha": alpha,
                }
            )

    def clear_particles(self) -> None:
        """Remove all recorded impacts and in-flight particles."""
        self._in_flight.clear()
        self._impact_points.clear()
        self._impact_colors.clear()
        self._refresh_impacts_buffer()
        self._flight_scatter.setData(
            pos=np.empty((0, 3), dtype=np.float32),
            color=np.empty((0, 4), dtype=np.float32),
        )

    def _refresh_impacts_buffer(self) -> None:
        """Upload the accumulated impact points to OpenGL."""
        if not self._impact_points:
            self._impacts_scatter.setData(
                pos=np.empty((0, 3), dtype=np.float32),
                color=np.empty((0, 4), dtype=np.float32),
            )
            return
        self._impacts_scatter.setData(
            pos=np.array(self._impact_points, dtype=np.float32),
            color=np.array(self._impact_colors, dtype=np.float32),
        )

    def _step_particles(self) -> None:
        """Advance all in-flight particles along emitter -> slit -> target trajectories."""
        if not self._in_flight:
            return

        if self._current_result and self._current_result.parameters.mode == SimulationMode.WAVE:
            self._flight_scatter.setData(
                pos=np.empty((0, 3), dtype=np.float32),
                color=np.empty((0, 4), dtype=np.float32),
            )
            return

        still_flying: list[dict] = []
        flight_positions: list[list[float]] = []
        flight_colors: list[list[float]] = []
        new_hits = False

        emitter = (0.0, 0.0, -4.0)
        split_t = 0.32  # 0..0.32: emitter -> slit, 0.32..1.0: slit -> screen

        for item in self._in_flight:
            if item["delay"] > 0.0:
                item["delay"] -= 0.04
                still_flying.append(item)
                continue

            item["progress"] += item["speed"]
            t = item["progress"]

            if t >= 1.0:
                self._impact_points.append(item["target"])
                r, g, b = item["rgb"]
                self._impact_colors.append([r, g, b, item["alpha"]])
                new_hits = True
                continue

            tx, ty, tz = item["target"]
            sx = item["slit_x"]
            sy = item["slit_y"]

            if t < split_t:
                u = t / split_t
                px = emitter[0] + (sx - emitter[0]) * u
                py = emitter[1] + (sy - emitter[1]) * u
                pz = emitter[2] + (0.0 - emitter[2]) * u
            else:
                u = (t - split_t) / (1.0 - split_t)
                px = sx + (tx - sx) * u
                py = sy + (ty - sy) * u
                pz = tz * u

            flight_positions.append([px, py, pz])
            r, g, b = item["rgb"]
            flight_colors.append([min(1.0, r + 0.2), min(1.0, g + 0.2), min(1.0, b + 0.2), 1.0])
            still_flying.append(item)

        self._in_flight = still_flying

        if flight_positions:
            self._flight_scatter.setData(
                pos=np.array(flight_positions, dtype=np.float32),
                color=np.array(flight_colors, dtype=np.float32),
            )
        else:
            self._flight_scatter.setData(
                pos=np.empty((0, 3), dtype=np.float32),
                color=np.empty((0, 4), dtype=np.float32),
            )

        if new_hits:
            self._refresh_impacts_buffer()

    def advance_phase(self, delta: float = 0.22) -> None:
        """Advance the wave phase and step in-flight particle positions."""
        self._phase = (self._phase + delta) % (2.0 * math.pi)
        if self._current_result is not None:
            self._update_wave_rays(self._current_result, self._current_color)
        self._step_particles()

    def set_ghost_curve_visible(self, visible: bool) -> None:
        """Toggle visibility of the classical comparison curve."""
        self._show_ghost_curve = visible
        if self._current_result is not None:
            self._update_intensity_curves(self._current_result, self._current_color)