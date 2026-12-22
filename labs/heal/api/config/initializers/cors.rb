Rails.application.config.middleware.insert_before 0, Rack::Cors do
  allow do
    origins "http://heal.ttp"
    resource "*",
      headers: :any,
      methods: [:get, :post, :options],
      expose: ["Content-Disposition"]
  end
end
