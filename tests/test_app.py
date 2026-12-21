"""Smoke tests that run the real Streamlit script headlessly (no browser)."""

import pytest
from streamlit.testing.v1 import AppTest

import calorie_counter.config as config


@pytest.fixture
def app(tmp_path, monkeypatch):
    # Write the log and profile to a temporary folder, not the real data/ folder.
    monkeypatch.setattr(config, "MEAL_LOG_CSV", tmp_path / "meal_log.csv")
    monkeypatch.setattr(config, "PROFILE_JSON", tmp_path / "profile.json")
    at = AppTest.from_file("../app.py", default_timeout=30)
    at.run()
    return at, tmp_path


def test_app_starts_without_errors(app):
    at, _ = app
    assert not at.exception
    assert at.title[0].value.endswith("Kalori Sayacı")


def test_adding_food_writes_the_log(app):
    at, tmp_path = app
    add = next(b for b in at.button if b.label == "Öğüne ekle")
    add.click().run()
    assert not at.exception
    assert (tmp_path / "meal_log.csv").exists()
    assert any("eklendi" in s.value for s in at.success)


def test_demo_week_and_profile(app):
    at, tmp_path = app
    next(b for b in at.sidebar.button if b.label == "Örnek haftayı yükle").click().run()
    assert not at.exception
    assert (tmp_path / "profile.json").exists()
    assert any(m.label == "Günlük hedef" for m in at.metric)
