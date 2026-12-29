"""3D OpenGL viewport for visualizing the double-slit experiment."""

import numpy as np
import pyqtgraph.opengl as gl

from services.simulation_models import SimulationParameters, SimulationResult


class Viewport3D(gl.GLViewWidget):
    """Interactive 3D scene rendering the emitter, double-slit barrier, waves, and screen."""

    def __init__(self, parent=None) -> None:
        """Initialize the OpenGL viewport, camera, grid, emitter, and screen frame."""
        super().__init__(parent)
        self.setBackgroundColor("#0d1117")
        self.setCameraPosition(distance=24, elevation=22, azimuth=-42)
        self.opts["center"] = gl.Vector(0.0, 0.0, 4.0)

        self._current_result: SimulationResult | None = None
        self._show_ghost_curve: bool = True
        self._phase: float = 0.0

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

        # Observation screen outline
        self._screen_frame = gl.GLLinePlotItem(
            color=(0.65, 0.75, 0.9, 0.8),
            width=2.0,
            mode="line_strip",
        )
        self.addItem(self._screen_frame)
        self._rebuild_screen_frame(screen_distance=10.0, screen_width=10.0)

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