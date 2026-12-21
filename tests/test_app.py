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
    assert at.title[0].value.endswith("Calorie Counter")


def test_adding_food_writes_the_log(app):
    at, tmp_path = app
    add = next(b for b in at.button if b.label == "Add to meal")
    add.click().run()
    assert not at.exception
    assert (tmp_path / "meal_log.csv").exists()
    assert any("added to" in s.value for s in at.success)


def test_demo_week_and_profile(app):
    at, tmp_path = app
    next(b for b in at.sidebar.button if b.label == "Load sample week").click().run()
    assert not at.exception
    assert (tmp_path / "profile.json").exists()
    assert any(m.label == "Daily target" for m in at.metric)


def test_deleting_food_removes_it_from_the_log(app):
    at, tmp_path = app
    next(b for b in at.button if b.label == "Add to meal").click().run()
    delete = next(b for b in at.button if b.label == "🗑️")
    delete.click().run()
    assert not at.exception
    assert any("deleted" in s.value for s in at.success)
    lines = (tmp_path / "meal_log.csv").read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1  # only the header is left


def test_profile_form_saves_profile(app):
    at, tmp_path = app
    at.sidebar.radio[0].set_value("Female")
    at.sidebar.number_input[0].set_value(30)
    next(b for b in at.sidebar.button if b.label == "Save profile").click().run()
    assert not at.exception
    saved = (tmp_path / "profile.json").read_text(encoding="utf-8")
    assert '"sex": "Female"' in saved and '"age": 30' in saved
