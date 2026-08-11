# 2026 Bookbot Inventory

작성일: 2026-08-06

Bookbot 관련 원본 파일은 `/home/k/2026bookbot` 아래로 모으는 기준입니다. 이전에 만든 `collected/` 사본은 삭제했습니다.

## 목표 구조

```text
/home/k/2026bookbot/
  bookbot_control/          # 제어, odom, Nav2 파라미터, 테스트 스크립트
  bookbot_description/      # URDF
  maps/                     # 지도 YAML/PGM
  rviz_configs/             # RViz 설정
  docs/                     # MD400T/DMD400T 문서
  backups/
    bookbot_backup_20260701_144711/
```

## 현재 코드 역할

- `bookbot_control/cmd_vel_to_md400t_odom.py`
  - `/cmd_vel`을 받아 MD400T 모터에 RPM 명령을 보냅니다.
  - 모터 피드백을 읽어서 `/odom`을 발행합니다.
  - 실제 로봇 주행용 핵심 노드로 보입니다.
- `bookbot_control/odom_to_tf_bridge.py`
  - `/odom` pose를 받아 `odom -> base_link` TF를 발행합니다.
- `bookbot_control/cmd_vel_odom.py`
  - `/cmd_vel`만으로 open-loop `/odom`과 `odom -> base_link` TF를 만듭니다.
  - 실제 모터 피드백 기반 주행과 동시에 쓰면 TF가 중복될 수 있으므로, 실제 주행에서는 끄는 쪽이 맞습니다.
- `bookbot_control/cmd_vel_to_md400t.py`
  - 초기형 `/cmd_vel -> MD400T` 제어 스크립트입니다. `/odom`은 만들지 않습니다.

## TF 체인 기준

Nav2 기준으로 먼저 만들어야 할 TF 체인은 다음입니다.

```text
map -> odom -> base_link -> base_scan
```

담당 파일/노드는 다음입니다.

- `map -> odom`: AMCL 또는 SLAM Toolbox
- `odom -> base_link`: `bookbot_control/odom_to_tf_bridge.py`
- `base_link -> base_scan`: `bookbot_description/urdf/bookbot.urdf`

## 우선 수정할 위치

1. 라이다 위치
   - 파일: `/home/k/2026bookbot/bookbot_description/urdf/bookbot.urdf`
   - 현재 값: `base_to_scan` joint의 `origin xyz="0.35 0 0.35"`
   - 의미: `base_link` 기준 라이다 중심 위치입니다.
2. 바퀴 odom 물리 치수
   - 파일: `/home/k/2026bookbot/bookbot_control/cmd_vel_to_md400t_odom.py`
   - 현재 값:
     - `WHEEL_RADIUS = 0.103`
     - `WHEEL_BASE = 0.53`
   - 의미: encoder RPM을 선속도/각속도로 바꿀 때 사용합니다.
3. odom 보정값
   - 파일: `/home/k/2026bookbot/bookbot_control/cmd_vel_to_md400t_odom.py`
   - 현재 값:
     - `LINEAR_ODOM_SIGN = -1.0`
     - `LINEAR_ODOM_SCALE = 6.7733`
     - `ANGULAR_ODOM_SIGN = -1.0`
     - `ANGULAR_ODOM_SCALE = 7.7312`

## 실제 치수 측정 요청

실측 기준은 `base_link = 좌우 구동바퀴 중심을 잇는 축의 가운데, 바닥 투영점`입니다. 단위는 m입니다.

반영된 값:

- `body_length`: 0.64, `axle_to_front + axle_to_back` 기준
- `body_width`: 0.57
- `body_height`: 0.59
- `wheel_radius`: 0.103
- `wheel_base`: 0.53
- `axle_to_front`: 0.54
- `axle_to_back`: 0.10
- `body_visual_origin`: x 0.22, y 0, z 0.295
- `lidar_x_from_axle`: 0.49
- `lidar_y_from_center`: 0.0, 이전 측정값 유지
- `lidar_z_from_floor`: 0.82, 이전 측정값 유지
- `imu_x_from_axle`: 0.16
- `imu_y_from_center`: 0.25
- `imu_z_from_floor`: 0.63
- `imu_yaw_mount`: 0 deg

주의: 처음 받은 `body_length = 0.60`과 `axle_to_front + axle_to_back = 0.64`가 다릅니다. TF/odom 기준에는 구동축 기준 치수가 더 중요해서 URDF body visual은 0.64로 넣었습니다. 실제 외형만 0.60이 맞다면 나중에 visual box만 다시 줄이면 됩니다.

## Nav2까지 가는 수정 순서

1. TF 정리
   - URDF의 `base_link -> base_scan` 치수를 실제값으로 수정합니다.
   - `robot_state_publisher`가 `/robot_description`과 fixed TF를 제대로 내는지 확인합니다.
   - `odom_to_tf_bridge.py` 하나만 `odom -> base_link`를 발행하게 합니다.
2. `/odom` 확인
   - teleop로 전진 명령을 줬을 때 `/odom`의 x가 증가해야 합니다.
   - 제자리 좌회전 명령을 줬을 때 yaw가 ROS 기준 양수로 증가해야 합니다.
   - 틀리면 `cmd_vel_to_md400t_odom.py`의 sign/scale을 고칩니다.
3. 라이다 프레임 확인
   - `/scan`의 `frame_id`가 `base_scan`인지 확인합니다.
   - 다르면 URDF 링크 이름 또는 라이다 드라이버 frame 설정 중 하나를 맞춥니다.
4. SLAM 또는 AMCL 선택
   - 지도가 없거나 다시 만들 거면 `slam_toolbox_bookbot.yaml`로 SLAM부터 확인합니다.
   - 기존 지도 `maps/bookbot_map_tuned.yaml`을 쓸 거면 AMCL/Nav2로 갑니다.
5. Nav2 실행
   - `nav2/nav2_bookbot.yaml`은 현재 `base_link`, `/odom`, `/scan` 기준입니다.
   - 먼저 RViz에서 TF tree와 costmap이 정상인지 본 뒤 목표점을 줍니다.

## 중복 실행 주의

실제 로봇 주행 시 권장 조합:

```text
cmd_vel_to_md400t_odom.py + odom_to_tf_bridge.py + robot_state_publisher
```

테스트/open-loop 전용:

```text
cmd_vel_odom.py 단독
```

`cmd_vel_odom.py`와 `odom_to_tf_bridge.py`를 같이 띄우면 `odom -> base_link` TF가 중복될 수 있습니다.
