from dataclasses import dataclass
from datetime import UTC, datetime
from enum import Enum
from uuid import UUID, uuid4

from titan.core.assessment import Assessment, AssessmentId
from titan.core.claim import Claim
from titan.core.entity import Entity
from titan.core.evidence import Evidence
from titan.core.hypothesis import Hypothesis, HypothesisId, HypothesisStatus
from titan.core.interpretation import Interpretation
from titan.core.thesis import Thesis, ThesisId


class InvestigationStatus(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    CLOSED = "closed"


@dataclass(frozen=True)
class InvestigationId:
    value: UUID

    @classmethod
    def new(cls) -> "InvestigationId":
        return cls(value=uuid4())


@dataclass(frozen=True)
class InvestigationCreated:
    investigation_id: InvestigationId
    title: str


@dataclass(frozen=True)
class InvestigationActivated:
    investigation_id: InvestigationId


@dataclass(frozen=True)
class InvestigationClosed:
    investigation_id: InvestigationId
    closed_at: datetime


@dataclass(frozen=True)
class InvestigationReopened:
    investigation_id: InvestigationId


@dataclass(frozen=True)
class HypothesisAdded:
    investigation_id: InvestigationId
    hypothesis_statement: str


@dataclass(frozen=True)
class HypothesisRemoved:
    investigation_id: InvestigationId
    hypothesis_id: HypothesisId


@dataclass(frozen=True)
class ThesisAdded:
    investigation_id: InvestigationId
    thesis_id: ThesisId


@dataclass(frozen=True)
class AssessmentAdded:
    investigation_id: InvestigationId
    assessment_id: AssessmentId
    thesis_id: ThesisId
    recorded_at: datetime


type DomainEvent = (
    InvestigationCreated
    | InvestigationActivated
    | InvestigationClosed
    | InvestigationReopened
    | HypothesisAdded
    | HypothesisRemoved
    | ThesisAdded
    | AssessmentAdded
)


class Investigation(Entity[DomainEvent]):
    def __init__(
        self,
        investigation_id: InvestigationId,
        title: str,
        purpose: str,
    ) -> None:
        super().__init__()

        self.id = investigation_id
        self.title = title
        self.purpose = purpose
        self.status = InvestigationStatus.DRAFT
        self.closed_at: datetime | None = None
        self._hypotheses: list[Hypothesis] = []
        self._theses: list[Thesis] = []
        self._assessments: list[Assessment] = []

        self._record_event(
            InvestigationCreated(
                investigation_id=self.id,
                title=title,
            )
        )

    @classmethod
    def create(
        cls,
        title: str,
        purpose: str,
    ) -> "Investigation":
        if not title.strip():
            raise ValueError("title must not be empty")

        if not purpose.strip():
            raise ValueError("purpose must not be empty")

        return cls(
            investigation_id=InvestigationId.new(),
            title=title,
            purpose=purpose,
        )

    @classmethod
    def restore(
        cls,
        investigation_id: InvestigationId,
        title: str,
        purpose: str,
        status: InvestigationStatus,
        hypotheses: tuple[Hypothesis, ...],
        theses: tuple[Thesis, ...] = (),
        assessments: tuple[Assessment, ...] = (),
        closed_at: datetime | None = None,
    ) -> "Investigation":
        normalized_statements = [hypothesis.statement.strip() for hypothesis in hypotheses]

        if len(normalized_statements) != len(set(normalized_statements)):
            raise ValueError("hypothesis already exists")

        evidence_ids = [
            evidence.id for hypothesis in hypotheses for evidence in hypothesis.evidences
        ]

        if len(evidence_ids) != len(set(evidence_ids)):
            raise ValueError("evidence already belongs to another hypothesis")

        claim_ids = [claim.id for hypothesis in hypotheses for claim in hypothesis.claims]

        if len(claim_ids) != len(set(claim_ids)):
            raise ValueError("claim already belongs to another hypothesis")

        interpretation_ids = [
            interpretation.id
            for hypothesis in hypotheses
            for interpretation in hypothesis.interpretations
        ]

        if len(interpretation_ids) != len(set(interpretation_ids)):
            raise ValueError("interpretation already belongs to another hypothesis")

        thesis_ids = [thesis.id for thesis in theses]

        if len(thesis_ids) != len(set(thesis_ids)):
            raise ValueError("thesis already exists")

        assessment_ids = [assessment.id for assessment in assessments]

        if len(assessment_ids) != len(set(assessment_ids)):
            raise ValueError("assessment already exists")

        if any(assessment.thesis_id not in set(thesis_ids) for assessment in assessments):
            raise ValueError("assessment thesis not found")

        investigation = cls(
            investigation_id=investigation_id,
            title=title,
            purpose=purpose,
        )

        investigation.status = status
        investigation.closed_at = closed_at
        investigation._hypotheses.extend(hypotheses)
        investigation._theses.extend(theses)
        investigation._assessments.extend(assessments)
        investigation.pull_events()

        return investigation

    @property
    def hypotheses(self) -> tuple[Hypothesis, ...]:
        return tuple(self._hypotheses)

    @property
    def theses(self) -> tuple[Thesis, ...]:
        return tuple(self._theses)

    @property
    def assessments(self) -> tuple[Assessment, ...]:
        return tuple(self._assessments)

    def latest_assessment_for(self, thesis_id: ThesisId) -> Assessment | None:
        if not any(thesis.id == thesis_id for thesis in self._theses):
            raise LookupError("thesis not found")

        matching_assessments = [
            (attachment_order, assessment)
            for attachment_order, assessment in enumerate(self._assessments)
            if assessment.thesis_id == thesis_id
        ]

        if not matching_assessments:
            return None

        return max(
            matching_assessments,
            key=lambda attached: (attached[1].recorded_at, attached[0]),
        )[1]

    def add_assessment(self, assessment: Assessment) -> None:
        if self.status is InvestigationStatus.CLOSED:
            raise ValueError("investigation is closed")

        if not any(thesis.id == assessment.thesis_id for thesis in self._theses):
            raise LookupError("thesis not found")

        if any(existing.id == assessment.id for existing in self._assessments):
            raise ValueError("assessment already exists")

        self._assessments.append(assessment)
        self._record_event(
            AssessmentAdded(
                investigation_id=self.id,
                assessment_id=assessment.id,
                thesis_id=assessment.thesis_id,
                recorded_at=assessment.recorded_at,
            )
        )

    def add_thesis(self, thesis: Thesis) -> None:
        if self.status is InvestigationStatus.CLOSED:
            raise ValueError("investigation is closed")

        if any(existing.id == thesis.id for existing in self._theses):
            raise ValueError("thesis already exists")

        self._theses.append(thesis)
        self._record_event(
            ThesisAdded(
                investigation_id=self.id,
                thesis_id=thesis.id,
            )
        )

    def find_hypothesis(
        self,
        hypothesis_id: HypothesisId,
    ) -> Hypothesis | None:
        return next(
            (hypothesis for hypothesis in self._hypotheses if hypothesis.id == hypothesis_id),
            None,
        )

    def add_evidence(
        self,
        hypothesis_id: HypothesisId,
        evidence: Evidence,
    ) -> Hypothesis:
        if self.status is InvestigationStatus.CLOSED:
            raise ValueError("investigation is closed")

        hypothesis = self.find_hypothesis(
            hypothesis_id,
        )

        if hypothesis is None:
            raise LookupError(
                "hypothesis not found",
            )

        if any(
            existing.id == evidence.id
            for owner in self._hypotheses
            if owner.id != hypothesis.id
            for existing in owner.evidences
        ):
            raise ValueError(
                "evidence already belongs to another hypothesis",
            )

        hypothesis.add_evidence(
            evidence,
        )

        return hypothesis

    def add_claim(
        self,
        hypothesis_id: HypothesisId,
        claim: Claim,
    ) -> Hypothesis:
        if self.status is InvestigationStatus.CLOSED:
            raise ValueError("investigation is closed")

        hypothesis = self.find_hypothesis(
            hypothesis_id,
        )

        if hypothesis is None:
            raise LookupError(
                "hypothesis not found",
            )

        if any(
            existing.id == claim.id
            for owner in self._hypotheses
            if owner.id != hypothesis.id
            for existing in owner.claims
        ):
            raise ValueError(
                "claim already belongs to another hypothesis",
            )

        hypothesis.add_claim(
            claim,
        )

        return hypothesis

    def add_interpretation(
        self,
        hypothesis_id: HypothesisId,
        interpretation: Interpretation,
    ) -> Hypothesis:
        if self.status is InvestigationStatus.CLOSED:
            raise ValueError("investigation is closed")

        hypothesis = self.find_hypothesis(hypothesis_id)

        if hypothesis is None:
            raise LookupError("hypothesis not found")

        if any(
            existing.id == interpretation.id
            for owner in self._hypotheses
            if owner.id != hypothesis.id
            for existing in owner.interpretations
        ):
            raise ValueError(
                "interpretation already belongs to another hypothesis",
            )

        hypothesis.add_interpretation(interpretation)

        return hypothesis

    def confirm_hypothesis(
        self,
        hypothesis_id: HypothesisId,
    ) -> Hypothesis:
        if self.status is InvestigationStatus.CLOSED:
            raise ValueError("investigation is closed")

        hypothesis = self.find_hypothesis(
            hypothesis_id,
        )

        if hypothesis is None:
            raise LookupError(
                "hypothesis not found",
            )

        hypothesis.confirm()

        return hypothesis

    def reject_hypothesis(
        self,
        hypothesis_id: HypothesisId,
    ) -> Hypothesis:
        if self.status is InvestigationStatus.CLOSED:
            raise ValueError("investigation is closed")

        hypothesis = self.find_hypothesis(
            hypothesis_id,
        )

        if hypothesis is None:
            raise LookupError(
                "hypothesis not found",
            )

        hypothesis.reject()

        return hypothesis

    def add_hypothesis(
        self,
        statement: str,
    ) -> None:
        if self.status is InvestigationStatus.CLOSED:
            raise ValueError("investigation is closed")

        hypothesis = Hypothesis(statement=statement)

        if any(
            existing.statement.strip() == hypothesis.statement.strip()
            for existing in self._hypotheses
        ):
            raise ValueError("hypothesis already exists")

        self._hypotheses.append(hypothesis)

        self._record_event(
            HypothesisAdded(
                investigation_id=self.id,
                hypothesis_statement=hypothesis.statement,
            )
        )

    def remove_hypothesis(
        self,
        hypothesis_id: HypothesisId,
    ) -> None:
        if self.status is InvestigationStatus.CLOSED:
            raise ValueError("investigation is closed")

        hypothesis = self.find_hypothesis(
            hypothesis_id,
        )

        if hypothesis is None:
            raise LookupError(
                "hypothesis not found",
            )

        if hypothesis.status is not HypothesisStatus.PENDING:
            raise ValueError(
                "decided hypothesis cannot be removed",
            )

        self._hypotheses.remove(
            hypothesis,
        )

        self._record_event(
            HypothesisRemoved(
                investigation_id=self.id,
                hypothesis_id=hypothesis.id,
            )
        )

    def activate(self) -> None:
        if self.status is InvestigationStatus.CLOSED:
            raise ValueError("investigation is closed")

        if self.status is InvestigationStatus.ACTIVE:
            raise ValueError("investigation is already active")

        self.status = InvestigationStatus.ACTIVE

        self._record_event(
            InvestigationActivated(
                investigation_id=self.id,
            )
        )

    def close(self) -> None:
        if self.status is InvestigationStatus.CLOSED:
            raise ValueError("investigation is already closed")

        closed_at = datetime.now(UTC)

        self.status = InvestigationStatus.CLOSED
        self.closed_at = closed_at

        self._record_event(
            InvestigationClosed(
                investigation_id=self.id,
                closed_at=closed_at,
            )
        )

    def reopen(self) -> None:
        if self.status is not InvestigationStatus.CLOSED:
            raise ValueError("investigation is not closed")

        self.status = InvestigationStatus.ACTIVE
        self.closed_at = None

        self._record_event(
            InvestigationReopened(
                investigation_id=self.id,
            )
        )
