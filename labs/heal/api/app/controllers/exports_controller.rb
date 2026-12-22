require "fileutils"
require "open3"
require "securerandom"

class ExportsController < ApplicationController
  before_action :authorize_request

  def create
    return if performed?
    format = params[:format].to_s
    format = "pdf" unless %w[pdf png].include?(format)
    filename = "#{SecureRandom.hex(10)}.#{format}"
    output_path = Rails.root.join("private", "exports", filename)
    FileUtils.mkdir_p(output_path.dirname)

    html = params[:content].presence || "<html><body><h1>Resume</h1></body></html>"
    if format == "pdf"
      _stdout, stderr, status = Open3.capture3(
        "wkhtmltopdf",
        "--quiet",
        "--enable-local-file-access",
        "-",
        output_path.to_s,
        stdin_data: html
      )
      raise "PDF export failed: #{stderr}" unless status.success?
    else
      IMGKit.new(html, quality: 50).to_file(output_path.to_s)
    end

    render json: { message: "#{format.upcase} created successfully", filename: filename }, status: :created
  rescue StandardError => error
    render json: { errors: error.message }, status: :unprocessable_entity
  end

  def download
    return if performed?
    begin
      file_path = Rails.root.join("private", "exports", params[:filename])
      send_file file_path, disposition: "attachment"
    rescue ActionController::MissingFile
      render json: { errors: "File not found" }, status: :not_found
    rescue StandardError => error
      render json: { errors: "Error downloading file: #{error.message}" }, status: :internal_server_error
    end
  end
end
