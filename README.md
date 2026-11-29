# AWS S3 Bucket Analyzer & Reporter

This script provides a comprehensive analysis of all S3 buckets in an AWS account. It gathers insights on usage, storage, cost, and configuration, then generates detailed reports in both Excel (`.xlsx`) and PDF (`.pdf`) formats.

## Features

-   Lists all S3 buckets in the specified AWS account.
-   Retrieves key metadata: Creation Date, Region, Versioning, and Deletion Policies.
-   Calculates total storage utilization using Amazon CloudWatch.
-   Reports each bucket's cost over the last 13 days from AWS Cost Explorer resource-level data.
-   Lists up to 1,000 objects per bucket and marks it as a working bucket if one of them changed in the last 30 days. Object contents, folder names and file types are not collected.
-   Generates multi-sheet Excel reports, with a dedicated tab for each region.
-   Generates a formatted PDF report with a summary and region-specific pages.

## Prerequisites

-   Python 3.8+
-   An AWS account with credentials configured via the AWS CLI.
-   Required IAM permissions for the user/role running the script:
    -   `s3:ListAllMyBuckets`, `s3:GetBucket*`, `s3:GetLifecycleConfiguration`, `s3:ListBucket`
        (`s3:GetLifecycleConfiguration` is not covered by `s3:GetBucket*`; without it every bucket is skipped)
    -   `cloudwatch:GetMetricData`, `cloudwatch:ListMetrics`
    -   `ce:GetCostAndUsageWithResources`

## Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/debanjan0212/pythonscripts.git
    cd pythonscripts
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the required dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure AWS Cost Explorer:**
    Per-bucket cost comes from the `GetCostAndUsageWithResources` API, which only works once resource-level data is turned on in the Cost Explorer settings (Cost Management preferences). It only returns the last 14 days. Until it is on, the cost column shows `N/A`. This can take up to 24 hours to take effect.

## How to Run

The script uses the AWS profile set in your environment.

1.  **For the default AWS profile:**
    ```bash
    python s3_analyzer.py
    ```

2.  **For a specific named profile (e.g., 'production'):**
    ```bash
    export AWS_PROFILE=production
    python s3_analyzer.py
    ```

The generated reports will be saved in the `reports/` directory, which is created if it does not exist.

## Test

The test stubs every AWS call, so it needs no credentials and makes no network calls:

```bash
python -m unittest -v
```
