# AWS IAM change review

[Local verification · 6 tests](VERIFICATION.md) · [GitHub Actions runs](https://github.com/junaidnox/aws-iam-change-review/actions/workflows/checks.yml)

```mermaid
flowchart LR
    CloudTrail --> Deduplicate --> Timeline --> Review
```

Did a deployment role successfully attach a policy to OrdersReader? This investigation reconstructs a CloudTrail timeline from an out-of-order export with a duplicate record.

## Run the case

From the repository root, use Python 3.10 or newer. All sample records are synthetic. The Python replay runs locally without credentials or extra packages.

```sh
python review.py sample.json
python -m unittest -v
```

[Input records](sample.json) · [Expected output](expected.json) · [Tests](test_review.py)

## Analyst findings

| UTC | Event | Interpretation |
| --- | --- | --- |
| 10:01 | demo-3 | The first attachment request returned AccessDenied. |
| 10:02 | demo-2 | A second attachment has no recorded error. Two identical copies share this event ID. |
| 10:03 | demo-1 | A detachment follows one minute later. |

Four input rows produce three unique events. The deployment role warrants follow-up. Check the release ticket, compare the target role's policy inventory with its approved baseline and review activity during the interval. The timeline alone cannot establish effective permissions or whether the role accessed any data.

## Scope

The script reads the Records array of a single uncompressed CloudTrail JSON file and selects AttachRolePolicy and DetachRolePolicy from IAM. It preserves missing actor or target information as unknown and rejects conflicting copies of the same event. Each selected event needs a non-blank string `eventID` for deduplication. If an ID is missing or invalid, the script stops and reports the record number in the original array, counting from 1.

Keep any private exports in the ignored local/ directory.

[CloudTrail record fields](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html) · [IAM AttachRolePolicy](https://docs.aws.amazon.com/IAM/latest/APIReference/API_AttachRolePolicy.html)
