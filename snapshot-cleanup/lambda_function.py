import boto3
import logging
from datetime import datetime, timedelta, timezone

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    ec2 = boto3.client('ec2', region_name='us-east-1')   # override if needed
    one_year_ago = datetime.now(timezone.utc) - timedelta(days=365)

    # Paginated fetch of all snapshots owned by this account
    snapshots = []
    response = ec2.describe_snapshots(OwnerIds=['self'])
    snapshots.extend(response['Snapshots'])

    while 'NextToken' in response:
        response = ec2.describe_snapshots(OwnerIds=['self'], NextToken=response['NextToken'])
        snapshots.extend(response['Snapshots'])

    deleted_count = 0
    for snap in snapshots:
        if snap['StartTime'] < one_year_ago:
            snapshot_id = snap['SnapshotId']
            try:
                logger.info(f"Deleting snapshot: {snapshot_id} (created {snap['StartTime']})")
                ec2.delete_snapshot(SnapshotId=snapshot_id)
                deleted_count += 1
            except Exception as e:
                logger.error(f"Failed to delete {snapshot_id}: {str(e)}")

    logger.info(f"Completed. Deleted {deleted_count} snapshots older than 1 year.")
    return {
        "statusCode": 200,
        "deleted": deleted_count
    }