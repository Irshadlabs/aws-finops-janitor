variable "slack_webhook_url" {
  type        = string
  description = "The Inbound Webhook URL from Slack for billing alerts"
  sensitive   = true
}
