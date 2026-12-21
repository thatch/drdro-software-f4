"""Plot coordinates and tolerance stay in millimetres."""
from types import SimpleNamespace

import pytest

from dro.dispatchers import saving_dispatcher


@pytest.mark.parametrize("factor", [1.0, 1 / 25.4])
def test_plot_and_overlay_use_same_mm_in_either_display_unit(tmp_path, monkeypatch, factor):
    # FloatView creates its pattern dispatchers at import time.
    monkeypatch.setattr(saving_dispatcher, "SETTINGS_FOLDER", tmp_path)
    from dro.components.plot.coords_overlay import CoordsOverlay
    from dro.components.plot.float_view import FloatView

    formats = SimpleNamespace(factor=factor, position_tolerance=0.05)
    x, y = [SimpleNamespace(axis_name=name, scaledPosition=mm * factor,
                            formats=formats, spindleMode=False)
            for name, mm in [("X", 25.4), ("Y", -12.7)]]
    app = SimpleNamespace(axes=[x, y], formats=formats, manager=SimpleNamespace(current="plot"),
                          board=SimpleNamespace(connected=True))
    view = SimpleNamespace(app=app, plane_h_index=0, plane_v_index=1,
                           scene_canvas=SimpleNamespace(selected_point=0),
                           active_points=[(25.44, -12.7)])
    FloatView.update_tick(view)
    assert view.at_position
    assert view.tool_x == pytest.approx(25.4)
    assert view.tool_y == pytest.approx(-12.7)

    label = SimpleNamespace(text="")
    overlay = SimpleNamespace(plane_h_index=0, plane_v_index=1, selected_x=25.44,
                              _tool_labels=[], _sel_labels=[], _dtg_labels=[(0, x, label)])
    CoordsOverlay._update_values(overlay)
    assert label.text == "X: 0.040"

    y.scaledPosition += 0.04 * factor  # radial distance now exceeds the tolerance
    FloatView.update_tick(view)
    assert not view.at_position

    y.scaledPosition = -12.7 * factor
    app.board.connected = False
    FloatView.update_tick(view)
    assert not view.at_position
