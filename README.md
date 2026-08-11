# Bookbot Nav2 Setup

ROS 2 Humble 기반 Bookbot 실로봇 Nav2 구성입니다. 현재 저장소는 모터 제어, odometry, TF, URDF/RViz 시각화, 저장 지도 기반 Nav2 실행에 필요한 파일만 남겨둔 상태입니다.

## 주요 구성

```text
bookbot_control/
  cmd_vel_to_md400t_odom.py          # /cmd_vel 또는 /cmd_vel_safe -> MD400T, /odom 발행
  odom_to_tf_bridge.py               # /odom -> odom to base_link TF
  odom_to_wheel_joints.py            # /joint_states 바퀴 회전 시각화
  nav2/nav2_bookbot_real.yaml        # 실로봇 Nav2 파라미터
  nav2/important_rviz_set.rviz       # RViz 표시 설정

bookbot_description/urdf/bookbot.urdf
  # Nav2 기준 URDF

bookbot_urdf_8_10/
  # CAD mesh 원본 패키지

maps/bookbot_map_new.yaml
maps/bookbot_map_new.pgm
  # 현재 사용하는 저장 지도

ros_prefix/
  # RViz에서 package://bookbot_urdf_8_10 mesh를 찾기 위한 ament index shim
```

## 기준 TF

Nav2 기준 TF 체인은 다음입니다.

```text
map -> odom -> base_link -> base_scan
```

- `map -> odom`: Nav2 AMCL
- `odom -> base_link`: `odom_to_tf_bridge.py`
- `base_link -> base_scan`: `robot_state_publisher` + `bookbot.urdf`

## 공통 환경

각 터미널에서 먼저 실행합니다.

```bash
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=0
export ROS_LOCALHOST_ONLY=0
export AMENT_PREFIX_PATH=/home/k/2026bookbot/ros_prefix:$AMENT_PREFIX_PATH
```

## Nav2 실행 순서

기존 노드를 정리할 때:

```bash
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
```

### 1. 모터 + odom

collision monitor를 사용할 때는 모터 노드가 `/cmd_vel_safe`를 구독해야 합니다.

```bash
cd /home/k/2026bookbot/bookbot_control
python3 cmd_vel_to_md400t_odom.py \
  --port /dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTBENMEW-if00-port0 \
  --cmd-topic /cmd_vel_safe
```

collision monitor 없이 단독 테스트할 때는 `--cmd-topic /cmd_vel_safe`를 빼면 됩니다.

### 2. odom TF bridge

```bash
cd /home/k/2026bookbot/bookbot_control
python3 odom_to_tf_bridge.py
```

### 3. robot_state_publisher

```bash
ros2 run robot_state_publisher robot_state_publisher \
  --ros-args \
  -p robot_description:="$(cat /home/k/2026bookbot/bookbot_description/urdf/bookbot.urdf)"
```

### 4. 바퀴 joint_states

```bash
cd /home/k/2026bookbot/bookbot_control
python3 odom_to_wheel_joints.py
```

### 5. LD08/LDS-02 lidar

```bash
LIDAR_PORT="/dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0"
sudo chmod 666 "$LIDAR_PORT"

ros2 launch ld08_driver ld08.launch.py frame_id:=base_scan
```

### 6. Nav2

```bash
ROS_LOG_DIR=/tmp/roslog ros2 launch nav2_bringup bringup_launch.py \
  use_sim_time:=false \
  map:=/home/k/2026bookbot/maps/bookbot_map_new.yaml \
  params_file:=/home/k/2026bookbot/bookbot_control/nav2/nav2_bookbot_real.yaml \
  autostart:=true \
  use_composition:=False
```

### 7. Collision monitor

```bash
ros2 launch nav2_collision_monitor collision_monitor_node.launch.py \
  use_sim_time:=false \
  params_file:=/home/k/2026bookbot/bookbot_control/nav2/nav2_bookbot_real.yaml
```

### 8. RViz

`.bash_aliases`에 설정이 되어 있으면 그냥 실행합니다.

```bash
rviz2
```

직접 설정 파일을 지정할 때:

```bash
rviz2 -d /home/k/2026bookbot/bookbot_control/nav2/important_rviz_set.rviz
```

RViz Fixed Frame은 `map`입니다. 처음에는 `2D Pose Estimate`로 로봇의 지도상 초기 위치를 맞춘 뒤 `Nav2 Goal`을 줍니다.

## 기본 점검 명령

```bash
ros2 topic hz /odom
ros2 topic hz /scan
ros2 topic echo /joint_states --once
ros2 run tf2_ros tf2_echo odom base_link
ros2 run tf2_ros tf2_echo base_link base_scan
ros2 run tf2_ros tf2_echo map odom
ros2 lifecycle get /map_server
ros2 lifecycle get /amcl
ros2 lifecycle get /planner_server
ros2 lifecycle get /controller_server
ros2 lifecycle get /bt_navigator
```

## 주의사항

- `2D Pose Estimate`는 실제 로봇을 움직이는 기능이 아니라 AMCL 초기 위치를 맞추는 기능입니다.
- `/map`은 토픽 이름이고, RViz Fixed Frame의 `map`은 TF frame 이름입니다.
- `odom` frame이 지도 밖에 보일 수 있습니다. 중요한 것은 `map -> odom -> base_link` TF가 정상이고 로봇 위치가 지도 위 실제 위치와 맞는지입니다.
- Nav2가 `/cmd_vel`을 내고 collision monitor가 `/cmd_vel_safe`를 내는 구조입니다. collision monitor를 켠 상태에서는 모터 노드가 `/cmd_vel_safe`를 구독해야 합니다.

