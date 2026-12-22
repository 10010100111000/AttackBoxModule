class HealthController < ApplicationController
  def show
    render plain: "<!doctype html><html><head><title>Rails</title></head><body><h1>Ruby on Rails</h1><p>Rails version: #{Rails.version}</p><p>Ruby version: #{RUBY_VERSION}</p><a href=\"https://rubyonrails.org/\">Rails</a></body></html>",
      content_type: "text/html"
  end
end
