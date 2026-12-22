"""Mesin status tantangan foto (tanpa ROS): kotak BIRU dulu, lalu HIJAU, bergantian & sekali saja.

Alur tiap target: IDLE (robot jalan di rute) -> jarak ke kotak <= shoot_dist -> TURN (diam di tempat, putar menghadap kotak)
-> HOLD (diam `hold` detik) -> WAIT (kirim perintah cekrek, tunggu hasil) -> berhasil: target berikutnya / gagal: ulangi TURN.
Percobaan terakhir dipaksa (foto tetap diambil, ditandai tidak terverifikasi) supaya misi tidak macet."""
import json
import math

IDLE, TURN, HOLD, WAIT = "IDLE", "TURN", "HOLD", "WAIT"


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


class ShootMission:
    def __init__(self, targets=("blue", "green"), shoot_dist=2.6, hold=1.0, tol=math.radians(4.0), settle=0.6,
                 max_tries=3, turn_timeout=8.0, wait_timeout=4.0, log=print):
        self.targets, self.shoot_dist, self.hold, self.tol = list(targets), shoot_dist, hold, tol
        self.settle, self.max_tries, self.turn_timeout, self.wait_timeout = settle, max_tries, turn_timeout, wait_timeout
        self.log = log
        self.stage, self.state, self.tries = 0, IDLE, 0
        self.t = self.align = self.tgt_xy = None
        self.results = []          # [(warna, 'ok'|'dipaksa'|'dilewati')]

    @property
    def finished(self):
        return self.stage >= len(self.targets)

    def status(self):
        if self.finished:
            return "foto selesai " + ",".join(f"{c}:{r}" for c, r in self.results)
        return f"foto target={self.targets[self.stage]} {self.state}"

    def _find(self, objs, color, p):
        c = [o for o in objs if o.get("label") == "box" and o.get("color") == color]
        return min(c, key=lambda o: math.hypot(o["x"] - p[0], o["y"] - p[1])) if c else None

    def step(self, now, p, objs):
        """p=(x,y,yaw). Return (sibuk, v, w, trigger|None). sibuk=True -> planner harus menuruti v,w ini (diam/putar)."""
        if self.finished:
            return False, 0.0, 0.0, None
        color = self.targets[self.stage]
        tgt = self._find(objs, color, p)
        if self.state == IDLE:
            if tgt is None or math.hypot(tgt["x"] - p[0], tgt["y"] - p[1]) > self.shoot_dist:
                return False, 0.0, 0.0, None
            self.state, self.t, self.align, self.tgt_xy = TURN, now, None, (tgt["x"], tgt["y"])
            self.log(f"foto {color}: kotak dalam jangkauan -> berhenti & menghadap")
        if tgt is not None:
            self.tgt_xy = (tgt["x"], tgt["y"])
        if self.state == TURN:
            err = wrap(math.atan2(self.tgt_xy[1] - p[1], self.tgt_xy[0] - p[0]) - p[2])
            timeout = now - self.t > self.turn_timeout
            if abs(err) < self.tol:
                self.align = now if self.align is None else self.align
                if now - self.align >= self.settle or timeout:
                    self.state, self.t = HOLD, now
                return True, 0.0, 0.0, None
            self.align = None
            if timeout:
                self.state, self.t = HOLD, now
                return True, 0.0, 0.0, None
            w = max(0.2, min(0.9, 1.8 * abs(err)))
            return True, 0.0, math.copysign(w, err), None
        if self.state == HOLD:
            if now - self.t >= self.hold:
                self.state, self.t = WAIT, now
                trig = {"target": color, "n": self.stage + 1, "force": self.tries >= self.max_tries - 1}
                return True, 0.0, 0.0, json.dumps(trig)
            return True, 0.0, 0.0, None
        if self.state == WAIT and now - self.t > self.wait_timeout:
            self.log(f"foto {color}: tidak ada balasan dari node capture")
            self.on_result(now, False)
        return self.state != IDLE, 0.0, 0.0, None

    def on_result(self, now, ok, forced=False):
        if self.state != WAIT:
            return
        color = self.targets[self.stage]
        if ok:
            self.results.append((color, "dipaksa" if forced else "ok"))
            self.stage, self.state, self.tries = self.stage + 1, IDLE, 0
            return
        self.tries += 1
        if self.tries >= self.max_tries:
            self.results.append((color, "dilewati"))
            self.stage, self.state, self.tries = self.stage + 1, IDLE, 0
        else:
            self.state, self.t, self.align = TURN, now, None
