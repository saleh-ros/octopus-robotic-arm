#!/usr/bin/env python3
"""4-Servo Tendon-Driven Continuum Kinematics & Live Tendon Marker Node."""
import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from geometry_msgs.msg import Point
from visualization_msgs.msg import Marker, MarkerArray

NUM_SEGMENTS   = 15
NUM_JOINTS     = NUM_SEGMENTS + 1  # 15 vertebrae + articulated tip_cap
BASE_RADIUS    = 16.5
TIP_RADIUS     = 9.5
BODY_H_BASE    = 13.5
BODY_H_TIP     = 9.5
BALL_RATIO     = 0.42
NECK_EXTRA_GAP = 1.4
BASE_BODY_H    = 12.0
TENDON_MARGIN  = 2.4
TIP_CAP_H      = 13.0

CROWN_TOP_Z    = 0.0517
SHAFT_Z        = 0.0252
PULLEY_GROOVE_R = 0.0183  # 36.6 mm / 2
TENDON_R0      = (BASE_RADIUS - TENDON_MARGIN) / 1000.0  # 0.0141 m
AVG_TENDON_R   = ((BASE_RADIUS + TIP_RADIUS) * 0.5 - TENDON_MARGIN) / 1000.0  # 0.0106 m
MAX_SEG_ANGLE  = 0.25

SERVO_NAMES = ["servo_0_xp", "servo_1_yp", "servo_2_xm", "servo_3_ym"]


def r_outer_at(idx: float) -> float:
    return BASE_RADIUS - (BASE_RADIUS - TIP_RADIUS) * (idx / NUM_SEGMENTS)


def body_h_at(idx: float) -> float:
    return BODY_H_BASE - (BODY_H_BASE - BODY_H_TIP) * (idx / NUM_SEGMENTS)


def r_ball_at(idx: float) -> float:
    return r_outer_at(idx) * BALL_RATIO


def r_tendon_m(idx: float) -> float:
    return (r_outer_at(idx) - TENDON_MARGIN) / 1000.0


def seg_ball_z_m(idx: int) -> float:
    return (body_h_at(idx) + 0.7071 * r_ball_at(idx + 1) + NECK_EXTRA_GAP) / 1000.0


BASE_BALL_Z_M = (BASE_BODY_H + 0.7071 * r_ball_at(0) + NECK_EXTRA_GAP) / 1000.0
SEG_STEP_Z = [seg_ball_z_m(i) for i in range(NUM_SEGMENTS)]
SEG_BODY_H = [body_h_at(i) / 1000.0 for i in range(NUM_SEGMENTS)]
SEG_TENDON_R = [r_tendon_m(i) for i in range(NUM_SEGMENTS + 1)]


def mat_mul(A, B):
    return [
        [sum(A[r][k] * B[k][c] for k in range(3)) for c in range(3)]
        for r in range(3)
    ]


def mat_vec(R, v):
    return [
        R[0][0] * v[0] + R[0][1] * v[1] + R[0][2] * v[2],
        R[1][0] * v[0] + R[1][1] * v[1] + R[1][2] * v[2],
        R[2][0] * v[0] + R[2][1] * v[1] + R[2][2] * v[2],
    ]


def rot_y(a: float):
    c, s = math.cos(a), math.sin(a)
    return [[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]]


def rot_x(a: float):
    c, s = math.cos(a), math.sin(a)
    return [[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]]


class TendonKinematicsNode(Node):
    def __init__(self):
        super().__init__("tendon_kinematics")
        self.servos = {name: 0.0 for name in SERVO_NAMES}

        self.sub = self.create_subscription(
            JointState, "/servo_states", self._on_servo_states, 10
        )
        self.pub_js = self.create_publisher(JointState, "/joint_states", 10)
        self.pub_markers = self.create_publisher(MarkerArray, "/tendon_markers", 10)
        self.timer = self.create_timer(1.0 / 30.0, self._publish_state)
        self.get_logger().info("4-Servo Quad-Arch Octopus Arm Kinematics Node Started.")

    def _on_servo_states(self, msg: JointState):
        for name, pos in zip(msg.name, msg.position):
            if name in self.servos:
                self.servos[name] = float(pos)

    def _publish_state(self):
        s0 = self.servos["servo_0_xp"]  # +X tendon
        s1 = self.servos["servo_1_yp"]  # +Y tendon
        s2 = self.servos["servo_2_xm"]  # -X tendon
        s3 = self.servos["servo_3_ym"]  # -Y tendon

        # Physical pull: delta_L = R_pulley * 0.5 * (s_pos - s_neg)
        # Total bend angle Phi ~= delta_L / AVG_TENDON_R distributed smoothly across 16 joints
        total_pitch = (PULLEY_GROOVE_R * 0.5 * (s0 - s2)) / AVG_TENDON_R
        total_roll  = (PULLEY_GROOVE_R * 0.5 * (s3 - s1)) / AVG_TENDON_R

        # Mild progressive curvature toward thinner tip (tapered stiffness)
        weights = [0.75 + 0.50 * (i / (NUM_JOINTS - 1)) for i in range(NUM_JOINTS)]
        w_sum = sum(weights)

        pitches = []
        rolls = []
        for w in weights:
            p = max(-MAX_SEG_ANGLE, min(MAX_SEG_ANGLE, total_pitch * (w / w_sum)))
            r = max(-MAX_SEG_ANGLE, min(MAX_SEG_ANGLE, total_roll  * (w / w_sum)))
            pitches.append(p)
            rolls.append(r)

        now = self.get_clock().now().to_msg()
        js = JointState()
        js.header.stamp = now

        names = list(SERVO_NAMES)
        positions = [s0, s1, s2, s3]

        for i in range(NUM_SEGMENTS):
            names.extend([f"seg_{i}_pitch", f"seg_{i}_roll"])
            positions.extend([pitches[i], rolls[i]])

        names.extend(["tip_pitch", "tip_roll"])
        positions.extend([pitches[-1], rolls[-1]])

        js.name = names
        js.position = positions
        self.pub_js.publish(js)

        self._publish_tendon_markers(now, pitches, rolls)

    def _publish_tendon_markers(self, stamp, pitches, rolls):
        # Forward kinematics of all 16 segment frames to draw 4 live red tendons
        frames = []
        pos = [0.0, 0.0, CROWN_TOP_Z + BASE_BALL_Z_M]
        R = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]

        for i in range(NUM_JOINTS):
            R = mat_mul(R, mat_mul(rot_y(pitches[i]), rot_x(rolls[i])))
            frames.append((list(pos), [row[:] for row in R]))
            if i < NUM_SEGMENTS:
                step = mat_vec(R, [0.0, 0.0, SEG_STEP_Z[i]])
                pos = [pos[0] + step[0], pos[1] + step[1], pos[2] + step[2]]

        arr = MarkerArray()
        for k in range(4):
            ang = k * (math.pi / 2.0)
            ca, sa = math.cos(ang), math.sin(ang)

            m = Marker()
            m.header.frame_id = "base_link"
            m.header.stamp = stamp
            m.ns = "tendons"
            m.id = k
            m.type = Marker.LINE_STRIP
            m.action = Marker.ADD
            m.scale.x = 0.0014
            m.color.r = 0.95
            m.color.g = 0.16
            m.color.b = 0.16
            m.color.a = 0.95

            pts = [
                # Straight vertical run from pulley tangent up through arch crown & base_mount
                Point(x=TENDON_R0 * ca, y=TENDON_R0 * sa, z=SHAFT_Z),
                Point(x=TENDON_R0 * ca, y=TENDON_R0 * sa, z=CROWN_TOP_Z),
                Point(x=TENDON_R0 * ca, y=TENDON_R0 * sa, z=CROWN_TOP_Z + BASE_BODY_H / 1000.0),
            ]
            for i in range(NUM_SEGMENTS):
                p_f, R_f = frames[i]
                rt = SEG_TENDON_R[i]
                local = [rt * ca, rt * sa, SEG_BODY_H[i] * 0.5]
                w = mat_vec(R_f, local)
                pts.append(Point(x=p_f[0] + w[0], y=p_f[1] + w[1], z=p_f[2] + w[2]))

            # Anchor inside tip_cap
            p_tip, R_tip = frames[-1]
            rt_tip = SEG_TENDON_R[-1]
            w_tip = mat_vec(R_tip, [rt_tip * ca, rt_tip * sa, (TIP_CAP_H * 0.7) / 1000.0])
            pts.append(Point(x=p_tip[0] + w_tip[0], y=p_tip[1] + w_tip[1], z=p_tip[2] + w_tip[2]))

            m.points = pts
            arr.markers.append(m)

        self.pub_markers.publish(arr)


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


if __name__ == "__main__":
    main()
