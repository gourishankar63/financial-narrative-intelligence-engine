"""
regex/labels/workflow_identifier.py
─────────────────────────────────────
Label: WORKFLOW_IDENTIFIER
Covers: Queue ID, Workflow ID, Batch ID, Job ID, Process ID.

These are system-generated identifiers for internal processing pipelines.
Context keywords are mandatory.

Priority: MEDIUM (UUID-formatted), LOW (generic with context)
"""

from regex.base import Priority, RegexRule

# ─── UUID-formatted Workflow/Batch/Job ID ────────────────────────────────────
_UUID = (
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}"
    r"-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
)

# ─── Prefixed IDs ─────────────────────────────────────────────────────────────
_WORKFLOW_PREFIXED = r"\b(?:WF|WFLOW|BATCH|JOB|QUEUE|QUE|PROC|PID|BID|JID|WID)[\-]?[A-Za-z0-9\-]{4,20}\b"

# ─── Numeric IDs ──────────────────────────────────────────────────────────────
_WORKFLOW_NUMERIC = r"\b\d{6,20}\b"

RULES = [
    RegexRule(
        entity="WORKFLOW_IDENTIFIER",
        pattern=_UUID,
        priority=Priority.MEDIUM,
        description="UUID-formatted workflow/batch/job/process ID",
        sub_type="UUID_WORKFLOW",
        context_keywords=[
            "workflow id",
            "batch id",
            "job id",
            "queue id",
            "process id",
            "workflow",
            "batch",
            "job run",
            "execution id",
        ],
    ),
    RegexRule(
        entity="WORKFLOW_IDENTIFIER",
        pattern=_WORKFLOW_PREFIXED,
        priority=Priority.MEDIUM,
        description="Prefixed workflow/batch/queue/job ID (WF-, BATCH-, JOB-, etc.)",
        sub_type="WORKFLOW_PREFIXED",
        context_keywords=[
            "workflow id",
            "batch id",
            "job id",
            "queue id",
            "process id",
            "workflow identifier",
            "batch number",
        ],
    ),
    RegexRule(
        entity="WORKFLOW_IDENTIFIER",
        pattern=_WORKFLOW_NUMERIC,
        priority=Priority.LOW,
        description="Numeric workflow/batch/job ID (6–20 digits)",
        sub_type="WORKFLOW_NUMERIC",
        context_keywords=[
            "workflow id",
            "batch id",
            "job id",
            "queue id",
            "batch number",
            "job number",
            "process id",
            "run id",
        ],
    ),
]
