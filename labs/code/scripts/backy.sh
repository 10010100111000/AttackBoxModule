#!/bin/bash
# Original backup-wrapper vulnerability: allow prefix after a single jq replacement.
if [[ $# -ne 1 ]]; then
  echo "Usage: $0 <task.json>"
  exit 1
fi
json_file="$1"
if [[ ! -f "$json_file" ]]; then
  echo "Error: File not found."
  exit 1
fi
allowed_paths=("/var/" "/home/")
updated_json=$(/usr/bin/jq '.directories_to_archive |= map(gsub("\\.\\./"; ""))' "$json_file")
echo "$updated_json" > "$json_file"
directories_to_archive=$(echo "$updated_json" | /usr/bin/jq -r '.directories_to_archive[]')
for dir in $directories_to_archive; do
  allowed=0
  for prefix in "${allowed_paths[@]}"; do
    if [[ "$dir" == "$prefix"* ]]; then allowed=1; break; fi
  done
  if [[ "$allowed" != 1 ]]; then
    echo "Error: $dir is not allowed. Only directories under /var/ and /home/ are allowed."
    exit 1
  fi
done
/usr/bin/backy "$json_file"
