#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "${SCRIPT_DIR}/bookbot_env.sh"

cd "${BOOKBOT_CONTROL_DIR}"
python3 cmd_vel_to_md400t_odom.py \
  --port "${BOOKBOT_MOTOR_PORT}" \
  --cmd-topic "${BOOKBOT_CMD_TOPIC:-/cmd_vel_safe}"

