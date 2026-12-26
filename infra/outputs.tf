output "app_url" {
  value = "http://${aws_lb.main.dns_name}/api/health/"
}

output "deploy_role_arn" {
  value = aws_iam_role.deploy.arn
}
