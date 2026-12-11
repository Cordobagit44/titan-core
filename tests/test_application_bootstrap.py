import sqlite3
from pathlib import Path

import pytest

from titan.bootstrap import bootstrap
from titan.core.investigation import InvestigationStatus


def test_bootstrap_wires_sqlite_application(
    tmp_path: Path,
) -> None:
    database = str(
        tmp_path / "titan.db",
    )

    application = bootstrap(
        database,
    )

    investigation = application.create_investigation(
        title="Mars anomaly",
        purpose="Find evidence",
    )

    application.activate_investigation(
        investigation.id,
    )

    restored = application.get_investigation(
        investigation.id,
    )

    assert restored.id == investigation.id
    assert restored.status is InvestigationStatus.ACTIVE

    listed = application.list_investigations()

    assert len(listed) == 1
    assert listed[0].id == restored.id
    assert listed[0].status is InvestigationStatus.ACTIVE

    application.close()


def test_bootstrap_exposes_application_use_cases(
    tmp_path: Path,
) -> None:
    application = bootstrap(
        str(
            tmp_path / "titan.db",
        )
    )

    assert callable(application.create_investigation)
    assert callable(application.activate_investigation)
    assert callable(application.add_hypothesis)
    assert callable(application.add_assessment)
    assert callable(application.add_evidence)
    assert callable(application.add_claim)
    assert callable(application.add_interpretation)
    assert callable(application.add_thesis)
    assert callable(application.confirm_hypothesis)
    assert callable(application.reject_hypothesis)
    assert callable(application.remove_hypothesis)
    assert callable(application.close_investigation)
    assert callable(application.reopen_investigation)
    assert callable(application.get_investigation)
    assert callable(application.get_latest_assessment)
    assert callable(application.list_investigations)

    application.close()


def test_bootstrap_exposes_latest_persisted_assessment(
    tmp_path: Path,
) -> None:
    application = bootstrap(str(tmp_path / "titan.db"))
    investigation = application.create_investigation(
        title="Mars anomaly",
        purpose="Evaluate evidence",
    )
    thesis = application.add_thesis(
        investigation.id,
        "The anomaly is geological.",
    )
    application.add_assessment(
        investigation.id,
        thesis.id,
        "The initial evidence is limited.",
    )
    latest = application.add_assessment(
        investigation.id,
        thesis.id,
        "New evidence strengthens the thesis.",
    )

    found = application.get_latest_assessment(investigation.id, thesis.id)

    assert found == latest
    application.close()


def test_application_close_releases_sqlite_resources(
    tmp_path: Path,
) -> None:
    application = bootstrap(
        str(
            tmp_path / "titan.db",
        )
    )

    application.close()

    with pytest.raises(
        sqlite3.ProgrammingError,
        match="Cannot operate on a closed database",
    ):
        application.list_investigations()
