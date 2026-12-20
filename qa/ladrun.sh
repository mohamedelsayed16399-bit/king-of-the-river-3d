#!/usr/bin/env bash
# Runs one expression against a page; wrapper kept because the gates call it by this name.
exec node "$(dirname "$0")/ladrun.mjs" "$@"
