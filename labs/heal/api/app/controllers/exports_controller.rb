require "fileutils"
require "open3"
require "securerandom"

class ExportsController < ApplicationController
  before_action :authorize_request

  def create
    return if performed?

    html_content = params[:content]
    format = params[:format] || "png"
    css_path = Rails.root.join("app", "assets", "stylesheets", "styles.css").to_s
    filename = "#{SecureRandom.hex(10)}.#{format}"
    filepath = Rails.root.join("private", "exports", filename)

    FileUtils.mkdir_p(filepath.dirname)
    if format == "pdf"
      generate_pdf(html_content, filepath, css_path)
    else
      generate_png(html_content, filepath, css_path)
    end

    render json: {
      message: "#{format.upcase} created successfully",
      filename: filename
    }, status: :created
  end

  def download
    return if performed?

    filepath = Rails.root.join("private", "exports", params[:filename])
    send_file filepath, disposition: "attachment"
  rescue ActionController::MissingFile
    render json: { errors: "File not found" }, status: :not_found
  rescue StandardError => error
    render json: { errors: "Error downloading file: #{error.message}" }, status: :internal_server_error
  end

  private

  def generate_pdf(html_content, filepath, css_path)
    command = "wkhtmltopdf --proxy None --user-style-sheet #{css_path} - #{filepath}"
    Open3.popen3(command) do |stdin, _stdout, stderr, wait_thr|
      stdin.write(html_content.to_s)
      stdin.close

      exit_status = wait_thr.value
      unless exit_status.success?
        raise "Error generating PDF: #{stderr.read}"
      end
    end
  end

  def generate_png(html_content, filepath, css_path)
    kit = IMGKit.new(html_content.to_s, quality: 50)
    kit.stylesheets << css_path
    png = kit.to_img(:png)
    File.open(filepath, "wb") do |file|
      file.write(png)
    end
  end
end
