#!/usr/bin/env sh
set -eu
skill_root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec "${PYTHON:-python3}" "$skill_root/scripts/manage.py" install --agent claude-code "$@"
