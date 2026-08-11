# Bookbot Nav2 Runbook

현재 실행 기준은 저장소 루트의 `README.md`와 `scripts/`입니다. 이 파일은 Bookbot Nav2를 켤 때 필요한 핵심 순서를 요약합니다.

## 원칙

저장소를 어느 경로에 clone해도 아래 스크립트들이 저장소 루트를 자동으로 찾습니다.

```bash
./scripts/bookbot_env.sh
./scripts/run_motor_odom.sh
./scripts/run_odom_tf.sh
./scripts/run_robot_state_publisher.sh
./scripts/run_wheel_joints.sh
./scripts/run_lidar.sh
./scripts/run_teleop.sh
./scripts/run_nav2.sh
./scripts/run_collision_monitor.sh
./scripts/run_rviz.sh
```

## TF 체인

```text
map -> odom -> base_link -> base_scan
```

- `map -> odom`: Nav2 AMCL
- `odom -> base_link`: `bookbot_control/odom_to_tf_bridge.py`
- `base_link -> base_scan`: `robot_state_publisher` + `bookbot_description/urdf/bookbot.urdf`

## 실행 순서

저장소 루트에서 각 명령을 새 터미널에 실행합니다.

```bash
./scripts/stop_bookbot.sh
./scripts/run_motor_odom.sh
./scripts/run_odom_tf.sh
./scripts/run_robot_state_publisher.sh
./scripts/run_wheel_joints.sh
./scripts/run_lidar.sh
./scripts/run_teleop.sh
./scripts/run_nav2.sh
./scripts/run_collision_monitor.sh
./scripts/run_rviz.sh
```

## 점검

```bash
./scripts/check_bookbot.sh
ros2 topic hz /odom
ros2 topic hz /scan
ros2 run tf2_ros tf2_echo odom base_link
ros2 run tf2_ros tf2_echo base_link base_scan
ros2 run tf2_ros tf2_echo map odom
```

## 포트 변경

다른 PC에서 장치 이름이 다르면 환경변수로 덮어씁니다.

```bash
BOOKBOT_MOTOR_PORT=/dev/ttyUSB2 ./scripts/run_motor_odom.sh
BOOKBOT_LIDAR_PORT=/dev/ttyUSB0 ./scripts/run_lidar.sh
```
