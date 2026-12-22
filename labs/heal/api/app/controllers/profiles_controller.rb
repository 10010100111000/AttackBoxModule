class ProfilesController < ApplicationController
  before_action :authorize_request

  def show
    return if performed?
    render json: @current_user.as_json(only: [:id, :username, :email, :role])
  end

  def resume
    return if performed?
    render json: {
      profile: @current_user.as_json(only: [:username, :email]),
      resume: {
        full_name: "",
        summary: "",
        experience: "",
        education: "",
        skills: ""
      }
    }
  end
end
