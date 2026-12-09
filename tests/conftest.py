from pathlib import Path

import pytest


RUBRIC = {
    "basic": {
        "Player Name": (2, ("test_player_name",)),
        "Player Level": (2, ("test_player_level",)),
        "Player Health": (2, ("test_player_health",)),
        "Number of Lives": (2, ("test_number_of_lives",)),
        "Key Status": (2, ("test_key_status",)),
        "Variable Naming": (2, ("test_variable_naming",)),
        "Starting Status": (4, ("test_starting_status",)),
    },
    "advanced": {
        "Reassigning Variables": (2, ("test_reassigning_variables",)),
        "Updated Status": (2, ("test_updated_status",)),
    },
}


def rubric_key(nodeid):
    path, _, test = nodeid.partition("::")
    return Path(path).stem.removeprefix("test_"), test.partition("[")[0]


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    level, test = rubric_key(item.nodeid)
    if report.failed:
        for title, (marks, tests) in RUBRIC.get(level, {}).items():
            if test in tests:
                unit = "mark" if marks == 1 else "marks"
                report.sections.append(("RUBRIC", f"{level.title()} — {title} ({marks} {unit})"))
    return report


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_terminal_summary(terminalreporter):
    result = yield
    reports = {}
    for outcome in ("passed", "failed", "error", "skipped", "xfailed", "xpassed"):
        for report in terminalreporter.stats.get(outcome, ()):
            reports.setdefault(rubric_key(report.nodeid), []).append(report)

    deselected = {rubric_key(item.nodeid) for item in terminalreporter.stats.get("deselected", ())}
    terminalreporter.section("RUBRIC")
    for level, criteria in RUBRIC.items():
        if not any(key[0] == level for key in reports):
            continue
        terminalreporter.write_line(level.title())
        earned = 0
        available = 0
        complete_suite = True
        for title, (marks, tests) in criteria.items():
            keys = [(level, test) for test in tests]
            cases = [report for key in keys for report in reports.get(key, ())]
            available += marks
            if not cases or any(key not in reports or key in deselected for key in keys):
                complete_suite = False
                terminalreporter.write_line(f"  INCOMPLETE  {title}: —/{marks}")
                continue
            passed = all(report.passed and not getattr(report, "wasxfail", False) for report in cases)
            points = marks if passed else 0
            earned += points
            status = "PASS" if passed else "REVIEW"
            terminalreporter.write_line(f"  {status}  {title}: {points:g}/{marks:g}")
        if complete_suite:
            terminalreporter.write_line(f"  {level.title()} total: {earned:g}/{available:g}")
    return result
