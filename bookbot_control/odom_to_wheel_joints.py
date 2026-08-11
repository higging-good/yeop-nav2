#!/usr/bin/env python3
import math

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from sensor_msgs.msg import JointState

WHEEL_RADIUS = 0.103
WHEEL_BASE = 0.53
LEFT_JOINT = 'Left_motor_Joint'
RIGHT_JOINT = 'Right_motor_Joint'


class OdomToWheelJoints(Node):
    def __init__(self):
        super().__init__('odom_to_wheel_joints')
        self.left_pos = 0.0
        self.right_pos = 0.0
        self.last_time = None
        self.last_left_vel = 0.0
        self.last_right_vel = 0.0
        self.pub = self.create_publisher(JointState, '/joint_states', 10)
        self.sub = self.create_subscription(Odometry, '/odom', self.odom_cb, 20)
        self.timer = self.create_timer(0.05, self.publish_joint_state)
        self.get_logger().info('odom_to_wheel_joints started: /odom -> /joint_states')

    def odom_cb(self, msg):
        stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        if stamp <= 0.0:
            stamp = self.get_clock().now().nanoseconds * 1e-9

        if self.last_time is None:
            self.last_time = stamp
            return

        dt = stamp - self.last_time
        self.last_time = stamp
        if dt <= 0.0 or dt > 1.0:
            return

        v = msg.twist.twist.linear.x
        w = msg.twist.twist.angular.z
        left_linear = v - w * WHEEL_BASE * 0.5
        right_linear = v + w * WHEEL_BASE * 0.5

        self.last_left_vel = left_linear / WHEEL_RADIUS
        self.last_right_vel = right_linear / WHEEL_RADIUS
        self.left_pos += self.last_left_vel * dt
        self.right_pos += self.last_right_vel * dt

        self.left_pos = math.fmod(self.left_pos, math.tau)
        self.right_pos = math.fmod(self.right_pos, math.tau)

    def publish_joint_state(self):
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = [LEFT_JOINT, RIGHT_JOINT]
        msg.position = [self.left_pos, self.right_pos]
        msg.velocity = [self.last_left_vel, self.last_right_vel]
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = OdomToWheelJoints()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
