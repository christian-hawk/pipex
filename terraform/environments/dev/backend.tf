terraform {
  required_version = ">= 1.0.0"

  backend "s3" {
    region  = "us-east-1"
    bucket  = "evexia-tf-state-dev-us-east-1-b55f5204"
    key     = "terraform.tfstate"
    profile = ""
    encrypt = "true"

    dynamodb_table = "evexia-tf-state-dev-us-east-1-b55f5204-lock"
  }
}
