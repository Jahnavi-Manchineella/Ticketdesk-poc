# Problems Log

Record every issue encountered during development and deployment.

## Template

| Field | Value |
|---|---|
| **Date** | YYYY-MM-DD |
| **Symptom** | What you observed |
| **Evidence** | Log line, error message, AWS console message |
| **Cause** | Root cause identified |
| **Fix** | What was changed and why |
| **Member** | Who resolved it |

---

## Issues

_No issues recorded yet. Add entries below as they arise._

---

<!-- Example entry:

## Issue 001 – ECS task fails to start

| Field | Value |
|---|---|
| **Date** | 2026-12-29 |
| **Symptom** | ECS service stuck at 0/2 running tasks |
| **Evidence** | Stopped task reason: "CannotPullContainerError: ... no basic auth credentials" |
| **Cause** | ECS execution role missing `ecr:GetAuthorizationToken` permission |
| **Fix** | Added `AmazonECSTaskExecutionRolePolicy` managed policy to execution role |
| **Member** | Member A |

-->
