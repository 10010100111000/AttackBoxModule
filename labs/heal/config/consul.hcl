datacenter = "server1"
node_name = "heal-internal"
server = true
bootstrap = true
data_dir = "/var/lib/consul"
bind_addr = "127.0.0.1"
client_addr = "127.0.0.1"

addresses {
  http = "127.0.0.1"
}

enable_script_checks = true
enable_syslog = true
log_level = "DEBUG"

acl_datacenter = "heal-server"
acl_default_policy = "allow"
encrypt = "l5/ztsxHF+OWZmTkjlLo92IrBBCRTTNDpdUpg2mJnmQ="

services = [
  {
    id = "heal-react-app"
    name = "Heal React APP"
    address = "127.0.0.1"
    port = 3000
  },
  {
    id = "postgresql"
    name = "PostgreSQL"
    address = "127.0.0.1"
    port = 5432
  },
  {
    id = "ruby-api-service"
    name = "Ruby API service"
    address = "127.0.0.1"
    port = 3001
  }
]
