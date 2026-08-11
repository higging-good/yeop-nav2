#!/usr/bin/env bash

# Source this file from any Bookbot script or terminal:
#   source scripts/bookbot_env.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export BOOKBOT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

_bookbot_had_nounset=0
case $- in
  *u*) _bookbot_had_nounset=1; set +u ;;
esac

if [ -f /opt/ros/humble/setup.bash ]; then
  # shellcheck disable=SC1091
  source /opt/ros/humble/setup.bash
else
  echo "ERROR: /opt/ros/humble/setup.bash not found. Install ROS 2 Humble first." >&2
  [ "${_bookbot_had_nounset}" = "1" ] && set -u
  return 1 2>/dev/null || exit 1
fi

[ "${_bookbot_had_nounset}" = "1" ] && set -u
unset _bookbot_had_nounset

export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-0}"
export ROS_LOCALHOST_ONLY="${ROS_LOCALHOST_ONLY:-0}"
export AMENT_PREFIX_PATH="${BOOKBOT_ROOT}/ros_prefix:${AMENT_PREFIX_PATH:-}"

export BOOKBOT_CONTROL_DIR="${BOOKBOT_ROOT}/bookbot_control"
export BOOKBOT_URDF="${BOOKBOT_ROOT}/bookbot_description/urdf/bookbot.urdf"
export BOOKBOT_NAV2_PARAMS="${BOOKBOT_ROOT}/bookbot_control/nav2/nav2_bookbot_real.yaml"
export BOOKBOT_RVIZ_CONFIG="${BOOKBOT_ROOT}/bookbot_control/nav2/important_rviz_set.rviz"
export BOOKBOT_MAP="${BOOKBOT_ROOT}/maps/bookbot_map_new.yaml"

export BOOKBOT_MOTOR_PORT="${BOOKBOT_MOTOR_PORT:-/dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTBENMEW-if00-port0}"
export BOOKBOT_LIDAR_PORT="${BOOKBOT_LIDAR_PORT:-/dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0}"
