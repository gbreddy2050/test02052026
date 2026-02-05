# EC2 Snapshot Cleanup Lambda (Older than 1 Year)

## Architecture
- Terraform provisions a minimal VPC (public + private subnet + NAT).
- Lambda runs in the **private subnet** (no public IP).
- Daily schedule via EventBridge.
- Only snapshots owned by the account (`OwnerIds=['self']`) are considered.

## How to run
```bash
terraform init
terraform apply