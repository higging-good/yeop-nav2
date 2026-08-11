# Bookbot Nav2 Setup

ROS 2 Humble 기반 Bookbot 실로봇 Nav2 저장소입니다. 저장소 위치가 특정 홈 디렉터리가 아니어도 동작하도록 `scripts/` 실행 파일들이 저장소 루트를 자동으로 계산합니다.

## 포함된 것

```text
bookbot_control/
  cmd_vel_to_md400t_odom.py          # /cmd_vel 또는 /cmd_vel_safe -> MD400T, /odom 발행
  odom_to_tf_bridge.py               # /odom -> odom to base_link TF
  odom_to_wheel_joints.py            # /joint_states 바퀴 회전 시각화
  nav2/nav2_bookbot_real.yaml        # 실로봇 Nav2 파라미터
  nav2/important_rviz_set.rviz       # RViz 표시 설정

bookbot_description/urdf/bookbot.urdf
bookbot_urdf_8_10/                  # CAD mesh package
maps/bookbot_map_new.*              # 현재 저장 지도
ros_prefix/                         # RViz mesh package:// 경로용 ament index shim
scripts/                            # 설치, 실행, 점검 스크립트
```

## 포함되지 않는 것

다른 PC에는 아래 ROS 패키지/드라이버가 설치되어 있어야 합니다. 저장소에는 설정과 실행 스크립트를 넣고, 시스템 ROS 패키지는 `scripts/install_dependencies.sh`로 설치합니다.

- ROS 2 Humble
- Nav2
- RViz2
- robot_state_publisher
- teleop_twist_keyboard
- LD08/LDS-02 lidar driver package: `ld08_driver`

`ld08_driver`는 PC마다 apt 패키지 또는 소스 설치 상태가 다를 수 있습니다. 이 저장소의 `scripts/check_bookbot.sh`가 설치 여부를 확인합니다.

## 새 컴퓨터에서 설치

```bash
git clone https://github.com/higging-good/yeop-nav2.git
cd yeop-nav2

./scripts/fix_ros_prefix.sh
./scripts/install_dependencies.sh
./scripts/check_bookbot.sh
```

`check_bookbot.sh`에서 `ld08_driver`가 `MISSING`이면 LD08/LDS-02 ROS 2 드라이버를 추가로 설치해야 합니다.

확인:

```bash
ros2 pkg prefix ld08_driver
```

## 포트 설정

기본 포트는 현재 Bookbot 기준입니다.

```text
Motor U2D2/FTDI:
/dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTBENMEW-if00-port0

Lidar CP2102:
/dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0
```

다른 PC에서 by-id 이름이 다르면 실행할 때 환경변수로 바꿉니다.

```bash
BOOKBOT_MOTOR_PORT=/dev/ttyUSB2 ./scripts/run_motor_odom.sh
BOOKBOT_LIDAR_PORT=/dev/ttyUSB0 ./scripts/run_lidar.sh
```

## Nav2 실행 순서

각 명령은 새 터미널에서 실행합니다. 스크립트가 ROS 환경과 저장소 경로를 자동 설정합니다.

### 0. 기존 노드 정리

```bash
./scripts/stop_bookbot.sh
```

### 1. 모터 + odom

collision monitor를 사용할 때는 기본값 그대로 `/cmd_vel_safe`를 구독합니다.

```bash
./scripts/run_motor_odom.sh
```

collision monitor 없이 모터만 테스트할 때:

```bash
BOOKBOT_CMD_TOPIC=/cmd_vel ./scripts/run_motor_odom.sh
```

### 2. odom -> base_link TF

```bash
./scripts/run_odom_tf.sh
```

### 3. Robot state publisher

```bash
./scripts/run_robot_state_publisher.sh
```

### 4. Wheel joint states

```bash
./scripts/run_wheel_joints.sh
```

### 5. Lidar

```bash
./scripts/run_lidar.sh
```

### Teleop test

```bash
BOOKBOT_CMD_TOPIC=/cmd_vel ./scripts/run_motor_odom.sh
./scripts/run_teleop.sh
```

### 6. Nav2

```bash
./scripts/run_nav2.sh
```

### 7. Collision monitor

```bash
./scripts/run_collision_monitor.sh
```

### 8. RViz

```bash
./scripts/run_rviz.sh
```

RViz에서 처음에는 `2D Pose Estimate`로 로봇의 지도상 초기 위치를 맞춘 뒤 `Nav2 Goal`을 줍니다.

## TF 구조

```text
map -> odom -> base_link -> base_scan
```

- `map -> odom`: Nav2 AMCL
- `odom -> base_link`: `odom_to_tf_bridge.py`
- `base_link -> base_scan`: `robot_state_publisher` + URDF

## 점검 명령

```bash
./scripts/check_bookbot.sh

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
- Nav2가 `/cmd_vel`을 내고 collision monitor가 `/cmd_vel_safe`를 냅니다. collision monitor 사용 시 모터 노드는 `/cmd_vel_safe`를 구독해야 합니다.
