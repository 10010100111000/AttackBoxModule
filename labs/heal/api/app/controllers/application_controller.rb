class ApplicationController < ActionController::API
  private

  def authorize_request
    header = request.headers["Authorization"]
    token = header.to_s.split(" ").last
    decoded = JWT.decode(
      token,
      Rails.application.credentials.secret_key_base,
      true,
      algorithm: "HS256"
    ).first
    @current_user = User.find(decoded.fetch("user_id"))
  rescue JWT::DecodeError, ActiveRecord::RecordNotFound, KeyError, NoMethodError
    render json: { errors: "Unauthorized" }, status: :unauthorized
  end

  def encode_token(user)
    JWT.encode(
      { user_id: user.id, exp: 24.hours.from_now.to_i },
      Rails.application.credentials.secret_key_base,
      "HS256"
    )
  end
end
