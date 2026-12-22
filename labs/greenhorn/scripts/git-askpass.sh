#!/bin/sh
case "$1" in
  *Username*) printf '%s\n' "$GITEA_USERNAME" ;;
  *) printf '%s\n' "$GITEA_PASSWORD" ;;
esac
