#!/usr/bin/env bash
set -e

# Environment values are deliberately stored outside this script.
. /root/conf/secure-cron-runner.env
export OFFSITE_USER OFFSITE_PASS

declare -a scripts
declare -a sigs

scripts[0]="/usr/local/share/race-scripts/offsite-backup.sh"
sigs[0]="REPLACE_WITH_BUILD_GENERATED_MD5"

for ((j=0; j<${#scripts[@]}; j++)); do
    sig=$(/usr/bin/md5sum "${scripts[$j]}" | /usr/bin/awk '{print $1}')
    if [[ "x${sig}" == "x${sigs[$j]}" ]]; then
        "${scripts[$j]}"
    fi
done
