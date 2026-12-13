require "aws-sdk-s3"

Aws.config.update(force_path_style: true)

Rails.application.configure do
  config.hosts.clear
  config.public_file_server.enabled = true
  config.assets.compile = true if config.respond_to?(:assets)
end
