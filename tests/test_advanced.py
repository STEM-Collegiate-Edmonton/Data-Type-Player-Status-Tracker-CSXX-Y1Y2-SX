import pytest

from program_loader import FIELDS, run_tracker


@pytest.fixture
def tracker(monkeypatch):
    return run_tracker("advanced", monkeypatch)


def test_reassigning_variables(tracker):
    fields = tracker.fields()
    reports = tracker.status_reports(fields, require_labels=False)
    assert reports, "Print all five starting values before changing the variables."
    end, starting, _ = reports[0]
    at_end = tracker.events[end].values
    for field, (required_type, _) in FIELDS.items():
        name = fields[field]
        value = starting[field]
        assert at_end.get(name) == value, f"Finish printing the starting status before changing {name}."
        assert name in tracker.namespace and tracker.namespace[name] != value, (
            f"Reassign {name} to a different value after printing the starting status."
        )
        assert type(tracker.namespace[name]) is type(value) is required_type, (
            f"Keep {name} as {required_type.__name__} when you reassign it."
        )


def test_updated_status(tracker):
    fields = tracker.fields()
    reports = tracker.status_reports(fields)
    assert len(reports) >= 2, "Print all five values from the variables again after the starting status."
    _, updated, clearly_labeled = reports[-1]
    assert clearly_labeled, "Label the updated status so readers can distinguish it from the starting status."
    assert updated == {field: tracker.namespace[name] for field, name in fields.items()}, (
        "Print the updated values after reassigning the player variables."
    )
