# Security

## Reporting a problem

Use **Report a vulnerability** on this repository's **Security** tab (GitHub private vulnerability reporting),
with what you found and how to reproduce it. Please do not open a public issue for anything exploitable.

## What the script is trusted with

`s3_analyzer.py` runs with the AWS credentials of the profile in `AWS_PROFILE` (or `default`). It reads
bucket settings, object listings, CloudWatch storage metrics and Cost Explorer data, then writes an Excel and
a PDF report to `reports/`. The reports hold bucket names, regions, sizes, costs and the profile name.

## What it does, and where

| Control | Where |
|---|---|
| Every AWS call is a read. Nothing is created, changed or deleted | `s3_analyzer.py` |
| Object contents are never read. At most 1,000 keys per bucket are listed, to find the newest change date | `analyze_objects` |
| Object keys, folder names and file types are not kept or written to the reports | `analyze_objects` |
| No credentials in the code. boto3 reads them from the named AWS profile | `get_s3_insights` |
| A bucket the profile cannot read is skipped with a warning that names only the AWS error code | `get_bucket_storage_info`, `get_bucket_cost`, `analyze_objects`, `get_s3_insights` |

## The permissions it needs

Give the profile only these actions. They are every call the script makes.

| Action | Call |
|---|---|
| `s3:ListAllMyBuckets` | `list_buckets` |
| `s3:GetBucketLocation` | `get_bucket_location` |
| `s3:GetBucketVersioning` | `get_bucket_versioning` |
| `s3:GetLifecycleConfiguration` | `get_bucket_lifecycle_configuration` |
| `s3:ListBucket` | `list_objects_v2` |
| `cloudwatch:GetMetricData` | `get_metric_data` |
| `ce:GetCostAndUsageWithResources` | `get_cost_and_usage_with_resources` |

The list in `README.md` is broader (`s3:GetBucket*`, `cloudwatch:ListMetrics`).

## What is checked on every change

Nothing runs automatically: there is no CI workflow and no scan. `python -m unittest` runs one test,
`test_s3_analyzer.py`, against stubbed AWS clients.

## What is not covered yet

- The script does not check that the profile is read-only. Run it with a role limited to the actions above,
  not an admin profile.
- `requirements.txt` has no versions and no hashes, so each install can pull a different release.
- There is no `.gitignore`. Reports in `reports/` describe the account; keep them out of Git and share them
  as you would a billing report.
- Reports are written to local disk unencrypted, and the profile name is in their file names.
- No pip-audit, Bandit or secret scan.
