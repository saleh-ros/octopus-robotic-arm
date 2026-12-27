import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState


class TendonKinematicsNode(Node):
    def __init__(self):
        super().__init__('tendon_kinematics')

        self.num_lower = 5
        self.num_upper = 10
        self.total_segments = self.num_lower + self.num_upper

        # Max bend per vertebra (rad) and servo-to-vertebra mapping gains
        self.max_seg_angle = 0.35
        self.lower_gain = 0.22   # 4 lower servos -> 5 lower segments
        self.upper_gain = 0.18   # 4 upper servos -> 10 upper segments

        self.servo_names = [
            'servo_1_lower_px',
            'servo_2_lower_nx',
            'servo_3_lower_py',
            'servo_4_lower_ny',
            'servo_5_upper_px',
            'servo_6_upper_nx',
            'servo_7_upper_py',
            'servo_8_upper_ny',
        ]
        self.servo_pos = {name: 0.0 for name in self.servo_names}

        self.sub = self.create_subscription(
            JointState,
            'servo_commands',
            self.servo_callback,
            10,
        )
        self.pub = self.create_publisher(JointState, 'joint_states', 10)
        self.timer = self.create_timer(0.05, self.publish_arm_state)

        self.get_logger().info(
            'Tendon Kinematics Active: Lower 4 servos -> Seg 1..5 | Upper 4 servos -> Seg 6..15'
        )

    def servo_callback(self, msg: JointState):
        for name, pos in zip(msg.name, msg.position):
            if name in self.servo_pos:
                self.servo_pos[name] = float(pos)

    @staticmethod
    def clamp(val: float, lo: float, hi: float) -> float:
        return max(lo, min(hi, val))

    def publish_arm_state(self):
        s1 = self.servo_pos['servo_1_lower_px']
        s2 = self.servo_pos['servo_2_lower_nx']
        s3 = self.servo_pos['servo_3_lower_py']
        s4 = self.servo_pos['servo_4_lower_ny']

        s5 = self.servo_pos['servo_5_upper_px']
        s6 = self.servo_pos['servo_6_upper_nx']
        s7 = self.servo_pos['servo_7_upper_py']
        s8 = self.servo_pos['servo_8_upper_ny']

        # Constant-curvature antagonistic tendon model per section
        lower_pitch = self.clamp((s1 - s2) * self.lower_gain, -self.max_seg_angle, self.max_seg_angle)
        lower_roll  = self.clamp((s3 - s4) * self.lower_gain, -self.max_seg_angle, self.max_seg_angle)

        upper_pitch = self.clamp((s5 - s6) * self.upper_gain, -self.max_seg_angle, self.max_seg_angle)
        upper_roll  = self.clamp((s7 - s8) * self.upper_gain, -self.max_seg_angle, self.max_seg_angle)

        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()

        # 1. Servo horn rotations on the base
        for name in self.servo_names:
            msg.name.append(name)
            msg.position.append(self.servo_pos[name])

        # 2. All 15 segments (Pitch & Roll)
        for i in range(1, self.total_segments + 1):
            idx = f'{i:02d}'
            if i <= self.num_lower:
                pitch, roll = lower_pitch, lower_roll
            else:
                pitch, roll = upper_pitch, upper_roll

            msg.name.append(f'seg_{idx}_pitch')
            msg.position.append(pitch)
            msg.name.append(f'seg_{idx}_roll')
            msg.position.append(roll)

        self.pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = TendonKinematicsNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
