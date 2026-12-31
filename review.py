"""Reconstruct selected IAM role policy changes from a CloudTrail file."""
import json
import sys
from pathlib import Path
from datetime import datetime


def timeline(records):
    seen = {}
    for position, event in enumerate(records, start=1):
        if event.get("eventSource") != "iam.amazonaws.com":
            continue
        if event.get("eventName") not in {"AttachRolePolicy", "DetachRolePolicy"}:
            continue
        key = event.get("eventID")
        if not isinstance(key, str) or not key.strip():
            raise ValueError(f"Record {position} requires a non-blank string eventID")
        if key in seen and seen[key] != event:
            raise ValueError(f"Conflicting records for event {key}")
        seen[key] = event

    def timestamp(event):
        return datetime.fromisoformat(event["eventTime"].replace("Z", "+00:00"))

    for event in sorted(seen.values(), key=timestamp):
        params = event.get("requestParameters") or {}
        identity = event.get("userIdentity") or {}
        yield {
            "time": event["eventTime"],
            "id": event["eventID"],
            "actor": identity.get("arn") or identity.get("principalId") or "unknown",
            "action": event["eventName"],
            "role": params.get("roleName", "unknown"),
            "policy": params.get("policyArn", "unknown"),
            "result": event.get("errorCode") or "no error recorded",
        }


if __name__ == "__main__":
    try:
        source = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        print(json.dumps(list(timeline(source["Records"])), indent=2))
    except (IndexError, KeyError, OSError, ValueError, TypeError, AttributeError) as error:
        sys.exit(f"Expected a CloudTrail JSON file with Records. {error}")
