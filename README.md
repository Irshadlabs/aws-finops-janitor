# AWS FinOps EBS Janitor 🧹

An automated, serverless cost-optimization framework that detects orphaned EBS volumes across AWS regions, safeguards data with pre-deletion snapshots, and streams real-time financial telemetry directly to Slack.

Built with **Python 3.x (Boto3)** and provisioned declaratively using **Terraform**.

---

## 📌 The Problem

In fast-paced cloud environments, engineers regularly terminate EC2 instances without toggling **"Delete on Termination"** for attached EBS volumes. 

Over time, these detached volumes sit idle in an `available` state—quietly burning infrastructure budgets (~$0.10/GB per month in `ap-south-1`). Manually auditing storage through the AWS console is tedious and unscalable.

---

## ⚡ The Solution

This project automates the entire FinOps lifecycle for unattached block storage: 

[ CloudWatch EventBridge Cron ]
│
▼ (Daily Trigger)
[ AWS Lambda (Python 3) ]
│
┌────────┴────────┐
▼                 ▼
[ Describe Volumes ]  [ Check: status == 'available' ]
│
├─► 1. Create Safety Snapshot (Data Guardrail)
├─► 2. Delete Idle Volume (Cost Reclamation)
└─► 3. Calculate Estimated Monthly Savings ($)
│
▼
[ Slack Inbound Webhook: #aws-alerts ]

---

## ✨ Key Engineering Highlights

* **Zero-Dependency Runtime:** The notification engine uses Python's native `urllib.request` rather than bulky external libraries (`requests`), keeping the Lambda deployment package under a few kilobytes.
* **Data Resilience Guardrail:** Never blindly drops resources. Every target volume is snapshotted immediately before deletion to prevent accidental data loss.
* **Least-Privilege RBAC:** Lambda IAM execution roles are scoped strictly to storage operations (`DescribeVolumes`, `CreateSnapshot`, `DeleteVolume`) with no account-wide administrator privileges.
* **Fully Automated IaC:** Everything from the Lambda function, IAM policies, EventBridge schedules, and CloudWatch log groups is managed through modular Terraform code.

---

## 📂 Repository Structure

```text
aws-finops-janitor/
├── src/
│   ├── ebs_janitor.py     # Core Boto3 volume scanner & deletion handler
│   └── notifier.py        # Native HTTP Slack notification dispatcher
├── terraform/
│   ├── provider.tf        # AWS provider & region configurations
│   ├── variables.tf       # Parameter declarations (Webhook secrets marked sensitive)
│   ├── iam.tf             # Least-privilege IAM roles and execution policies
│   ├── lambda.tf          # Lambda packaging, source hashing & runtime setup
│   └── main.tf            # EventBridge cron scheduling & target permissions
└── README.md
