#!/usr/bin/env python3
"""Node cekrek: menunggu perintah di /capture/trigger (dari planner setelah robot berhenti & menghadap kotak),
memeriksa frame saat ini, lalu menyimpan foto dan menampilkannya di /capture/image (slot RViz 'Kamera captured').

Topik:  /capture/trigger (String JSON {target,n,force})  ->  /capture/result (String 'ok|forced|fail|warna|path/alasan')
        /capture/image  (Image, diterbitkan ulang 2 Hz berisi foto terakhir / placeholder)"""
import json
import os
import time

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from std_msgs.msg import String

import cv2

from . import capture_core as cc
from .detector_node import bgr_to_img, img_to_bgr


class Capture(Node):
    def __init__(self):
        super().__init__("capture")
        P = self.declare_parameter
        self.dir = os.path.expanduser(P("save_dir", "~/robot_captures").value)
        self.tol = P("center_tol", 0.18).value
        self.rmin = P("min_range", 0.9).value
        self.rmax = P("max_range", 4.2).value
        os.makedirs(self.dir, exist_ok=True)
        self.raw = self.ann = self.vis = None
        self.vis_t = 0.0
        self.shown = cc.placeholder()
        self.create_subscription(Image, "/camera/image_raw", self.on_raw, qos_profile_sensor_data)
        self.create_subscription(Image, "/detect/image_annotated", self.on_ann, qos_profile_sensor_data)
        self.create_subscription(String, "/detect/visible", self.on_vis, 1)
        self.create_subscription(String, "/capture/trigger", self.on_trigger, 10)
        self.pub_img = self.create_publisher(Image, "/capture/image", 1)
        self.pub_res = self.create_publisher(String, "/capture/result", 10)
        self.create_timer(0.5, self.republish)
        self.get_logger().info(f"capture siap, foto disimpan di {self.dir}")

    def on_raw(self, m):
        try:
            self.raw = img_to_bgr(m)
        except Exception:
            pass

    def on_ann(self, m):
        try:
            self.ann = img_to_bgr(m)
        except Exception:
            pass

    def on_vis(self, m):
        try:
            self.vis, self.vis_t = json.loads(m.data), self.get_clock().now().nanoseconds * 1e-9
        except Exception:
            pass

    def reply(self, kind, color, info):
        self.pub_res.publish(String(data=f"{kind}|{color}|{info}"))

    def on_trigger(self, m):
        try:
            t = json.loads(m.data)
            color, n, force = t["target"], int(t["n"]), bool(t.get("force", False))
        except Exception as e:
            self.get_logger().warn(f"perintah cekrek tidak valid: {e}")
            return
        now = self.get_clock().now().nanoseconds * 1e-9
        if self.vis is None or now - self.vis_t > 1.0:
            ok, why, det = False, "tidak ada data deteksi terbaru", None
        else:
            ok, why, det = cc.verify(self.vis, color, self.tol, self.rmin, self.rmax)
        if not ok and not force:
            self.get_logger().warn(f"cekrek {color} ditolak: {why}")
            self.reply("fail", color, why)
            return
        base = self.ann if self.ann is not None else self.raw
        if base is None:
            self.reply("fail", color, "belum ada gambar kamera")
            return
        nama = cc.NAMA.get(color, color.upper())
        rng = f" {det['range']:.1f} m" if det and det.get("range") else ""
        label = f"CAPTURE {n}/2 KOTAK {nama}{rng}" + ("" if ok else "  [TIDAK TERVERIFIKASI: " + why + "]")
        shot = cc.banner(base, label, ok)
        stamp = time.strftime("%H%M%S")
        stem = os.path.join(self.dir, f"{n:02d}_{nama.lower()}_{stamp}")
        cv2.imwrite(stem + "_anotasi.png", shot)
        if self.raw is not None:
            cv2.imwrite(stem + "_raw.png", self.raw)
        self.shown = shot
        self.get_logger().info(f"CEKREK {n}/2 kotak {nama}: {stem}_anotasi.png ({'terverifikasi' if ok else why})")
        self.reply("ok" if ok else "forced", color, stem + "_anotasi.png")
        self.republish()

    def republish(self):
        h = Image().header
        h.stamp, h.frame_id = self.get_clock().now().to_msg(), "camera_link"
        self.pub_img.publish(bgr_to_img(self.shown, h))


def main():
    rclpy.init()
    rclpy.spin(Capture())


if __name__ == "__main__":
    main()
