class ProfilesController < ApplicationController
  before_action :authorize_request

  def show
    return if performed?
    render json: @current_user.as_json(only: [:id, :fullname, :username, :email, :is_admin])
  end

  def resume
    return if performed?
    render json: {
      profile: @current_user.as_json(only: [:fullname, :username, :email, :is_admin]),
      resume: {
        full_name: @current_user.fullname.to_s,
        summary: "",
        experience: "",
        education: "",
        projects: "",
        skills: "",
        languages: ""
      }
    }
  end
end
