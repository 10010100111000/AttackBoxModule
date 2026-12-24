class AuthController < ApplicationController
  before_action :authorize_request, only: :logout

  def signup
    username = params[:username].presence || params[:email].to_s.split("@").first
    user = User.create!(
      email: params.require(:email),
      fullname: params[:fullname].presence || username,
      username: username,
      password: params.require(:password),
      is_admin: false
    )
    render json: {
      token: encode_token(user),
      user: user.as_json(only: [:id, :fullname, :username, :email, :is_admin])
    }, status: :created
  rescue ActionController::ParameterMissing, ActiveRecord::RecordInvalid => error
    render json: { errors: error.message }, status: :unprocessable_entity
  end

  def signin
    identity = params[:email].presence || params[:username].presence
    user = User.find_by(email: identity) || User.find_by(username: identity)
    if user && user.authenticate(params.require(:password))
      render json: {
        token: encode_token(user),
        user: user.as_json(only: [:id, :fullname, :username, :email, :is_admin])
      }
    else
      render json: { errors: "Invalid email or password" }, status: :unauthorized
    end
  rescue ActionController::ParameterMissing
    render json: { errors: "Invalid email or password" }, status: :unauthorized
  end

  def logout
    token = request.headers["Authorization"].to_s.split(" ").last
    TokenBlacklist.create!(token: token)
    render json: { message: "Logged out successfully" }
  rescue ActiveRecord::RecordInvalid
    render json: { errors: "Unable to invalidate session" }, status: :unprocessable_entity
  end
end
