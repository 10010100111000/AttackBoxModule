#!/usr/bin/env bash
# Executed inside the build rootfs before account and desktop configuration.
set -Eeuo pipefail
PHASE=preflight
on_error() {
  local rc=$1 line=$2 command=$3
  trap - ERR
  printf '\n::error::install-packages.sh failed: phase=%s line=%s exit=%s\nCommand: %s\n' "$PHASE" "$line" "$rc" "$command" >&2
  df -h / >&2 || true
  for f in /var/log/apt/term.log /var/log/apt/history.log /var/log/dpkg.log; do
    if [[ -f $f ]]; then echo "--- tail: $f" >&2; tail -n 80 "$f" >&2 || true; fi
  done
  exit "$rc"
}
trap 'on_error "$?" "$LINENO" "$BASH_COMMAND"' ERR
phase() { PHASE=$1; printf '\n========== GOLDEN PACKAGES: %s ==========\n' "$PHASE"; }
PAYLOAD=/tmp/attackbox-build
source "$PAYLOAD/packages.sh"
declare -a packages=() desktop_packages=() removed_packages=()
read_packages "$PAYLOAD/packages.txt" packages
read_packages "$PAYLOAD/desktop-packages.txt" desktop_packages
read_packages "$PAYLOAD/remove-packages.txt" removed_packages
for package in "${packages[@]}" "${desktop_packages[@]}"; do
  for removed in "${removed_packages[@]}"; do
    [[ $package != "$removed" ]] || { echo "Package is both required and removed: $package" >&2; exit 1; }
  done
done
phase 'configure-debconf'
printf 'wireshark-common wireshark-common/install-setuid boolean true\n' | debconf-set-selections
phase 'apt-update-before-install'
apt-get update -o Acquire::Retries=3 -o APT::Update::Error-Mode=any
phase 'install-base-and-security-tools'
apt-get install -y --no-install-recommends -o Acquire::Retries=3 "${packages[@]}"
# The desktop meta-package owns the complete desktop dependency set.
phase 'install-desktop-dependency-set'
apt-get install -y --install-recommends -o Acquire::Retries=3 "${desktop_packages[@]}"
test -s /etc/apt/sources.list.d/parrot.sources
rm /etc/apt/sources.list
apt-get update -o Acquire::Retries=3 -o APT::Update::Error-Mode=any
phase 'full-upgrade-parrot-echo'
apt-get full-upgrade -y --no-install-recommends -o Acquire::Retries=3
: > "$PAYLOAD/removed-packages.tsv"
for package in "${removed_packages[@]}"; do
  details=$(dpkg-query -W -f='${db:Status-Status}\t${Installed-Size}' "$package" 2>/dev/null || true)
  IFS=$'\t' read -r status size <<< "$details"
  if [[ $status == installed ]]; then
    printf '%s\t%s\n' "$package" "$size" >> "$PAYLOAD/removed-packages.tsv"
  fi
done
phase 'remove-unwanted-packages'
remove_packages "$PAYLOAD/remove-packages.txt"
# Refresh official menu entries after the final installed tool set is known.
install -d /etc/parrot-menu
printf 'ShowInstallableLaunchers=false\n' > /etc/parrot-menu/launcher.conf
phase 'refresh-application-launchers'
/usr/share/parrot-menu/update-launchers
phase 'final-dpkg-and-apt-consistency-checks'
apt-get check
audit="$(dpkg --audit)"
[[ -z "$audit" ]] || { printf '%s\n' "$audit" >&2; exit 1; }
