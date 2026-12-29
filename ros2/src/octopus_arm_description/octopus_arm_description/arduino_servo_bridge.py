#!/usr/bin/env python3
"""Real-time ROS 2 -> Arduino UNO R4 Minima 4-Servo Serial Bridge."""
import math
import time
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

try:
    import serial
    from serial.tools import list_ports
except ImportError:
    serial = None
    list_ports = None

SERVO_NAMES = ["servo_0_xp", "servo_1_yp", "servo_2_xm", "servo_3_ym"]


class ArduinoServoBridge(Node):
    def __init__(self):
        super().__init__("arduino_servo_bridge")
        self.declare_parameter("port", "")
        self.declare_parameter("baudrate", 115200)
        # Change any 1 to -1 if that physical servo spins opposite to RViz2
        self.declare_parameter("servo_dirs", [1, 1, 1, 1])
        # Center trim offset in degrees per servo
        self.declare_parameter("servo_trims", [0, 0, 0, 0])

        self.port_param = str(self.get_parameter("port").value)
        self.baudrate = int(self.get_parameter("baudrate").value)
        self.dirs = [int(x) for x in self.get_parameter("servo_dirs").value]
        self.trims = [int(x) for x in self.get_parameter("servo_trims").value]

        self.ser = None
        self.target_deg = [90, 90, 90, 90]
        self.last_sent = None
        self.warned_missing = False

        self.sub = self.create_subscription(
            JointState, "/servo_states", self._on_servo_states, 10
        )
        self.create_timer(1.0 / 30.0, self._tx_loop)
        self.create_timer(2.0, self._ensure_connected)
        self._ensure_connected()

    def _find_port(self):
        if self.port_param:
            return self.port_param
        if list_ports is None:
            return None
        ports = list(list_ports.comports())
        for p in ports:
            if p.vid == 0x2341:
                return p.device
        for p in ports:
            if "ttyACM" in p.device or "ttyUSB" in p.device:
                return p.device
        return None

    def _ensure_connected(self):
        if serial is None:
            self.get_logger().error("pyserial not installed! Run: sudo apt install python3-serial")
            return
        if self.ser is not None and self.ser.is_open:
            return

        port = self._find_port()
        if not port:
            if not self.warned_missing:
                self.get_logger().warn("Waiting for Arduino UNO R4 Minima on USB...")
                self.warned_missing = True
            return

        try:
            self.ser = serial.Serial(port, self.baudrate, timeout=0.05, write_timeout=0.1)
            time.sleep(0.4)
            self.ser.reset_input_buffer()
            self.last_sent = None
            self.warned_missing = False
            self.get_logger().info(f"Connected to Arduino UNO R4 Minima on {port} @ {self.baudrate}")
        except Exception as e:
            self.ser = None
            self.get_logger().warn(f"Cannot open {port}: {e}")

    def _on_servo_states(self, msg: JointState):
        for name, pos in zip(msg.name, msg.position):
            if name in SERVO_NAMES:
                idx = SERVO_NAMES.index(name)
                deg = int(round(90.0 + math.degrees(float(pos)) * self.dirs[idx] + self.trims[idx]))
                self.target_deg[idx] = max(0, min(180, deg))

    def _tx_loop(self):
        if self.ser is None or not self.ser.is_open:
            return
        frame = tuple(self.target_deg)
        if frame == self.last_sent:
            return
        try:
            cmd = f"S,{frame[0]},{frame[1]},{frame[2]},{frame[3]}\n"
            self.ser.write(cmd.encode("ascii"))
            self.last_sent = frame
        except Exception as e:
            self.get_logger().warn(f"Serial write error ({e}); reconnecting...")
            try:
                self.ser.close()
            except Exception:
                pass
            self.ser = None

    def destroy_node(self):
        if self.ser is not None and self.ser.is_open:
            try:
                self.ser.close()
            except Exception:
                pass
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = ArduinoServoBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
