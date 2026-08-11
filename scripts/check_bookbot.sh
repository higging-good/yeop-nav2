#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "${SCRIPT_DIR}/bookbot_env.sh"

echo "BOOKBOT_ROOT=${BOOKBOT_ROOT}"
echo "BOOKBOT_MAP=${BOOKBOT_MAP}"
echo "BOOKBOT_NAV2_PARAMS=${BOOKBOT_NAV2_PARAMS}"
echo

echo "ROS packages:"
for pkg in nav2_bringup nav2_collision_monitor robot_state_publisher tf2_ros rviz2 teleop_twist_keyboard ld08_driver; do
  if ros2 pkg prefix "$pkg" >/dev/null 2>&1; then
    echo "  OK      $pkg"
  else
    echo "  MISSING $pkg"
  fi
done

echo
echo "Expected hardware ports:"
for dev in "${BOOKBOT_MOTOR_PORT}" "${BOOKBOT_LIDAR_PORT}"; do
  if [ -e "$dev" ]; then
    echo "  OK      $dev"
  else
    echo "  MISSING $dev"
  fi
done

echo
echo "Key files:"
for path in "${BOOKBOT_URDF}" "${BOOKBOT_MAP}" "${BOOKBOT_NAV2_PARAMS}" "${BOOKBOT_RVIZ_CONFIG}"; do
  if [ -f "$path" ]; then
    echo "  OK      $path"
  else
    echo "  MISSING $path"
  fi
done

