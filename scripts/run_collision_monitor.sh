#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "${SCRIPT_DIR}/bookbot_env.sh"

ros2 launch nav2_collision_monitor collision_monitor_node.launch.py \
  use_sim_time:=false \
  params_file:="${BOOKBOT_NAV2_PARAMS}"

