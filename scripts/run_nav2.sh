#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "${SCRIPT_DIR}/bookbot_env.sh"

ROS_LOG_DIR="${ROS_LOG_DIR:-/tmp/roslog}" ros2 launch nav2_bringup bringup_launch.py \
  use_sim_time:=false \
  map:="${BOOKBOT_MAP}" \
  params_file:="${BOOKBOT_NAV2_PARAMS}" \
  autostart:=true \
  use_composition:=False

