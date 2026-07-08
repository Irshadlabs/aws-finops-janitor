import os
import boto3
from notifier import send_slack_notification

def lambda_handler(event, context):
    ec2 = boto3.client('ec2')
    
    # Query for block storage resources currently unattached to any EC2 compute nodes
    volumes = ec2.describe_volumes(
        Filters=[{'Name': 'status', 'Values': ['available']}]
    )
    
    unattached_volumes = volumes.get('Volumes', [])
    
    if not unattached_volumes:
        print("No orphaned or unattached EBS volumes detected.")
        send_slack_notification("✅ *FinOps Janitor Alert*:\nMumbai Region (`ap-south-1`) me koi bhi unused EBS volume nahi mila. Budget safe hai! 💰")
        return {"status": "success", "message": "No unattached volumes found"}
        
    total_saved_cost = 0
    deleted_volumes_count = 0
    
    # Iterate through stale storage blocks to enforce cost optimization with a data backup guardrail
    for vol in unattached_volumes:
        vol_id = vol['VolumeId']
        vol_size = vol['Size']
        
        print(f"Processing unused volume: {vol_id} ({vol_size} GB)")
        
        # Guarantee data recoverability by cutting a cold snapshot prior to purging the block asset
        try:
            ec2.create_snapshot(
                VolumeId=vol_id,
                Description=f"FinOps Janitor Automated Backup before deletion for volume {vol_id}"
            )
            print(f"Snapshot successfully created for {vol_id}")
            
            # Reclaim budget by permanently flushing the idle volume from the zone
            ec2.delete_volume(VolumeId=vol_id)
            print(f"Successfully deleted volume: {vol_id}")
            
            deleted_volumes_count += 1
            # Baseline pricing reference for gp2/gp3 tiers in ap-south-1 (~$0.10 per GB-month)
            total_saved_cost += (vol_size * 0.10)
            
        except Exception as e:
            print(f"Error processing volume {vol_id}: {str(e)}")

    # Aggregate telemetry data into a consolidated FinOps broadcast payload
    report_message = f"🚨 *FinOps Janitor Report (Mumbai Region)*:\n\n" \
                     f"🗑️ *Unused EBS Volumes Deleted:* {deleted_volumes_count}\n" \
                     f"💰 *Estimated Monthly Savings:* ${total_saved_cost:.2f}\n" \
                     f"ℹ️ *Note:* Safety snapshots have been created for all deleted volumes."
                     
    send_slack_notification(report_message)
    
    return {
        "status": "success",
        "deleted_count": deleted_volumes_count,
        "savings": f"${total_saved_cost:.2f}"
    }
