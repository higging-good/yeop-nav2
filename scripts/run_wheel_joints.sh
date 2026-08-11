#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "${SCRIPT_DIR}/bookbot_env.sh"

cd "${BOOKBOT_CONTROL_DIR}"
python3 odom_to_wheel_joints.py

