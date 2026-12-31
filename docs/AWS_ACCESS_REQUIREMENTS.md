# AWS integration review

The supplied source archive contains no AWS SDK dependency, AWS service client, or AWS-specific environment-variable integration. No AWS account was accessed.

If the deployment later requires AWS, first identify the exact service and operation (for example, S3 object storage or SES email). Use an IAM role attached to the deployment where possible, with least-privilege permissions limited to the required bucket/resource and actions. Do not request root credentials or long-lived access keys. Store unavoidable secrets in the deployment secret manager, never in `.env.example`, source control, logs, or chat. Provide only the service, resource ARN, region, and required actions for review; do not share secret values.
