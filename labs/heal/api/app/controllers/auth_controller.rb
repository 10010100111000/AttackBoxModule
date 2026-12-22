class AuthController < ApplicationController
  def signup
    user = User.create!(
      email: params.require(:email),
      username: params[:username].presence || params[:email].to_s.split("@").first,
      password: params.require(:password),
      role: "user",
      is_admin: false
    )
    render json: {
      token: encode_token(user),
      user: user.as_json(only: [:id, :username, :email])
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
        user: user.as_json(only: [:id, :username, :email])
      }
    else
      render json: { errors: "Invalid email or password" }, status: :unauthorized
    end
  rescue ActionController::ParameterMissing
    render json: { errors: "Invalid email or password" }, status: :unauthorized
  end
end
