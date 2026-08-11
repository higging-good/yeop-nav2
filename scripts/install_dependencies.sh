#!/usr/bin/env bash
set -euo pipefail

if [ ! -f /opt/ros/humble/setup.bash ]; then
  echo "ROS 2 Humble is not installed."
  echo "Install ROS 2 Humble Desktop first, then rerun this script."
  echo "Official install guide: https://docs.ros.org/en/humble/Installation.html"
  exit 1
fi

sudo apt update

sudo apt install -y \
  python3-serial \
  python3-colcon-common-extensions \
  ros-humble-navigation2 \
  ros-humble-nav2-bringup \
  ros-humble-nav2-collision-monitor \
  ros-humble-robot-state-publisher \
  ros-humble-tf2-ros \
  ros-humble-rviz2 \
  ros-humble-teleop-twist-keyboard \
  ros-humble-slam-toolbox

if apt-cache show ros-humble-ld08-driver >/dev/null 2>&1; then
  sudo apt install -y ros-humble-ld08-driver
elif apt-cache show ros-humble-hls-lfcd-lds-driver >/dev/null 2>&1; then
  sudo apt install -y ros-humble-hls-lfcd-lds-driver
else
  cat <<'EOF'

WARNING: Could not find an apt package for ld08_driver.

This robot currently launches:
  ros2 launch ld08_driver ld08.launch.py frame_id:=base_scan

Install the LD08/LDS-02 ROS 2 driver on this machine, then verify:
  ros2 pkg prefix ld08_driver
  ros2 launch ld08_driver ld08.launch.py frame_id:=base_scan

If your lidar driver publishes /scan with frame_id base_scan, Nav2 can use it.
EOF
fi

echo "Dependency install step finished."

