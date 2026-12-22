require_relative "boot"
require "rails/all"

Bundler.require(*Rails.groups)

module ResumeBuilder
  class Application < Rails::Application
    config.load_defaults 7.1
    config.api_only = true
    config.hosts.clear
    config.active_record.schema_format = :ruby
  end
end
