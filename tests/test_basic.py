import re

import pytest

from program_loader import FIELDS, field_labels, plain_name, run_tracker


@pytest.fixture
def tracker(monkeypatch):
    return run_tracker("basic", monkeypatch)


def assert_player_variable(tracker, field):
    name = tracker.fields().get(field)
    expected_type = FIELDS[field][0]
    assert name in tracker.namespace, f"Store the player's {field} in a variable."
    assert type(tracker.namespace[name]) is expected_type, (
        f"Store the player's {field} as {expected_type.__name__}, "
        f"got {type(tracker.namespace[name]).__name__}."
    )


def test_player_name(tracker):
    assert_player_variable(tracker, "name")


def test_player_level(tracker):
    assert_player_variable(tracker, "level")


def test_player_health(tracker):
    assert_player_variable(tracker, "health")


def test_number_of_lives(tracker):
    assert_player_variable(tracker, "lives")


def test_key_status(tracker):
    assert_player_variable(tracker, "key")


def test_variable_naming(tracker):
    fields = tracker.fields()
    assert fields.keys() == FIELDS.keys(), "Use descriptive names for all five player variables."
    assert len(set(fields.values())) == len(FIELDS), "Give each player detail its own variable."
    for field, name in fields.items():
        assert re.fullmatch(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*", name), (
            f"Use snake_case for the {field} variable, currently {name!r}."
        )
        assert field in field_labels(plain_name(name)), f"Use a descriptive name for the {field} variable."


def test_starting_status(tracker):
    reports = tracker.status_reports(tracker.fields())
    assert reports, "Print all five starting values from their variables and label what each value means."
