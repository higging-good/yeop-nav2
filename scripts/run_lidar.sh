#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "${SCRIPT_DIR}/bookbot_env.sh"

if ! ros2 pkg prefix ld08_driver >/dev/null 2>&1; then
  echo "ERROR: ROS package ld08_driver is not installed on this computer." >&2
  echo "Run ./scripts/install_dependencies.sh, or install the LD08/LDS-02 driver manually." >&2
  exit 1
fi

if [ -e "${BOOKBOT_LIDAR_PORT}" ]; then
  sudo chmod 666 "${BOOKBOT_LIDAR_PORT}"
else
  echo "WARNING: Lidar port not found: ${BOOKBOT_LIDAR_PORT}" >&2
  echo "Override it with: BOOKBOT_LIDAR_PORT=/dev/... ./scripts/run_lidar.sh" >&2
fi

ros2 launch ld08_driver ld08.launch.py frame_id:=base_scan

