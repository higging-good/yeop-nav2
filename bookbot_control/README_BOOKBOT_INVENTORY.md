# Bookbot Inventory

이 저장소는 현재 Bookbot Nav2 실주행에 필요한 파일만 남겨둔 구성입니다. 새 컴퓨터에서 실행할 때는 루트 `README.md`와 `scripts/`를 기준으로 사용합니다.

## 핵심 파일

```text
bookbot_control/cmd_vel_to_md400t_odom.py
bookbot_control/odom_to_tf_bridge.py
bookbot_control/odom_to_wheel_joints.py
bookbot_control/nav2/nav2_bookbot_real.yaml
bookbot_control/nav2/important_rviz_set.rviz
bookbot_description/urdf/bookbot.urdf
bookbot_urdf_8_10/
maps/bookbot_map_new.yaml
maps/bookbot_map_new.pgm
ros_prefix/
scripts/
```

## 역할

- `cmd_vel_to_md400t_odom.py`: Nav2/teleop 속도 명령을 MD400T 모터 명령으로 변환하고 `/odom`을 발행합니다.
- `odom_to_tf_bridge.py`: `/odom`을 `odom -> base_link` TF로 변환합니다.
- `odom_to_wheel_joints.py`: RViz에서 바퀴 회전을 보기 위한 `/joint_states`를 발행합니다.
- `bookbot.urdf`: `base_link`, 바퀴, lidar, IMU, CAD mesh를 정의합니다.
- `nav2_bookbot_real.yaml`: AMCL, planner, controller, costmap, velocity smoother, collision monitor 설정입니다.
- `important_rviz_set.rviz`: Nav2 상태 확인용 RViz 설정입니다.

## 현재 로봇 기준

- 구동 방식: 후륜 2륜 차동구동 기준
- Nav2 motion model: `nav2_amcl::DifferentialMotionModel`
- 주요 TF: `map -> odom -> base_link -> base_scan`
- 현재 지도: `maps/bookbot_map_new.yaml`

## 새 PC 사용법

```bash
git clone https://github.com/higging-good/yeop-nav2.git
cd yeop-nav2
./scripts/fix_ros_prefix.sh
./scripts/install_dependencies.sh
./scripts/check_bookbot.sh
```
