"""Calculate review decisions from complete synthetic snapshots. Never writes to a directory."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROLES = {"maker": {"staff", "payment.create"}, "checker": {"staff", "payment.approve"},
         "operator": {"staff", "admin.eligible"}}
CONFLICT = {"payment.create", "payment.approve"}
MANAGED = set.union(*ROLES.values()) | {"vault.use"}


def gate(row, now):
    approval = row.get("approval")
    if not isinstance(approval, dict) or approval.get("by") not in {"owner-1", "owner-2"}:
        return "approval_needed"
    if approval["by"] == row["id"]:
        return "self_approval"
    start, end = approval.get("from"), approval.get("until")
    if type(start) is not int or type(end) is not int or not (start <= now < end <= start+60):
        return "outside_window"
    if row.get("mfa") is not True or row.get("managed") is not True:
        return "conditions_failed"
    return "time_limited"


def review(row, now=160):
    key, event, current = row["id"], row["event"], row["current"]
    if not isinstance(key, str) or not key.strip() or not isinstance(current, list):
        raise ValueError("Invalid identity or snapshot")
    if event not in {"join", "move", "review", "leave"}:
        raise ValueError("Unknown event")
    have = set(current)
    role = row.get("role")
    leaving = event == "leave"
    if not leaving and role not in ROLES:
        raise ValueError("Unknown role. Hold for manual review.")
    wanted = set() if leaving else ROLES[role].copy()
    reason = "disable" if leaving else "standard"
    if not leaving and role == "operator":
        reason = gate(row, now)
        if reason == "time_limited":
            wanted.add("vault.use")
    if CONFLICT <= wanted:
        raise ValueError("Incompatible target role")
    unknown = have - MANAGED
    remove = (have & MANAGED) - wanted
    add = wanted - have
    # Never recommend an addition until removal and exception reviews are verified.
    hold = bool(remove or unknown)
    return dict(id=key, event=event, decision=reason, disable=leaving,
                conflict_now=CONFLICT <= have, conflict_if_added_first=CONFLICT <= (have | add),
                review_unknown=sorted(unknown), revoke=sorted(remove),
                deferred=sorted(add) if hold else [], propose=[] if hold else sorted(add))


def batch(rows):
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate snapshot")
    return [review(r) for r in rows]


if __name__ == "__main__":
    print(json.dumps(batch(json.loads((ROOT / "identities.json").read_text())), indent=2))
