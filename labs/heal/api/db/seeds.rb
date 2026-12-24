User.find_or_create_by!(email: "ralph@heal.htb") do |user|
  user.fullname = "Administrator"
  user.username = "ralph"
  user.password_digest = "$2a$12$dUZ/O7KJT3.zE4TOK8p4RuxH3t.Bz45DSr7A94VLvY9SWx1GCSZnG"
  user.is_admin = true
end
