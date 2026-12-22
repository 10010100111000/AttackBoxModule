require "active_support"
require "active_support/encrypted_file"
require "pathname"
require "securerandom"

config_dir = File.expand_path("../config", __dir__)
key_path = File.join(config_dir, "master.key")
content_path = File.join(config_dir, "credentials.yml.enc")

unless File.exist?(content_path) && File.exist?(key_path)
  key = SecureRandom.hex(16)
  File.write(key_path, key)
  File.chmod(0600, key_path)

  encrypted = ActiveSupport::EncryptedFile.new(
    content_path: Pathname.new(content_path),
    key_path: Pathname.new(key_path),
    env_key: "RAILS_MASTER_KEY",
    raise_if_missing_key: true
  )
  encrypted.write("secret_key_base: " + SecureRandom.hex(64) + "
")
  File.chmod(0600, content_path)
end
