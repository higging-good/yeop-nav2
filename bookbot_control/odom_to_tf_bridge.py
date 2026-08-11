#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster


class OdomToTfBridge(Node):
    def __init__(self):
        super().__init__('odom_to_tf_bridge_force')
        self.tf_broadcaster = TransformBroadcaster(self)
        self.last_msg = None

        self.sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_cb,
            10
        )

        self.timer = self.create_timer(0.05, self.publish_tf)
        self.get_logger().info('SAFE raw odom -> tf bridge started')
        self.get_logger().info('보정값 없이 /odom 원본 pose를 그대로 TF로 발행합니다.')

    def odom_cb(self, msg):
        self.last_msg = msg

    def publish_tf(self):
        if self.last_msg is None:
            return

        msg = self.last_msg

        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_link'

        t.transform.translation.x = msg.pose.pose.position.x
        t.transform.translation.y = msg.pose.pose.position.y
        t.transform.translation.z = 0.0
        t.transform.rotation = msg.pose.pose.orientation

        self.tf_broadcaster.sendTransform(t)


def main():
    rclpy.init()
    node = OdomToTfBridge()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    try:
        rclpy.shutdown()
    except Exception:
        pass


if __name__ == '__main__':
    main()
