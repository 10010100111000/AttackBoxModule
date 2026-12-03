require 'sinatra'
require 'erb'

# Reconstructed from the publicly documented HTB Perfection application.
# The original vulnerable flow is intentionally retained: category values
# are concatenated into a second ERB template and evaluated with binding.
set :show_exceptions, false

configure do
  set :bind, '127.0.0.1'
  set :port, '3000'
  set :server, :webrick
end

get '/' do
  index_page = ERB.new(File.read 'views/index.erb')
  response_html = index_page.result(binding)
  return response_html
end

get '/about' do
  about_page = ERB.new(File.read 'views/about.erb')
  about_html = about_page.result(binding)
  return about_html
end

get '/weighted-grade' do
  calculator_page = ERB.new(File.read 'views/weighted_grade.erb')
  calcpage_html = calculator_page.result(binding)
  return calcpage_html
end

post '/weighted-grade-calc' do
  total_weight = params[:weight1].to_i + params[:weight2].to_i +
                 params[:weight3].to_i + params[:weight4].to_i +
                 params[:weight5].to_i

  if total_weight != 100
    @result = 'Please reenter! Weights do not add up to 100.'
    erb :'weighted_grade_results'
  elsif params[:category1] =~ /^[a-zA-Z0-9\/ ]+$/ &&
        params[:category2] =~ /^[a-zA-Z0-9\/ ]+$/ &&
        params[:category3] =~ /^[a-zA-Z0-9\/ ]+$/ &&
        params[:category4] =~ /^[a-zA-Z0-9\/ ]+$/ &&
        params[:category5] =~ /^[a-zA-Z0-9\/ ]+$/ &&
        params[:grade1] =~ /^(?:100|\d{1,2})$/ &&
        params[:grade2] =~ /^(?:100|\d{1,2})$/ &&
        params[:grade3] =~ /^(?:100|\d{1,2})$/ &&
        params[:grade4] =~ /^(?:100|\d{1,2})$/ &&
        params[:grade5] =~ /^(?:100|\d{1,2})$/ &&
        params[:weight1] =~ /^(?:100|\d{1,2})$/ &&
        params[:weight2] =~ /^(?:100|\d{1,2})$/ &&
        params[:weight3] =~ /^(?:100|\d{1,2})$/ &&
        params[:weight4] =~ /^(?:100|\d{1,2})$/ &&
        params[:weight5] =~ /^(?:100|\d{1,2})$/

    @result = ERB.new(
      "Your total grade is <%= ((params[:grade1].to_i * params[:weight1].to_i) + " \
      "(params[:grade2].to_i * params[:weight2].to_i) + " \
      "(params[:grade3].to_i * params[:weight3].to_i) + " \
      "(params[:grade4].to_i * params[:weight4].to_i) + " \
      "(params[:grade5].to_i * params[:weight5].to_i)) / 100 %>%<p>" +
      params[:category1] + ": <%= (params[:grade1].to_i * params[:weight1].to_i) / 100 %>%</p><p>" +
      params[:category2] + ": <%= (params[:grade2].to_i * params[:weight2].to_i) / 100 %>%</p><p>" +
      params[:category3] + ": <%= (params[:grade3].to_i * params[:weight3].to_i) / 100 %>%</p><p>" +
      params[:category4] + ": <%= (params[:grade4].to_i * params[:weight4].to_i) / 100 %>%</p><p>" +
      params[:category5] + ": <%= (params[:grade5].to_i * params[:weight5].to_i) / 100 %>%</p>"
    ).result(binding)
    erb :'weighted_grade_results'
  else
    @result = 'Malicious input blocked'
    erb :'weighted_grade_results'
  end
end
