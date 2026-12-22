datacenter = "server1"
node_name = "heal-internal"
server = true
bootstrap_expect = 1
data_dir = "/var/lib/consul"
bind_addr = "127.0.0.1"
client_addr = "127.0.0.1"

addresses {
  http = "127.0.0.1"
}

enable_script_checks = true
log_level = "INFO"

acl {
  enabled = true
  default_policy = "allow"
}
