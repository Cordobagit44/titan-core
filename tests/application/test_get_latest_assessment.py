from datetime import UTC, datetime, timedelta

import pytest

from titan.application.get_latest_assessment import GetLatestAssessment
from titan.application.in_memory_investigation_repository import (
    InMemoryInvestigationRepository,
)
from titan.core.assessment import Assessment
from titan.core.investigation import Investigation, InvestigationId
from titan.core.thesis import Thesis, ThesisId


def create_saved_investigation() -> tuple[InMemoryInvestigationRepository, Investigation, Thesis]:
    repository = InMemoryInvestigationRepository()
    investigation = Investigation.create("Mars anomaly", "Evaluate evidence")
    thesis = Thesis(statement="The anomaly is geological.")
    investigation.add_thesis(thesis)
    investigation.pull_events()
    repository.save(investigation)
    return repository, investigation, thesis


def test_get_latest_assessment_returns_chronologically_latest() -> None:
    repository, investigation, thesis = create_saved_investigation()
    recorded_at = datetime(2026, 8, 25, 13, 0, tzinfo=UTC)
    latest = Assessment(
        thesis_id=thesis.id,
        narrative="New evidence strengthens the thesis.",
        recorded_at=recorded_at,
    )
    investigation.add_assessment(latest)
    investigation.add_assessment(
        Assessment(
            thesis_id=thesis.id,
            narrative="The initial evidence was limited.",
            recorded_at=recorded_at - timedelta(hours=1),
        )
    )
    investigation.pull_events()

    found = GetLatestAssessment(repository)(investigation.id, thesis.id)

    assert found is latest
    assert investigation.pull_events() == []


def test_get_latest_assessment_returns_none_without_assessments() -> None:
    repository, investigation, thesis = create_saved_investigation()

    assert GetLatestAssessment(repository)(investigation.id, thesis.id) is None


def test_get_latest_assessment_rejects_missing_investigation() -> None:
    repository = InMemoryInvestigationRepository()

    with pytest.raises(LookupError, match="investigation not found"):
        GetLatestAssessment(repository)(InvestigationId.new(), ThesisId.new())


def test_get_latest_assessment_rejects_unknown_thesis() -> None:
    repository, investigation, _ = create_saved_investigation()

    with pytest.raises(LookupError, match="thesis not found"):
        GetLatestAssessment(repository)(investigation.id, ThesisId.new())
