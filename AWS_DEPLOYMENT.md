# AWS deployment

GitHub Actions -> ECR -> ECS Fargate (web) -> RDS PostgreSQL + ElastiCache Redis, behind an ALB, with CloudWatch logs and alarms.

## Steps
1. Push these changes to `main`. Get CI green, including the ECR security gate.
2. Copy the backend image URI from ECR.
3. Create the infrastructure:
   ```bash
   cd infra
   cp terraform.tfvars.example terraform.tfvars   # edit all three values
   terraform init
   terraform fmt -check && terraform validate
   terraform plan -out tfplan
   terraform apply tfplan
   ```
4. Confirm the SNS subscription email.
5. Open the `app_url` output. Expect `{"status": "ok"}`.
6. In GitHub, add the variable `AWS_DEPLOY_ROLE_ARN` from the `deploy_role_arn` output.
7. Run **Actions > Deploy to ECS** with a new image URI.

## Debugging
`aws logs tail /ecs/ecommerce --follow`, and check the ECS service **Events** tab.

## Screenshots
Green CI run, ECR images, ECS service running, healthy target, health URL, logs, alarms, deploy run.

## Clean up (avoids charges)
```bash
terraform destroy
```

## Not included
Kafka, workers, frontends, S3 media storage, HTTPS.
The health check shows the web process is up; it does not test the database or Redis.
