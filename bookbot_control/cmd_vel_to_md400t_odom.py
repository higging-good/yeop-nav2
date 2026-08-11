#!/usr/bin/env python3
import time
import math
import argparse
import serial

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

RMID = 183
TMID = 184
BOARD_ID = 1

PID_MOTOR1_VEL = 130
PID_MOTOR2_VEL = 131

PID_MOTOR1_MAIN = 193
PID_MOTOR2_MAIN = 200

MAX_RPM = 8

# 실제 전진 방향 기준
# 전진: Motor1 음수, Motor2 양수
LINEAR_TO_RPM_M1 = 25.0
LINEAR_TO_RPM_M2 = 25.0

# 회전 명령 기준
# 좌회전(angular.z > 0): Motor1 음수, Motor2 음수
# 우회전(angular.z < 0): Motor1 양수, Motor2 양수
ANGULAR_TO_RPM = 8.0

# 실측값
WHEEL_RADIUS = 0.103  # m
WHEEL_BASE = 0.53     # m, 좌우 구동 바퀴 접지 중심 사이 거리

# ===== odom 보정값 =====
# 전진 테스트: 실제 전진 시 RViz/odom이 뒤로 움직여 선형 odom 부호 보정
LINEAR_ODOM_SIGN = 1.0
LINEAR_ODOM_SCALE = 6.7733

# 90도 회전 테스트: 실제 90deg -> odom/map 약 180deg, yaw 보정값 절반 적용
ANGULAR_ODOM_SIGN = -1.0
ANGULAR_ODOM_SCALE = 3.8656

CMD_TIMEOUT = 0.5


def checksum(pkt):
    s = sum(pkt) & 0xFF
    return ((~s + 1) & 0xFF)


def int16_le(v):
    v = int(round(v))
    if v < 0:
        v = (1 << 16) + v
    return v & 0xFF, (v >> 8) & 0xFF


def s16(lo, hi):
    v = lo | (hi << 8)
    return v - 65536 if v >= 32768 else v


def make_vel_packet(pid, rpm):
    lo, hi = int16_le(rpm)
    pkt = [RMID, TMID, BOARD_ID, pid, 2, lo, hi]
    pkt.append(checksum(pkt))
    return bytes(pkt)


def make_req_packet(pid):
    # MDAS Main Data Req 방식
    # B7 B8 01 04 01 PID CHK
    pkt = [RMID, TMID, BOARD_ID, 4, 1, pid]
    pkt.append(checksum(pkt))
    return bytes(pkt)


def find_frame(buf, pid):
    for i in range(len(buf) - 6):
        if buf[i] == TMID and buf[i+1] == RMID and buf[i+2] == BOARD_ID and buf[i+3] == pid:
            length = buf[i+4]
            total = 5 + length + 1
            if i + total <= len(buf):
                return buf[i:i+total]
    return None


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


class MD400TCmdOdom(Node):
    def __init__(self, port, baud, cmd_topic):
        super().__init__("cmd_vel_to_md400t_odom")

        self.port = port
        self.baud = baud
        self.cmd_topic = cmd_topic
        self.ser = serial.Serial(self.port, self.baud, timeout=0.03)

        self.get_logger().info(f"Serial open OK: {self.port} @ {self.baud}")

        self.last_cmd_time = time.time()
        self.last_update_time = time.time()

        self.last_m1_cmd = 0
        self.last_m2_cmd = 0

        self.rpm1 = 0
        self.rpm2 = 0

        self.x = 0.0
        self.y = 0.0
        self.th = 0.0

        self.odom_pub = self.create_publisher(Odometry, "/odom", 10)

        self.create_subscription(Twist, self.cmd_topic, self.cmd_callback, 10)

        self.create_timer(0.1, self.feedback_odom_timer)
        self.create_timer(0.1, self.watchdog)

        self.stop_all()
        self.get_logger().info(f"MD400T cmd_vel + feedback odom started, cmd_topic={self.cmd_topic}")

    def send_motor1(self, rpm):
        self.ser.write(make_vel_packet(PID_MOTOR1_VEL, rpm))
        self.ser.flush()

    def send_motor2(self, rpm):
        self.ser.write(make_vel_packet(PID_MOTOR2_VEL, rpm))
        self.ser.flush()

    def send_rpm(self, m1, m2):
        m1 = int(clamp(m1, -MAX_RPM, MAX_RPM))
        m2 = int(clamp(m2, -MAX_RPM, MAX_RPM))

        self.send_motor1(m1)
        time.sleep(0.005)
        self.send_motor2(m2)

        self.last_m1_cmd = m1
        self.last_m2_cmd = m2

        self.get_logger().info(f"cmd rpm | M1={m1:>4} | M2={m2:>4}")

    def stop_all(self):
        self.send_motor1(0)
        time.sleep(0.005)
        self.send_motor2(0)
        self.last_m1_cmd = 0
        self.last_m2_cmd = 0

    def cmd_callback(self, msg):
        self.last_cmd_time = time.time()

        v = msg.linear.x
        w = msg.angular.z

        # teleop_twist_keyboard에서 Shift/CapsLock 상태로 J/L이 들어오면
        # 차동구동에 의미 없는 linear.y가 발행된다. 이 로봇은 y축 평행이동이
        # 불가능하므로 angular.z가 비어 있을 때 linear.y를 회전 명령으로 쓴다.
        if abs(w) < 1e-6 and abs(msg.linear.y) > 1e-6:
            w = msg.linear.y

        # 전진: M1 음수, M2 양수
        m1 = -(v * LINEAR_TO_RPM_M1)
        m2 = +(v * LINEAR_TO_RPM_M2)

        # 제자리 회전: 두 바퀴가 실제 전진 기준으로 반대 방향 속도를 가져야 함
        m1 += -(w * ANGULAR_TO_RPM)
        m2 += -(w * ANGULAR_TO_RPM)

        self.send_rpm(m1, m2)

    def request_main_data(self, pid):
        self.ser.reset_input_buffer()
        self.ser.write(make_req_packet(pid))
        self.ser.flush()
        time.sleep(0.025)

        rx = self.ser.read(128)
        frame = find_frame(rx, pid)
        if not frame:
            return None

        data = list(frame[5:-1])
        return data

    def feedback_odom_timer(self):
        d1 = self.request_main_data(PID_MOTOR1_MAIN)
        d2 = self.request_main_data(PID_MOTOR2_MAIN)

        if d1 is not None and len(d1) >= 2:
            self.rpm1 = s16(d1[0], d1[1])

        if d2 is not None and len(d2) >= 2:
            self.rpm2 = s16(d2[0], d2[1])

        now = time.time()
        dt = now - self.last_update_time
        self.last_update_time = now

        # 실제 전진 기준:
        # Motor1은 음수 rpm일 때 전진, Motor2는 양수 rpm일 때 전진
        left_rpm_forward = -self.rpm1
        right_rpm_forward = self.rpm2

        vl = left_rpm_forward * (2.0 * math.pi * WHEEL_RADIUS) / 60.0
        vr = right_rpm_forward * (2.0 * math.pi * WHEEL_RADIUS) / 60.0

        v_raw = (vr + vl) / 2.0
        w_raw = (vr - vl) / WHEEL_BASE

        # encoder 기반 odom 보정
        v = v_raw * LINEAR_ODOM_SIGN * LINEAR_ODOM_SCALE
        w = w_raw * ANGULAR_ODOM_SIGN * ANGULAR_ODOM_SCALE

        self.x += v * math.cos(self.th) * dt
        self.y += v * math.sin(self.th) * dt
        self.th += w * dt

        self.publish_odom(v, w)

    def publish_odom(self, v, w):
        qz = math.sin(self.th / 2.0)
        qw = math.cos(self.th / 2.0)

        ros_now = self.get_clock().now().to_msg()

        # TF는 odom_to_tf_bridge.py에서만 발행함
        # 여기서는 /odom 토픽만 발행

        odom = Odometry()
        odom.header.stamp = ros_now
        odom.header.frame_id = "odom"
        odom.child_frame_id = "base_link"

        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.position.z = 0.0
        odom.pose.pose.orientation.z = qz
        odom.pose.pose.orientation.w = qw

        odom.twist.twist.linear.x = v
        odom.twist.twist.angular.z = w

        self.odom_pub.publish(odom)

    def watchdog(self):
        if time.time() - self.last_cmd_time > CMD_TIMEOUT:
            if self.last_m1_cmd != 0 or self.last_m2_cmd != 0:
                self.get_logger().warn("cmd_vel timeout -> STOP")
                self.stop_all()

    def destroy_node(self):
        try:
            self.stop_all()
            self.ser.close()
        except Exception:
            pass
        super().destroy_node()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", default="/dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTBENMEW-if00-port0")
    parser.add_argument("--baud", type=int, default=19200)
    parser.add_argument("--cmd-topic", default="/cmd_vel", help="Twist command topic to subscribe. Use /cmd_vel_safe when collision_monitor is active.")
    args, ros_args = parser.parse_known_args()

    rclpy.init(args=ros_args)
    node = MD400TCmdOdom(args.port, args.baud, args.cmd_topic)

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
