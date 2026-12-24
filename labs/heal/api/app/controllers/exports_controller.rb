require 'rexml/document'
require 'imgkit'
require 'open3'

class ExportsController < ApplicationController
  before_action :authorize_request

  def create
    html_content = params[:content]
    format = params[:format] || 'png'
    css_path = Rails.root.join('app', 'assets', 'stylesheets', 'styles.css').to_s

    filename = "#{SecureRandom.hex(10)}.#{format}"
    filepath = Rails.root.join('private', 'exports', filename)

    if format == 'pdf'
      generate_pdf(html_content, filepath, css_path)
    else
      generate_png(html_content, filepath, css_path)
    end

    render json: { message: "#{format.upcase} created successfully", filename: filename }, status: :created
  end

  def download
    begin
      file_path = Rails.root.join('private', 'exports', params[:filename])
      send_file(file_path, disposition: 'attachment')
    rescue ActionController::MissingFile
      render json: { errors: 'File not found' }, status: :not_found
    rescue StandardError => e
      render json: { errors: "Error downloading file: #{e.message}" }, status: :internal_server_error
    end
  end

  private

  def authorize_request
    header = request.headers['Authorization']
    header = header.split(' ').last if header
    begin
      decoded = JWT.decode(header, Rails.application.credentials.secret_key_base, true, { algorithm: 'HS256' })[0]
      @current_user = User.find(decoded['user_id'])
    rescue JWT::DecodeError
      render json: { errors: 'Invalid token' }, status: :unauthorized
    rescue ActiveRecord::RecordNotFound
      render json: { errors: 'Invalid token' }, status: :unauthorized
    end
  end

  def get_mime_type(filepath)
    case File.extname(filepath)
    when '.pdf'
      'application/pdf'
    when '.png'
      'image/png'
    else
      'application/octet-stream'
    end
  end

  def generate_pdf(html_content, filepath, css_path)
    command = "wkhtmltopdf --proxy None --user-style-sheet #{css_path} - #{filepath}"
    Open3.popen3(command) do |stdin, stdout, stderr, wait_thr|
      stdin.write(html_content)
      stdin.close

      exit_status = wait_thr.value
      unless exit_status.success?
        raise "Error generating PDF: #{stderr.read}"
      end
    end
  end

  def generate_png(html_content, filepath, css_path)
    kit = IMGKit.new(html_content, quality: 50)
    kit.stylesheets << css_path
    png = kit.to_img(:png)
    File.open(filepath, 'wb') do |file|
      file.write(png)
    end
  end
end
