#!/usr/bin/env python3
"""Turtlesim kaplumbagasiyla 5 koseli yildiz (pentagram) cizen dugum.

Akis:
  1. go_to_goal: pose geri beslemesiyle (3.0, 3.0) noktasina git.
  2. Yonu 0 dereceye getir.
  3. (Bonus) /clear servisini cagirip tuvali temizle.
  4. 5 kez: 'kenar' birim ileri git, 144 derece sola don.

Tum hareketler pose geri beslemeli (kapali dongu) oldugundan
kenar uzunluklari ve donus acilari acik donguye gore cok daha tutarlidir.
"""

import math

import rclpy
from rclpy.node import Node

from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from std_srvs.srv import Empty


def aci_normalize(a):
    """Aciyi [-pi, pi] araligina indirger."""
    return math.atan2(math.sin(a), math.cos(a))


class YildizCizer(Node):
    def __init__(self):
        super().__init__('yildiz_cizer')

        # Kenar uzunlugu parametresi (varsayilan 4.0)
        self.declare_parameter('kenar', 4.0)
        self.kenar = self.get_parameter('kenar').value

        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pose = None
        self.create_subscription(Pose, '/turtle1/pose', self._pose_cb, 10)
        self.clear_cli = self.create_client(Empty, '/clear')

        self.lin_hiz = 1.5   # m/s ust sinir
        self.ang_hiz = 1.5   # rad/s ust sinir

    # --- yardimcilar ---
    def _pose_cb(self, msg):
        self.pose = msg

    def _bekle_pose(self):
        while self.pose is None and rclpy.ok():
            rclpy.spin_once(self)

    def _dur(self):
        self.cmd_pub.publish(Twist())

    # --- hareket ilkelleri (hepsi kapali dongu) ---
    def hedefe_git(self, gx, gy):
        """go_to_goal: oransal kontrolcu ile (gx, gy) noktasina gider."""
        self._bekle_pose()
        twist = Twist()
        while rclpy.ok():
            rclpy.spin_once(self)
            dx = gx - self.pose.x
            dy = gy - self.pose.y
            mesafe = math.hypot(dx, dy)
            if mesafe < 0.1:
                break
            hedef_aci = math.atan2(dy, dx)
            aci_hata = aci_normalize(hedef_aci - self.pose.theta)
            # Once hizalan, sonra ilerle
            if abs(aci_hata) > 0.1:
                twist.linear.x = 0.0
                twist.angular.z = 2.0 * aci_hata
            else:
                twist.linear.x = min(self.lin_hiz, 1.5 * mesafe)
                twist.angular.z = aci_hata
            self.cmd_pub.publish(twist)
        self._dur()

    def yone_don(self, hedef_theta):
        """Kaplumbagayi istenen mutlak yone (rad) cevirir."""
        self._bekle_pose()
        twist = Twist()
        while rclpy.ok():
            rclpy.spin_once(self)
            hata = aci_normalize(hedef_theta - self.pose.theta)
            if abs(hata) < 0.02:
                break
            twist.angular.z = max(-self.ang_hiz, min(self.ang_hiz, 2.0 * hata))
            self.cmd_pub.publish(twist)
        self._dur()

    def ileri_git(self, mesafe):
        """Bulundugu yonde 'mesafe' birim ilerler (katedilen yola bakarak)."""
        self._bekle_pose()
        x0, y0 = self.pose.x, self.pose.y
        twist = Twist()
        while rclpy.ok():
            rclpy.spin_once(self)
            gidilen = math.hypot(self.pose.x - x0, self.pose.y - y0)
            kalan = mesafe - gidilen
            if kalan <= 0.02:
                break
            # Hedefe yaklasinca yavasla -> asma (overshoot) azalir
            twist.linear.x = max(0.4, min(self.lin_hiz, 2.0 * kalan))
            self.cmd_pub.publish(twist)
        self._dur()

    def sola_don(self, aci):
        """Donulen toplam aciyi integre ederek 'aci' rad sola doner."""
        self._bekle_pose()
        donulen = 0.0
        onceki = self.pose.theta
        twist = Twist()
        while rclpy.ok() and donulen < aci:
            rclpy.spin_once(self)
            d = aci_normalize(self.pose.theta - onceki)
            donulen += abs(d)
            onceki = self.pose.theta
            kalan = aci - donulen
            twist.angular.z = max(0.4, min(self.ang_hiz, 2.0 * kalan))
            self.cmd_pub.publish(twist)
        self._dur()

    def temizle(self):
        """Bonus: cizimden once /clear servisini cagirir."""
        if not self.clear_cli.wait_for_service(timeout_sec=2.0):
            self.get_logger().warn('/clear servisi bulunamadi, atlaniyor.')
            return
        future = self.clear_cli.call_async(Empty.Request())
        rclpy.spin_until_future_complete(self, future)
        self.get_logger().info('Tuval temizlendi (/clear).')

    # --- ana akis ---
    def calistir(self):
        self.get_logger().info(
            f'Baslangic: (3.0, 3.0) hedefi, kenar={self.kenar}'
        )
        self.hedefe_git(3.0, 3.0)
        self.yone_don(0.0)
        self.temizle()  # bonus

        self.get_logger().info('Yildiz ciziliyor...')
        aci = math.radians(144.0)
        for i in range(5):
            self.ileri_git(self.kenar)
            self.sola_don(aci)
            self.get_logger().info(f'Kenar {i + 1}/5 tamam')
        self._dur()
        self.get_logger().info('Yildiz tamamlandi.')


def main(args=None):
    rclpy.init(args=args)
    node = YildizCizer()
    try:
        node.calistir()
    except KeyboardInterrupt:
        pass
    finally:
        node._dur()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
