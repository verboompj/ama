"""Versioned SYNTHETIC workflow rules; these are not CAP eligibility legislation."""
from common.runtime import Fault, require

RULE_VERSION = "synthetic-workflow.v1"


def transition(case, command, actor):
    action = command.action
    if command.expectedVersion != case["version"]:
        raise Fault(409, "VERSION_CONFLICT", "Reload the current case version")
    if action == "submit":
        require(actor, ("farmer", "staff"))
        if case["state"] != "DRAFT":
            raise Fault(409, "INVALID_TRANSITION", "Only a draft may be submitted")
        return "REVIEW"
    if action == "request_human_review":
        require(actor, ("farmer", "staff", "agent"))
        if case["state"] not in ("DRAFT", "REVIEW"):
            raise Fault(409, "INVALID_TRANSITION", "Outcome requires a separate human reassessment")
        return "REVIEW"
    require(actor, ("staff",))
    if case["state"] != "REVIEW":
        raise Fault(409, "INVALID_TRANSITION", "A human outcome requires review state")
    if not command.controlsCompleted or not command.approvalReference:
        raise Fault(409, "CONTROLS_REQUIRED", "Human control confirmation and approval reference required")
    if action == "adverse" and not (
        command.noticeReference and command.responseReference and command.appealRoute
    ):
        raise Fault(409, "DUE_PROCESS_REQUIRED", "Notice, response review and appeal route required")
    return "APPROVED" if action == "approve" else "ADVERSE"
