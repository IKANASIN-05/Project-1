"""Logika cekrek tanpa ROS: verifikasi apakah frame saat ini layak jadi foto target, dan gambar banner/placeholder."""
import cv2
import numpy as np

NAMA = {"blue": "BIRU", "green": "HIJAU"}


def verify(vis, color, tol=0.18, rmin=0.9, rmax=4.2):
    """vis = JSON dari /detect/visible ({'w','h','dets':[...]}). Return (ok, alasan, deteksi).
    Syarat: kotak `color` terlihat, tidak terpotong tepi frame, dekat tengah gambar, dan jaraknya wajar."""
    W = vis.get("w", 640)
    c = [d for d in vis.get("dets", []) if d["label"] == "box" and d["color"] == color]
    if not c:
        return False, f"kotak {NAMA.get(color, color)} tidak terlihat di frame", None
    d = max(c, key=lambda d: (d["x2"] - d["x1"]) * (d["y2"] - d["y1"]))
    if d["border"]:
        return False, "kotak terpotong tepi frame", d
    off = abs(d["u"] - W / 2.0) / W
    if off > tol:
        return False, f"kotak belum di tengah (geser {off * 100:.0f}% lebar)", d
    r = d.get("range")
    if r is not None and not (rmin <= r <= rmax):
        return False, f"jarak {r:.1f} m di luar {rmin}-{rmax} m", d
    return True, "ok", d


def banner(img, text, ok=True):
    out = img.copy()
    col = (0, 140, 0) if ok else (0, 0, 200)
    cv2.rectangle(out, (0, 0), (out.shape[1], 30), col, -1)
    cv2.putText(out, text, (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)
    return out


def placeholder(text="BELUM ADA CAPTURE", w=640, h=480):
    img = np.full((h, w, 3), 60, np.uint8)
    cv2.putText(img, text, (w // 2 - 170, h // 2), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (220, 220, 220), 2, cv2.LINE_AA)
    return img
