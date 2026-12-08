terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

provider "local" {}

resource "local_file" "workspace_marker" {
  filename = "${path.module}/../../generated/terraform-local.txt"
  content  = "DevOpsHub local Terraform validation marker\n"
}
