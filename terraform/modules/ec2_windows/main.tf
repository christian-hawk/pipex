data "aws_ami" "windows" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["Windows_Server-2022-English-Full-Base-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }

  filter {
    name   = "architecture"
    values = ["x86_64"]
  }
}

resource "aws_key_pair" "windows" {
  key_name   = "${var.environment}-${var.name}-windows-key"
  public_key = var.public_key

  tags = merge({
    "Name" = "${var.environment}-${var.name}-windows-key"
  }, var.additional_tags)
}

resource "aws_instance" "windows" {
  ami                         = data.aws_ami.windows.id
  instance_type               = var.instance_type
  key_name                    = aws_key_pair.windows.key_name
  iam_instance_profile        = aws_iam_instance_profile.windows_instance_profile.name
  subnet_id                   = var.subnet_id
  vpc_security_group_ids      = var.vpc_security_group_ids
  associate_public_ip_address = true
  get_password_data           = true

  root_block_device {
    volume_size           = var.volume_size
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = false
  }

  user_data = <<-EOF
    <powershell>
    # Install OpenSSH Server for SFTP
    Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
    Start-Service sshd
    Set-Service -Name sshd -StartupType 'Automatic'

    # Allow SSH through Windows Firewall
    New-NetFirewallRule -Name "OpenSSH-Server-In-TCP" -DisplayName "OpenSSH Server (sshd)" -Enabled True -Direction Inbound -Protocol TCP -Action Allow -LocalPort 22
    </powershell>
  EOF

  tags = merge({
    "Name" = "${var.environment}-${var.name}-windows"
  }, var.additional_tags)
}

resource "aws_eip" "windows_eip" {
  domain   = "vpc"
  instance = aws_instance.windows.id

  tags = merge({
    "Name" = "${var.environment}-${var.name}-windows-eip"
  }, var.additional_tags)
}

resource "aws_route53_record" "windows_domain_record" {
  provider = aws.main

  zone_id = var.route53_zone_id
  name    = "${var.environment}-${var.name}-windows.${var.route53_zone_name}"
  type    = "A"
  ttl     = 60
  records = [aws_eip.windows_eip.public_ip]
}

resource "aws_iam_role" "windows_role" {
  name = "${var.environment}-${var.name}-windows-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      },
    ]
  })

  tags = merge({
    "Name" = "${var.environment}-${var.name}-windows-role"
  }, var.additional_tags)
}

resource "aws_iam_role_policy_attachment" "windows_ssm" {
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
  role       = aws_iam_role.windows_role.name
}

resource "aws_iam_instance_profile" "windows_instance_profile" {
  name = "${var.environment}-${var.name}-windows-instance-profile"
  role = aws_iam_role.windows_role.name

  tags = merge({
    "Name" = "${var.environment}-${var.name}-windows-instance-profile"
  }, var.additional_tags)
}
