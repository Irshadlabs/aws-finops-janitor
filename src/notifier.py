import json
import urllib.request
import os

def send_slack_alert(message):
    slack_url = os.environ.get('SLACK_WEBHOOK_URL')
    if not slack_url:
        print("Slack Webhook URL not configured in environment variables.")
        return

    payload = {"text": message}
    data = json.dumps(payload).encode('utf-8')
    
    req = urllib.request.Request(
        slack_url, 
        data=data, 
        headers={'Content-Type': 'application/json'}
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            return response.read()
    except Exception as e:
        print(f"Failed to send Slack notification: {e}")
