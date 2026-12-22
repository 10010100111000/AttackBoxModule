Rails.application.routes.draw do
  root "health#show"
  post "/signup", to: "auth#signup"
  post "/signin", to: "auth#signin"
  delete "/logout", to: "auth#logout"
  get "/profile", to: "profiles#show"
  get "/resume", to: "profiles#resume"
  post "/exports", to: "exports#create"
  get "/download", to: "exports#download"
end
