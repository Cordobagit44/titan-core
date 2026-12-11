from titan.application.investigation_repository import InvestigationRepository
from titan.core.assessment import Assessment
from titan.core.investigation import InvestigationId
from titan.core.thesis import ThesisId


class GetLatestAssessment:
    def __init__(self, repository: InvestigationRepository) -> None:
        self._repository = repository

    def __call__(
        self,
        investigation_id: InvestigationId,
        thesis_id: ThesisId,
    ) -> Assessment | None:
        investigation = self._repository.get(investigation_id)

        if investigation is None:
            raise LookupError("investigation not found")

        return investigation.latest_assessment_for(thesis_id)
