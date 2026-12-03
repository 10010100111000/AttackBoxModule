terraform {
  required_providers {
    examples = {
      source = "previous.test/terraform/examples"
    }
  }
}

variable "source_path" {
  type    = string
  default = "/root/examples/hello-world.ts"

  validation {
    condition     = strcontains(var.source_path, "/root/examples/") && !strcontains(var.source_path, "..")
    error_message = "The source_path must contain '/root/examples/'."
  }
}

provider "examples" {}

resource "examples_example" "example" {
  source_path = var.source_path
}

output "destination_path" {
  value = examples_example.example.destination_path
}
