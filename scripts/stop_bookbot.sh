#!/usr/bin/env bash

pkill -f rviz2
pkill -f nav2
pkill -f lifecycle_manager
pkill -f map_server
pkill -f amcl
pkill -f slam_toolbox
pkill -f teleop_twist_keyboard
pkill -f cmd_vel_to_md400t_odom.py
pkill -f odom_to_tf_bridge.py
pkill -f odom_to_wheel_joints.py
pkill -f robot_state_publisher
pkill -f ld08_driver
pkill -f collision_monitor

echo "Requested Bookbot ROS nodes to stop."

