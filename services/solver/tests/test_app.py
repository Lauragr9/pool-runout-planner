import pytest

import app as app_module
from client import LayoutsUnavailable


@pytest.fixture
def client():
    return app_module.app.test_client()


SIMPLE_LAYOUT = {
    "cue": {"x": 50.0, "y": 25.0},
    # collinear with the cue and pocket (0, 0), same fixture test_engine.py
    # already proved is a clean runout
    "balls": [{"number": 1, "x": 20.0, "y": 10.0}],
}


def test_solve_layout_returns_503_when_layouts_is_unavailable(client, monkeypatch):
    def _raise(layout_id):
        raise LayoutsUnavailable("layouts service unavailable")

    monkeypatch.setattr(app_module, "get_layout", _raise)
    response = client.post("/layouts/1/solve", json={})
    assert response.status_code == 503


def test_solve_layout_returns_404_when_layout_does_not_exist(client, monkeypatch):
    monkeypatch.setattr(app_module, "get_layout", lambda layout_id: None)
    response = client.post("/layouts/999/solve", json={})
    assert response.status_code == 404


def test_solve_layout_returns_400_for_an_invalid_game_mode(client, monkeypatch):
    monkeypatch.setattr(app_module, "get_layout", lambda layout_id: SIMPLE_LAYOUT)
    response = client.post("/layouts/1/solve", json={"game_mode": "snooker"})
    assert response.status_code == 400


def test_solve_layout_returns_200_and_the_solve_result(client, monkeypatch, clean_db):
    monkeypatch.setattr(app_module, "get_layout", lambda layout_id: SIMPLE_LAYOUT)
    response = client.post("/layouts/1/solve", json={})
    assert response.status_code == 200
    body = response.get_json()
    assert body["possible"] is True
    assert body["order"][0]["ball"] == 1


def test_get_solve_returns_null_when_nothing_was_solved_yet(client, clean_db):
    response = client.get("/solves/12345")
    assert response.status_code == 200
    assert response.get_json() is None


def test_get_solve_returns_the_latest_solve_after_solving(client, monkeypatch, clean_db):
    monkeypatch.setattr(app_module, "get_layout", lambda layout_id: SIMPLE_LAYOUT)
    client.post("/layouts/42/solve", json={})
    response = client.get("/solves/42")
    assert response.status_code == 200
    body = response.get_json()
    assert body["possible"] is True
