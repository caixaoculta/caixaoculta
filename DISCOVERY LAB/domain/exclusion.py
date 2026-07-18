from typing import List, Optional, TypedDict

from domain.finding import Finding, ExclusionReason


class ExclusionRequest(TypedDict):
    finding_id: str
    reason: Optional[ExclusionReason]


class ExclusionResult(TypedDict):
    updated_findings: List[Finding]
    total_financial_impact: float
    invalid_finding_ids: List[str]


def apply_exclusions(
    findings: List[Finding],
    exclusion_requests: Optional[List[ExclusionRequest]],
) -> ExclusionResult:
    if exclusion_requests is None:
        exclusion_requests = []

    findings_by_id: dict[str, tuple[int, Finding]] = {
        finding.finding_id: (index, finding)
        for index, finding in enumerate(findings)
    }

    updated_findings: List[Finding] = list(findings)
    invalid_finding_ids: List[str] = []

    for request in exclusion_requests:
        finding_id = request["finding_id"]
        reason = request.get("reason")

        if finding_id not in findings_by_id:
            invalid_finding_ids.append(finding_id)
            continue

        index, existing_finding = findings_by_id[finding_id]
        if (
            existing_finding.excluded_by_user
            and existing_finding.excluded_reason == reason
        ):
            continue

        updated_finding = existing_finding.model_copy(
            update={
                "excluded_by_user": True,
                "excluded_reason": reason,
            }
        )
        updated_findings[index] = updated_finding
        findings_by_id[finding_id] = (index, updated_finding)

    total_financial_impact = sum(
        finding.valor_imobilizado
        for finding in updated_findings
        if not finding.excluded_by_user
    )

    return ExclusionResult(
        updated_findings=updated_findings,
        total_financial_impact=total_financial_impact,
        invalid_finding_ids=invalid_finding_ids,
    )
