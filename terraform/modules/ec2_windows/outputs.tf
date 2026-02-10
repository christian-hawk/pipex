output "instance_id" {
  description = "The ID of the Windows EC2 instance"
  value       = aws_instance.windows.id
}

output "eip_allocation_id" {
  description = "The allocation ID of the Windows EIP"
  value       = aws_eip.windows_eip.id
}

output "public_ip" {
  description = "The public IP of the Windows instance"
  value       = aws_eip.windows_eip.public_ip
}

output "dns_name" {
  description = "The DNS name of the Windows instance"
  value       = aws_route53_record.windows_domain_record.fqdn
}

output "password_data" {
  description = "Encrypted administrator password (decrypt with your private key)"
  value       = aws_instance.windows.password_data
  sensitive   = true
}
