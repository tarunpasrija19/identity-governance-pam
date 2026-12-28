# When should a payment approver be activated?

[Project overview](README.md) · [Supporting evidence](identities.json) · [Portfolio](https://tarunpasrija19.github.io/#timeline)

## Reproduce the baseline

Use a clean checkout. Record the commit with `git rev-parse HEAD` and the interpreter with `python --version`. Run from the repository root.

```sh
python review.py
python -m unittest discover -v
```

## Walkthrough

Locate a payment creator moving to approval in the synthetic records. Compare effective permissions before and after removing the old entitlement in a disposable copy.

**Decision check** — Record the conflicting pair, the system that owns it and a fresh entitlement snapshot. Confirm that the new role is deferred while a conflict remains. Test a terminated identity separately.

## Record your review

| Evidence | What to capture |
| --- | --- |
| Baseline | Fixture identifier, command and observed result |
| Challenge | One changed assumption and the decision it affects |
| Outcome | Expected versus observed behaviour, plus any failed assertion |
| Follow-up | Responsible role and the evidence needed to close the case |

A submitted revocation request provides no proof that the downstream permission was removed. Keep the case open until reconciliation.
