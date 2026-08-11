# Bookbot Nav2 Runbook

기준 위치: `/home/k/2026bookbot/bookbot_control`

모든 터미널에서 먼저 실행:

```bash
source /opt/ros/humble/setup.bash
cd /home/k/2026bookbot/bookbot_control
```

## 0. 필수 토픽/TF

Nav2 전에 아래 체인이 살아 있어야 한다.

```text
map -> odom -> base_link -> base_scan
```

담당:

- `map -> odom`: AMCL, Nav2 bringup에서 실행
- `odom -> base_link`: `odom_to_tf_bridge.py`
- `base_link -> base_scan`: `robot_state_publisher` + URDF

필수 토픽:

```text
/cmd_vel
/odom
/scan
/map
```

## 1. 모터 odom 노드

```bash
python3 cmd_vel_to_md400t_odom.py --port /dev/ttyUSB1
```

확인:

```bash
ros2 topic echo /odom
```

## 2. odom TF bridge

새 터미널:

```bash
source /opt/ros/humble/setup.bash
cd /home/k/2026bookbot/bookbot_control
python3 odom_to_tf_bridge.py
```

## 3. robot_state_publisher

새 터미널:

```bash
source /opt/ros/humble/setup.bash
ros2 run robot_state_publisher robot_state_publisher /home/k/2026bookbot/bookbot_description/urdf/bookbot.urdf
```

확인:

```bash
ros2 run tf2_ros tf2_echo base_link base_scan
```

기대값:

```text
translation: x=0.49, y=0.0, z=0.82
```

## 4. 라이다 실행/확인

이 설치본의 `/opt/ros/humble/share/ld08_driver/launch/ld08.launch.py`는 `port_name` launch 인자를 받지 않습니다. 포트는 드라이버가 자동 탐색하는 구조이고, launch에서 지정 가능한 값은 `frame_id`, `namespace`입니다.

라이다 포트 권한을 열고 드라이버를 실행합니다.

```bash
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=0
export ROS_LOCALHOST_ONLY=0

LIDAR_PORT="/dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0"
sudo chmod 666 "$LIDAR_PORT"

ros2 launch ld08_driver ld08.launch.py frame_id:=base_scan
```

라이다 드라이버 실행 후 확인:

```bash
ros2 topic echo /scan --once
```

`header.frame_id`가 `base_scan`이면 좋다. 다르면 라이다 드라이버 frame 설정 또는 URDF 링크 이름을 맞춰야 한다.

## 5. Nav2 실행

실로봇용 파라미터:

```text
/home/k/2026bookbot/bookbot_control/nav2/nav2_bookbot_real.yaml
```

지도:

```text
/home/k/2026bookbot/maps/bookbot_map_tuned.yaml
```

실행:

```bash
source /opt/ros/humble/setup.bash
ROS_LOG_DIR=/tmp/roslog ros2 launch nav2_bringup bringup_launch.py \
  use_sim_time:=false \
  map:=/home/k/2026bookbot/maps/bookbot_map_tuned.yaml \
  params_file:=/home/k/2026bookbot/bookbot_control/nav2/nav2_bookbot_real.yaml \
  autostart:=true \
  use_composition:=False
```

## 6. RViz

```bash
source /opt/ros/humble/setup.bash
rviz2
```

RViz에서 Fixed Frame을 `map`으로 두고 다음을 확인한다.

- TF: `map`, `odom`, `base_link`, `base_scan`
- LaserScan: `/scan`
- Map: `/map`
- Global Costmap / Local Costmap

처음에는 `2D Pose Estimate`로 초기 위치를 지도 위에 맞춘다. 그 다음 가까운 목표를 `Nav2 Goal`로 준다.

## 7. 문제별 판단

- `/odom`이 안 움직임: `cmd_vel_to_md400t_odom.py` 또는 모터 피드백 문제
- `odom -> base_link` 없음: `odom_to_tf_bridge.py` 미실행
- `base_link -> base_scan` 없음: `robot_state_publisher` 미실행 또는 URDF 문제
- `/scan` 없음: 라이다 드라이버 문제
- `/map` 없음: Nav2 map_server 또는 map 경로 문제
- 목표를 줘도 회전만 함: initial pose, scan frame, costmap obstacle 확인
- 목표를 줘도 `/cmd_vel` 없음: Nav2 lifecycle/BT/controller 상태 확인
- `/cmd_vel`은 나오는데 로봇이 안 움직임: velocity smoother topic, motor node 구독 topic 확인
