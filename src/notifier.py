import os
import json
import urllib.request

def send_slack_notification(message):
    """
    Dispatches an HTTP POST payload to the configured Slack incoming webhook integration.
    """
    # Extract webhook target string from runtime global ecosystem parameters
    slack_url = os.environ.get('SLACK_WEBHOOK_URL')
    if not slack_url:
        print("Configuration Error: SLACK_WEBHOOK_URL runtime variable is undefined.")
        return

    # Structure data transfer block using native string formatting mapping
    payload = {"text": message}
    data = json.dumps(payload).encode('utf-8')
    
    # Establish strict content-type headers for endpoint serialization validation
    req = urllib.request.Request(
        slack_url, 
        data=data, 
        headers={'Content-Type': 'application/json'}
    )
    
    try:
        # Open network pipe to deliver telemetry payload directly to Slack
        with urllib.request.urlopen(req) as response:
            res_body = response.read().decode('utf-8')
            print(f"Webhook transaction succeeded. Endpoint response: {res_body}")
    except Exception as e:
        print(f"Network transport level execution aborted: {str(e)}")
