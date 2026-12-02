#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Clack-Clack —— 会敲键盘的黑色小猫桌宠。

零第三方依赖，只用 Python 标准库（tkinter + winsound）。
Windows 上以无边框、置顶、透明窗口悬浮在桌面；检测到你打字时，
小猫会跟着快速抖动并发出机械键盘的"哒哒"声。
"""

import os
import sys
import json
import random
import platform
import time

import tkinter as tk

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")
SOUNDS = os.path.join(BASE, "sounds")
CONFIG = os.path.join(BASE, "config.json")

COLKEY = "#ff00ff"          # 透明抠色（洋红，猫身上没有这个颜色）
OPEN_BG = "#1b1b1f"         # 不支持透明时的兜底底色

IS_WIN = platform.system() == "Windows"
IS_MAC = platform.system() == "Darwin"

# 参与"打字"检测的按键：字母、数字、空格、回车、退格、常用标点
VK_CODES = (
    list(range(0x41, 0x5B)) + list(range(0x30, 0x3A)) +
    [0x08, 0x0D, 0x20, 0xBA, 0xBB, 0xBC, 0xBD, 0xBE, 0xBF,
     0xC0, 0xDB, 0xDC, 0xDD, 0xDE]
)


def load_config():
    try:
        with open(CONFIG, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_config(data):
    try:
        with open(CONFIG, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


class CatPet(object):
    def __init__(self, root):
        self.root = root
        self.cfg = load_config()
        self.muted = bool(self.cfg.get("muted"))

        root.overrideredirect(True)
        root.attributes("-topmost", True)
        try:
            root.attributes("-transparentcolor", COLKEY)
            self.transparent = True
        except tk.TclError:
            self.transparent = False

        bg = COLKEY if self.transparent else OPEN_BG
        root.configure(bg=bg)

        img_name = "cat_colkey.png" if self.transparent else "cat.png"
        self.img = tk.PhotoImage(file=os.path.join(ASSETS, img_name))
        self.w = self.img.width()
        self.h = self.img.height()

        self.canvas = tk.Canvas(root, width=self.w, height=self.h,
                                bg=bg, highlightthickness=0, bd=0)
        self.canvas.pack()
        self.sprite = self.canvas.create_image(self.w // 2, self.h // 2,
                                               image=self.img)

        self.phase = 0
        self.typing_until = 0.0
        self.prev_keys = {}
        self.last_clack = 0.0
        self.drag_off = (0, 0)

        self.place()
        self.bind_events()
        self.tick()
        if IS_WIN:
            self.poll_keys()

    # ---------- 位置 ----------
    def place(self):
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = self.cfg.get("x")
        y = self.cfg.get("y")
        if x is None or y is None:
            x = sw - self.w - 40
            y = sh - self.h - 80
        x = max(0, min(int(x), sw - self.w))
        y = max(0, min(int(y), sh - self.h))
        self.root.geometry("%dx%d+%d+%d" % (self.w, self.h, x, y))

    # ---------- 交互 ----------
    def bind_events(self):
        self.canvas.bind("<Button-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_drop)
        self.canvas.bind("<Double-Button-1>", lambda e: self.clack(force=True))
        self.canvas.bind("<Button-3>", self.on_menu)

    def on_press(self, event):
        self.drag_off = (event.x_root - self.root.winfo_x(),
                         event.y_root - self.root.winfo_y())

    def on_drag(self, event):
        x = event.x_root - self.drag_off[0]
        y = event.y_root - self.drag_off[1]
        self.root.geometry("+%d+%d" % (x, y))

    def on_drop(self, event):
        self.cfg["x"] = self.root.winfo_x()
        self.cfg["y"] = self.root.winfo_y()
        save_config(self.cfg)

    def on_menu(self, event):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="取消静音" if self.muted else "静音",
                         command=self.toggle_mute)
        menu.add_command(label="回到右下角", command=self.reset_pos)
        menu.add_separator()
        menu.add_command(label="退出", command=self.quit)
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def toggle_mute(self):
        self.muted = not self.muted
        self.cfg["muted"] = self.muted
        save_config(self.cfg)

    def reset_pos(self):
        self.cfg.pop("x", None)
        self.cfg.pop("y", None)
        save_config(self.cfg)
        self.place()

    def quit(self):
        self.cfg["x"] = self.root.winfo_x()
        self.cfg["y"] = self.root.winfo_y()
        self.cfg["muted"] = self.muted
        save_config(self.cfg)
        self.root.destroy()

    # ---------- 声音 ----------
    def clack(self, force=False):
        if self.muted:
            return
        now = time.time()
        if not force and now - self.last_clack < 0.06:
            return
        self.last_clack = now
        wav = os.path.join(SOUNDS, "clack_%d.wav" % random.randint(1, 4))
        if not os.path.exists(wav):
            return
        try:
            if IS_WIN:
                import winsound
                winsound.PlaySound(wav, winsound.SND_FILENAME |
                                   winsound.SND_ASYNC | winsound.SND_NODEFAULT)
            elif IS_MAC:
                os.system("afplay '%s' &" % wav)
            else:
                os.system("aplay -q '%s' 2>/dev/null &" % wav)
        except Exception:
            pass

    # ---------- 打字检测 ----------
    def poll_keys(self):
        try:
            import ctypes
            user32 = ctypes.windll.user32
            pressed = False
            for vk in VK_CODES:
                state = user32.GetAsyncKeyState(vk) & 0x8000
                if state and not self.prev_keys.get(vk):
                    pressed = True
                self.prev_keys[vk] = state
            if pressed:
                self.typing_until = time.time() + 0.55
                self.clack()
        except Exception:
            pass
        self.root.after(45, self.poll_keys)

    # ---------- 动画 ----------
    def tick(self):
        if time.time() < self.typing_until:
            dy = random.choice((-3, -2, 1, 2, 0))
            delay = 70
        else:
            self.phase += 1
            dy = 2 if (self.phase // 9) % 2 else 0
            delay = 230
        self.canvas.coords(self.sprite, self.w // 2, self.h // 2 + dy)
        self.root.after(delay, self.tick)


def main():
    if not os.path.isdir(ASSETS):
        sys.exit("找不到 assets 目录，请保持项目目录完整")
    root = tk.Tk()
    CatPet(root)
    root.mainloop()


if __name__ == "__main__":
    main()
