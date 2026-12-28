# Identity governance and privileged access

**Personal lab · December 2024 – April 2025 | Public reconstruction · December 2026**

A finance employee moves from creating payments to approving them. Adding the new group before removing the old one gives the same person both powers. How can a reviewer prevent even a temporary overlap?

[Eight synthetic snapshots](identities.json) · [Review engine](review.py) · [Expected decisions](decisions.json) · [Test suite](test_review.py)

## Run the review

Use Python 3.10+ from the repository root. No credentials, packages or tenant connections are needed.

~~~sh
python review.py
python -m unittest discover -v
~~~

The script compares current access to an approved role, using minute 160 of a fictional shift. It proposes changes for review. All provider names describe the original lab context. The program does not operate vendor connectors.

| Case | Reviewer decision | Required verification |
|---|---|---|
| J01 · joiner | Propose staff and payment creation | Match the employee ID to the hiring record and role owner |
| M02 · mover | Revoke creation first and defer approval | Re-read effective group membership before reassessing |
| L03 · leaver | Disable access and revoke three managed rights | Check residual sessions, vault access and application accounts |
| R04 · certification | Flag the existing conflict and revoke approval | Retain the owner's decision and a clean second snapshot |
| P05 · expiry | Withdraw vault use at minute 160 | Verify active privileged sessions independently |
| P06 · approved | Propose vault access through minute 179 | Check approver, device and MFA evidence |
| P07 · MFA failure | Withdraw vault access while retaining eligibility | Reassess after trusted authentication |
| R08 · unknown | Route legacy.export to its owner | Establish ownership before automating any change |

## Integration design

| System | Evidence to collect in an authorised lab | Failure to handle |
|---|---|---|
| Active Directory | Immutable user key, enabled state and effective group membership | Nested groups can preserve the old entitlement |
| SailPoint | Aggregation time, access review decision and policy violation | Stale aggregation can make a revocation appear complete |
| CyberArk | Safe membership, approver, expiry and session status | Expired eligibility does not prove an existing session ended |
| Microsoft Entra ID | Sign-in result, MFA and device evidence, Conditional Access policy outcome | Report-only results cannot establish enforcement |

### Reproduce the mover decision

In a working copy, remove payment.create from M02 and rerun the script. Approval moves from deferred to proposed. Add payment.approve to the snapshot, then run again. No further change is proposed. The test suite repeats this sequence automatically. The checked-in evidence represents the original dataset.

The 60-minute maximum and the two approvers are exercise assumptions. Before a real rollout, scope the record source, validate freshness and reconcile direct, inherited and application-local access. On a failed removal, retain the hold, assign an owner and reconcile again. For a leaver, prioritise disabling sign-in even when an unknown right requires investigation.

### Design references

[Microsoft lifecycle workflows](https://learn.microsoft.com/en-us/entra/id-governance/what-are-lifecycle-workflows) · [SailPoint separation of duties](https://documentation.sailpoint.com/saas/help/sod/index.html) · [Microsoft Conditional Access](https://learn.microsoft.com/en-us/entra/identity/conditional-access/overview)

## Reviewer exercise

[When should a payment approver be activated?](REVIEW.md) Follow the evidence, challenge one assumption and document your decision.
