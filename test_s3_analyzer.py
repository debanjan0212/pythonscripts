"""Runs the whole analyzer against stubbed AWS clients: no credentials, no network."""
import os
import tempfile
import unittest
from datetime import datetime, timezone
from unittest import mock

import boto3
from botocore.stub import ANY, Stubber

import s3_analyzer


def fake_client(service, region):
    return boto3.client(service, region_name=region, aws_access_key_id='test', aws_secret_access_key='test')


class AnalyzerTest(unittest.TestCase):
    def test_writes_reports_into_a_fresh_checkout(self):
        now = datetime.now(timezone.utc)
        s3, ce, cloudwatch = fake_client('s3', 'us-east-1'), fake_client('ce', 'us-east-1'), fake_client('cloudwatch', 'eu-west-1')
        session = mock.Mock()
        session.client.side_effect = lambda service, region_name=None: {'s3': s3, 'ce': ce, 'cloudwatch': cloudwatch}[service]

        with Stubber(s3) as s3_stub, Stubber(ce) as ce_stub, Stubber(cloudwatch) as cw_stub:
            s3_stub.add_response('list_buckets', {'Buckets': [{'Name': 'old-eu-bucket', 'CreationDate': now}]})
            s3_stub.add_response('get_bucket_location', {'LocationConstraint': 'EU'}, {'Bucket': 'old-eu-bucket'})
            cw_stub.add_response('get_metric_data', {'MetricDataResults': [{'Id': 'total_size', 'Values': [2048.0]}]},
                                 {'MetricDataQueries': ANY, 'StartTime': ANY, 'EndTime': ANY, 'ScanBy': 'TimestampDescending'})
            ce_stub.add_response('get_cost_and_usage_with_resources',
                                 {'ResultsByTime': [{'Total': {'BlendedCost': {'Amount': '1.25', 'Unit': 'USD'}}},
                                                    {'Total': {'BlendedCost': {'Amount': '0.50', 'Unit': 'USD'}}}]},
                                 {'TimePeriod': ANY, 'Granularity': 'DAILY', 'Metrics': ['BlendedCost'], 'Filter': ANY})
            s3_stub.add_response('get_bucket_versioning', {'Status': 'Enabled'}, {'Bucket': 'old-eu-bucket'})
            s3_stub.add_client_error('get_bucket_lifecycle_configuration', 'NoSuchLifecycleConfiguration')
            s3_stub.add_response('list_objects_v2', {'Contents': [{'Key': 'logs/app.log', 'LastModified': now}]})

            with tempfile.TemporaryDirectory() as tmp, mock.patch.object(s3_analyzer.boto3, 'Session', return_value=session), \
                    mock.patch.object(s3_analyzer, 'generate_excel_report', wraps=s3_analyzer.generate_excel_report) as excel:
                old_cwd = os.getcwd(); os.chdir(tmp)
                try:
                    s3_analyzer.get_s3_insights()
                    reports = sorted(name.rsplit('.', 1)[1] for name in os.listdir('reports'))
                finally:
                    os.chdir(old_cwd)
            for stub in (s3_stub, ce_stub, cw_stub):
                stub.assert_no_pending_responses()

        self.assertEqual(reports, ['pdf', 'xlsx'])
        session.client.assert_any_call('cloudwatch', region_name='eu-west-1')
        row = excel.call_args.args[0].iloc[0]
        self.assertEqual((row['Region'], row['Total Storage'], row['Cost (Last 13d)'], row['Is Working Bucket']),
                         ('eu-west-1', '2.00 KB', '$1.75', 'Yes'))


if __name__ == '__main__':
    unittest.main()
