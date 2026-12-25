#!/usr/bin/env python3
"""
Sameko Saba Q-Version Desktop Pet for Windows (PyQt6) — v2.0 Live2D Physics Edition
Classic Sailor Outfit + Live2D Layered Eye/Head Tracking & Spring Physics + Kaniki Red Crab

Features:
- True 32-bit per-pixel transparent always-on-top frameless Windows pet
- Live2D-style layered rig:
  * Global real-time eye tracking following your Windows mouse cursor anywhere on screen
  * Smooth 2.5D head tilt & ear counter-parallax toward the mouse cursor
  * Independent 2nd-order spring-damper physics on both twintails, big blue fish tail, and fluffy ears
  * Seamless blinking + cute talking lip-sync when speech bubbles appear
- Walks atop the Windows taskbar, smug ':3' sitting, cozy sleeping with floating Zzz
- Interactive drag-and-drop with collar pendulum swing, gravity fall, and landing impulse into hair/tail springs
- Summonable / persistent Kaniki red crab companion scuttling across the taskbar
- Fully non-blocking async context menu (menu.popup) + pre-cached rendering so UI never freezes
- Windows system tray icon + Lighthouse Pomodoro / hydration reminder + persistent JSON settings
"""

from __future__ import annotations

import json
import math
import os
import random
import sys
import time
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from PyQt6.QtCore import QPoint, QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import (
    QAction,
    QActionGroup,
    QColor,
    QCursor,
    QFont,
    QFontMetrics,
    QGuiApplication,
    QIcon,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QTransform,
)
from PyQt6.QtWidgets import QApplication, QMenu, QMessageBox, QSystemTrayIcon, QWidget


APP_NAME = "Sameko Saba Chibi SD Pet"
APP_VERSION = "1.3.11"

SIZE_PRESETS = {
    "mini": 136,
    "normal": 184,
    "large": 240,
}

QUOTES = {
    "zh_en": {
        "greet": [
            "yoho! 🐟 我是 Saba！",
            "yoho!! 移动鼠标看看，鱼鱼会盯着你哦~ 👀🐟",
            "yoho! 🐟 粗线肉墩扁平 Q 版 Saba 报到！方块眼来陪你啦~",
        ],
        "idle": [
            "yoho! 🐟",
            "Pey-pah-boat! ⛵",
            "I'm a certified fish! 🐟",
            "35cm？才不是35厘米呢！Nooo!",
            "我不是吉娃娃，我是鱼！🐟",
            "今天也在灯塔好好值班~",
            "有没有亮晶晶的贝壳呀 🐚",
            "想喝冰咖啡了… ☕",
            "咕噜咕噜~ 🐟",
            "Gloria a las Sabas! ✨",
        ],
        "happy": [
            "yoho!! 好开心！🐟✨",
            "嘿嘿~ 再摸摸鱼头！💙",
            "I'm a certified happy fish! 🐟",
            "Pey-pah-boat! ⛵✨",
            "呜哇~ 舒服~ 尾巴停不下来了 🐟💙",
            "蟹哥最好啦！yoho! 🦀",
        ],
        "drag": [
            "呜哇！别像拎小猫一样拎我后背啦~ 🐟",
            "手脚都垂下来了…快放我下去嘛~",
            "W-wait! 水手服后背要被揪皱啦！",
            "抬头盯着你哦…轻点晃我啦~ 🐟",
            "被横着拎起来了…像条晃悠的小鱼干…",
        ],
        "sit": [
            "哼哼~ 摸鱼时间到 :3",
            "I'm a certified fish. :3",
            "在任务栏上歇会儿~ 🐟",
            "这不是偷懒，这是灯塔巡逻间隙 :3",
        ],
        "sleep": [
            "Zzz… 贝壳… 纸船…",
            "呼呼… 鱼也要睡午觉…",
            "Zzz… 梦里全是音游全连…",
        ],
        "wake": [
            "唔嗯？我没睡着！yoho! 🐟",
            "啊！灯塔的灯还亮着吧？！",
        ],
        "crab_greet": [
            "yoho! 谢谢 Kaniki 送的贝壳！🦀🐚",
            "哇！是蟹哥！带来好漂亮的贝壳！🦀✨",
            "Hi Kaniki!! 一起在桌面玩吧！🦀🐟",
        ],
        "timer_done": [
            "yoho! ⏰ 休息时间到啦，起来喝口水伸个懒腰吧！🐟",
            "叮咚~ ⏰ 灯塔守望提醒：记得活动一下眼睛和肩膀哦！💙",
        ],
    },
    "en": {
        "greet": [
            "yoho! 🐟 Live2D Saba reporting in!",
            "yoho!! Move your mouse — this fish is watching~ 👀🐟",
        ],
        "idle": [
            "yoho! 🐟",
            "Pey-pah-boat! ⛵",
            "I'm a certified fish! 🐟",
            "35cm tall? Nooo!",
            "I'm not a chihuahua by the way!",
            "Keeping the lighthouse glowing~",
            "Time to collect shiny seashells! 🐚",
            "Need more coffee... ☕",
            "Gloria a las Sabas! ✨",
        ],
        "happy": [
            "yoho!! 🐟✨",
            "Hehe~ Certified happy fish! 💙",
            "Pey-pah-boat!! ⛵✨",
            "Yaaay! Thanks Kaniki! 🦀",
        ],
        "drag": [
            "W-wait! Put the fish down! 🐟",
            "Hey! Watch the sailor collar!",
            "35cm fish airborne!!",
            "Whoa whoa whoa—!",
        ],
        "sit": [
            "Heh... certified fish mode :3",
            "Just vibing on the taskbar~ 🐟",
            "I don't steal. I collect. :3",
        ],
        "sleep": [
            "Zzz... seashells...",
            "Zzz... pey-pah-boat...",
        ],
        "wake": [
            "Huh?! I wasn't sleeping! yoho! 🐟",
            "Wait, is the lighthouse still on?!",
        ],
        "crab_greet": [
            "yoho! Thanks for the seashell, Kaniki! 🦀🐚",
            "Hi Kaniki!! Best crab bro! 🦀✨",
        ],
        "timer_done": [
            "yoho! ⏰ Time for a quick water & stretch break, Kaniki! 🐟",
        ],
    },
}


def resource_path(relative: str) -> Path:
    """Resolve asset paths for both source execution and PyInstaller bundles."""
    if hasattr(sys, "_MEIPASS"):
        base = Path(getattr(sys, "_MEIPASS"))
    else:
        base = Path(__file__).resolve().parent
    return base / relative


def config_path() -> Path:
    """Return a writable config.json path (AppData on Windows for packaged EXE)."""
    if hasattr(sys, "_MEIPASS"):
        appdata = os.environ.get("APPDATA")
        if appdata:
            cfg_dir = Path(appdata) / "SabaChibiPet"
            cfg_dir.mkdir(parents=True, exist_ok=True)
            return cfg_dir / "config_chibi.json"
        return Path.home() / ".saba_chibi_pet.json"
    local_cfg = Path(__file__).resolve().parent / "config_chibi.json"
    try:
        local_cfg.parent.mkdir(parents=True, exist_ok=True)
        return local_cfg
    except OSError:
        return Path.home() / ".saba_chibi_pet.json"


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    text: str
    color: QColor
    size: int
    life: float
    max_life: float


@dataclass
class SpringJoint:
    """2nd-order damped harmonic oscillator for smooth secondary physics."""

    value: float = 0.0
    velocity: float = 0.0
    stiffness: float = 90.0
    damping: float = 11.0
    clamp: float = 24.0

    def impulse(self, dv: float) -> None:
        self.velocity += dv

    def step(self, target: float, dt: float) -> float:
        acc = (target - self.value) * self.stiffness - self.velocity * self.damping
        self.velocity += acc * dt
        self.value += self.velocity * dt
        if self.value > self.clamp:
            self.value = self.clamp
            self.velocity *= -0.25
        elif self.value < -self.clamp:
            self.value = -self.clamp
            self.velocity *= -0.25
        return self.value


def load_config() -> dict:
    defaults = {
        "sprite_size": SIZE_PRESETS["normal"],
        "always_on_top": True,
        "quote_mode": "zh_en",
        "behavior_mode": "auto",  # auto | follow | sit | sleep | stay
        "crab_persistent": False,
        "eye_tracking": True,
        "live_physics": True,
        "arm_pose": "chest",  # chest | down
    }
    path = config_path()
    if path.exists():
        try:
            with path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                defaults.update(data)
        except Exception:
            pass
    return defaults


def save_config(cfg: dict) -> None:
    path = config_path()
    try:
        with path.open("w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


class Live2DRig:
    """Pre-cached Dual-Rig Live2D system: Front eye-tracking rig + 3/4 Turn-Around skeletal walk rig."""

    LAYER_NAMES = [
        "tail",
        "twintail_left",
        "twintail_right",
        "torso",
        "arm_left",
        "arm_right",
        "leg_left",
        "leg_right",
        "ear_left",
        "ear_right",
        "sclera",
        "iris_left",
        "iris_right",
        "head_overlay",
        "head_blink",
        "head_happy",
        "mouth_open",
        "mouth_closed",
        "eye_mask",
    ]

    WALK_LAYER_NAMES = [
        "w_tail",
        "w_twintail_l",
        "w_twintail_r",
        "w_leg_back",
        "w_leg_front",
        "w_arm_back",
        "w_arm_front",
        "w_torso",
        "w_head",
        "w_blink",
        "w_mouth_open",
        "w_mouth_closed",
    ]

    DRAG_LAYER_NAMES = [
        "d_tail",
        "d_leg_front",
        "d_leg_back",
        "d_arm_back",
        "d_twintail_l",
        "d_twintail_r",
        "d_torso",
        "d_arm_front",
        "d_sclera",
        "d_iris_l",
        "d_iris_r",
        "d_eye_mask",
        "d_head_overlay",
        "d_head_blink",
        "d_mouth_closed",
        "d_mouth_open",
    ]

    ARMS_DOWN_LAYER_NAMES = [
        "torso_down",
        "torso_down_ruffle_r",
        "arm_left_down",
        "arm_right_down",
        "arm_left_down_bare",
        "arm_right_down_scrunchie",
    ]

    CHEST_MIRROR_LAYER_NAMES = [
        "arm_left_bare",
        "arm_right_scrunchie",
    ]

    # Fallback normalized center of back clothes when horizontal drag rig is absent
    SCRUFF_X = 0.474
    SCRUFF_Y = 0.545

    def __init__(self) -> None:
        self.available = False
        self.walk_rig_available = False
        self.drag_rig_available = False
        self.arms_down_available = False
        self.layers: Dict[str, QPixmap] = {}
        self.meta: dict = {}
        self.canvas_size = 384

        # Reusable offscreen compositing buffers (zero per-frame allocation!)
        self._eye_buf = QImage(384, 384, QImage.Format.Format_ARGB32_Premultiplied)
        self._head_buf = QImage(384, 384, QImage.Format.Format_ARGB32_Premultiplied)

        # Physics springs for head, eyes, ears, hair, tail, and limbs
        self.eye_x = SpringJoint(stiffness=160.0, damping=18.0, clamp=1.0)
        self.eye_y = SpringJoint(stiffness=160.0, damping=18.0, clamp=1.0)
        self.head_rot = SpringJoint(stiffness=72.0, damping=10.5, clamp=12.0)
        self.ear_l = SpringJoint(stiffness=120.0, damping=9.0, clamp=20.0)
        self.ear_r = SpringJoint(stiffness=115.0, damping=9.0, clamp=20.0)
        self.tw_l = SpringJoint(stiffness=46.0, damping=5.4, clamp=34.0)
        self.tw_r = SpringJoint(stiffness=42.0, damping=5.2, clamp=34.0)
        self.tail = SpringJoint(stiffness=54.0, damping=6.0, clamp=36.0)
        self.arm_l = SpringJoint(stiffness=95.0, damping=10.5, clamp=28.0)
        self.arm_r = SpringJoint(stiffness=95.0, damping=10.5, clamp=28.0)
        self.leg_l = SpringJoint(stiffness=105.0, damping=11.0, clamp=24.0)
        self.leg_r = SpringJoint(stiffness=105.0, damping=11.0, clamp=24.0)
        self.body_lean = SpringJoint(stiffness=85.0, damping=12.0, clamp=5.0)

        # Lifted-by-back-clothes pendulum & soft secondary dangling springs
        self.drag_swing = SpringJoint(stiffness=42.0, damping=5.2, clamp=18.0)
        self.drag_sway = SpringJoint(stiffness=28.0, damping=4.0, clamp=16.0)
        self.drag_vy_pull = SpringJoint(stiffness=72.0, damping=8.5, clamp=1.35)
        self.drag_blend = 0.0
        self.fall_blend = 0.0
        self.drag_kick_phase = 0.0
        self._last_anim_time = 0.0

        # Smooth 2.5D transition ("front" | "walk_right" | "walk_left" | "drag_horiz")
        self.display_pose = "front"
        self.target_pose = "front"
        self.turn_progress = 1.0  # 0..1 during transition
        self.turn_swapped = True

        # Smooth walking stride & mouth envelope state
        self.walk_blend = 0.0
        self.stride_phase = 0.0
        self.leg_l_lift = 0.0
        self.leg_r_lift = 0.0
        self.walk_bob = 0.0
        self.mouth_open_amt = 0.0

        self.ear_twitch_timer = random.uniform(2.2, 5.0)
        self.excited_timer = 0.0
        self._load()

    def drag_scruff_frac(self) -> tuple[float, float]:
        """Return normalized (x, y) pinch point right at the center back cloth peak."""
        if self.drag_rig_available and "drag_pivots" in self.meta:
            sc = self.meta["drag_pivots"]["scruff"]
            return float(sc[0]), float(sc[1])
        return self.SCRUFF_X, self.SCRUFF_Y

    def _load(self) -> None:
        meta_path = resource_path("assets_chibi/rig/rig_meta.json")
        if not meta_path.exists():
            return
        try:
            with meta_path.open("r", encoding="utf-8") as f:
                self.meta = json.load(f)
            self.canvas_size = int(self.meta.get("canvas", 384))
            for name in self.LAYER_NAMES:
                p = resource_path(f"assets_chibi/rig/{name}.png")
                pm = QPixmap(str(p))
                if pm.isNull():
                    return
                self.layers[name] = pm
            self._eye_buf = QImage(
                self.canvas_size, self.canvas_size, QImage.Format.Format_ARGB32_Premultiplied
            )
            self._head_buf = QImage(
                self.canvas_size, self.canvas_size, QImage.Format.Format_ARGB32_Premultiplied
            )
            # Pre-cache subtly depth-shaded far leg for crisp 3/4 crossing occlusion (zero per-frame alloc)
            leg_img = self.layers["leg_left"].toImage().convertToFormat(
                QImage.Format.Format_ARGB32_Premultiplied
            )
            sp = QPainter(leg_img)
            sp.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceAtop)
            sp.fillRect(leg_img.rect(), QColor(36, 48, 86, 42))
            sp.end()
            self.layers["leg_left_shaded"] = QPixmap.fromImage(leg_img)
            self.available = True

            # Load mirrored scrunchie-swapped chest-fists layers (keeps scrunchie on right hand when facing right!)
            for name in self.CHEST_MIRROR_LAYER_NAMES:
                p = resource_path(f"assets_chibi/rig/{name}.png")
                if p.exists():
                    pm = QPixmap(str(p))
                    if not pm.isNull():
                        self.layers[name] = pm

            # Load optional arms-down (splayed hanging chibi hands) pose layers
            pivs = self.meta.get("pivots", {})
            if "arm_left_down" in pivs and "arm_right_down" in pivs:
                arms_down_ok = True
                for name in self.ARMS_DOWN_LAYER_NAMES:
                    p = resource_path(f"assets_chibi/rig/{name}.png")
                    pm = QPixmap(str(p))
                    if pm.isNull():
                        arms_down_ok = False
                        break
                    self.layers[name] = pm
                self.arms_down_available = arms_down_ok

            # Load 3/4 side-profile walking rig layers if present
            if "walk_pivots" in self.meta:
                walk_ok = True
                for name in self.WALK_LAYER_NAMES:
                    p = resource_path(f"assets_chibi/rig/{name}.png")
                    pm = QPixmap(str(p))
                    if pm.isNull():
                        walk_ok = False
                        break
                    self.layers[name] = pm
                self.walk_rig_available = walk_ok

            # Load hand-drawn horizontal back-up kitten-lift rig layers if present
            if "drag_pivots" in self.meta:
                drag_ok = True
                for name in self.DRAG_LAYER_NAMES:
                    p = resource_path(f"assets_chibi/rig/{name}.png")
                    pm = QPixmap(str(p))
                    if pm.isNull():
                        drag_ok = False
                        break
                    self.layers[name] = pm
                self.drag_rig_available = drag_ok
        except Exception:
            self.available = False

    def trigger_excited(self, duration: float = 2.4) -> None:
        self.excited_timer = max(self.excited_timer, duration)
        self.ear_l.impulse(-125.0)
        self.ear_r.impulse(125.0)
        self.tail.impulse(175.0)
        self.tw_l.impulse(-90.0)
        self.tw_r.impulse(90.0)
        self.arm_l.impulse(120.0)
        self.arm_r.impulse(-120.0)

    def trigger_lift_impulse(self) -> None:
        """Soft downward gravity impulse right when lifted by the back of her clothes."""
        self.drag_vy_pull.impulse(7.5)
        self.drag_sway.impulse(random.choice([-40.0, 40.0]))
        self.tw_l.impulse(-65.0)
        self.tw_r.impulse(65.0)
        self.tail.impulse(70.0)
        self.arm_l.impulse(-55.0)
        self.arm_r.impulse(55.0)
        self.ear_l.impulse(-45.0)
        self.ear_r.impulse(45.0)

    def trigger_landing_impulse(self, vx: float = 0.0) -> None:
        self.tw_l.impulse(-150.0 - vx * 0.25)
        self.tw_r.impulse(150.0 - vx * 0.25)
        self.tail.impulse(160.0)
        self.ear_l.impulse(90.0)
        self.ear_r.impulse(-90.0)
        self.arm_l.impulse(85.0)
        self.arm_r.impulse(-85.0)

    def update(
        self,
        dt: float,
        anim_time: float,
        look_x: float,
        look_y: float,
        move_vx: float,
        is_walking: bool,
        facing_right: bool,
        is_talking: bool,
        enable_eye_tracking: bool,
        enable_physics: bool,
        move_vy: float = 0.0,
        is_dragging: bool = False,
        is_falling: bool = False,
    ) -> None:
        if not self.available:
            return

        self._last_anim_time = anim_time
        if self.excited_timer > 0:
            self.excited_timer = max(0.0, self.excited_timer - dt)

        # Smoothly blend into lifted-by-back-clothes pose and falling pose
        self.drag_blend += ((1.0 if is_dragging else 0.0) - self.drag_blend) * min(1.0, dt * 10.5)
        self.fall_blend += ((1.0 if is_falling else 0.0) - self.fall_blend) * min(1.0, dt * 9.0)
        db = self.drag_blend
        fb = self.fall_blend

        # Smooth pose state machine: horizontal back-up lifted rig vs reference-style small-step front rig
        # Front artwork naturally faces slightly 3/4 left -> mirror horizontally when walking right!
        if is_dragging and self.drag_rig_available:
            desired_pose = "drag_horiz"
        elif is_walking and not is_dragging and not is_falling:
            desired_pose = "front_right" if facing_right else "front_left"
        else:
            desired_pose = self.display_pose if self.display_pose in ("front_left", "front_right") else "front_left"

        if desired_pose != self.target_pose:
            self.target_pose = desired_pose
            self.turn_progress = 0.0
            self.turn_swapped = False
            swoosh = 95.0 if desired_pose == "front_right" else -95.0
            self.tw_l.impulse(swoosh)
            self.tw_r.impulse(swoosh * 0.9)
            self.tail.impulse(-swoosh * 0.8)

        if self.turn_progress < 1.0:
            dur = 0.12 if (desired_pose == "drag_horiz" or self.display_pose == "drag_horiz") else 0.15
            self.turn_progress = min(1.0, self.turn_progress + dt / dur)
            if not self.turn_swapped and self.turn_progress >= 0.5:
                self.display_pose = self.target_pose
                self.turn_swapped = True
        else:
            self.display_pose = self.target_pose

        # Pendulum & delayed secondary sway while lifted from back center of clothes!
        # Screen coords (+deg = clockwise -> dangling limbs/hair trail LEFT when dragging RIGHT vx > 0)
        if is_dragging:
            swing_t = max(-14.5, min(14.5, move_vx * 0.020))
            sway_t = max(-14.5, min(14.5, move_vx * 0.023))
            vy_t = max(-1.1, min(1.2, -move_vy * 0.0018))
            self.drag_kick_phase += dt * 3.1
        elif is_falling:
            swing_t = max(-8.0, min(8.0, move_vx * 0.012))
            sway_t = max(-8.0, min(8.0, move_vx * 0.015))
            vy_t = -min(1.1, max(0.0, move_vy * 0.0015))
        else:
            swing_t = 0.0
            sway_t = 0.0
            vy_t = 0.0

        swing = self.drag_swing.step(swing_t if enable_physics else 0.0, dt)
        sway = self.drag_sway.step(sway_t if enable_physics else 0.0, dt)
        vyp = self.drag_vy_pull.step(vy_t if enable_physics else 0.0, dt)

        # Smooth natural open/close mouth envelope
        if is_talking:
            syllable = abs(math.sin(anim_time * 9.5)) * (0.62 + 0.38 * math.sin(anim_time * 4.1))
            target_mouth = 0.14 + 0.86 * max(0.0, min(1.0, syllable))
        elif self.excited_timer > 0.2:
            target_mouth = 0.88
        elif is_dragging and abs(move_vx) > 260.0:
            target_mouth = 0.38
        else:
            target_mouth = 0.0
        self.mouth_open_amt += (target_mouth - self.mouth_open_amt) * min(1.0, dt * 18.0)

        # Distance-coupled small-step pitter-patter cadence (matches reference keyframes!)
        target_blend = 1.0 if (is_walking and not is_dragging and not is_falling) else 0.0
        self.walk_blend += (target_blend - self.walk_blend) * min(1.0, dt * 9.0)
        if self.walk_blend > 0.02:
            speed_mag = max(48.0, abs(move_vx))
            self.stride_phase += speed_mag * dt * 0.095

        s = math.sin(self.stride_phase)
        c = math.cos(self.stride_phase)
        wb = self.walk_blend
        idle_w = max(0.0, 1.0 - db - fb)
        flip_sign = -1.0 if self.display_pose == "front_right" else 1.0

        # True 3/4 crossing walk (matches Ref 1-4):
        # s = +1 -> open stride (Ref 4: L fwd, R back); s = -1 -> full cross (Ref 2: R fwd in front, L back behind)
        # c > 0 -> L swinging forward (lifted); c < 0 -> R swinging forward (lifted, Ref 3)
        kick = math.sin(self.drag_kick_phase) * 2.2 * db
        leg_l_t = (-1.5 * db + sway * 1.1 * db + kick) + (+4.0 * fb + sway * 0.5 * fb)
        leg_r_t = (+6.0 * db + sway * 1.0 * db - kick * 0.85) + (-4.0 * fb + sway * 0.5 * fb)
        self.leg_l.step(leg_l_t if enable_physics else -1.5 * db, dt)
        self.leg_r.step(leg_r_t if enable_physics else +6.0 * db, dt)
        self.leg_l_lift = max(0.0, c) * 6.5 * wb
        self.leg_r_lift = max(0.0, -c) * 6.5 * wb
        self.walk_bob = wb * abs(c) * 4.5

        # Cute chest-tucked fists bounce gently in rhythm with crossing steps
        breath_arm = (math.sin(anim_time * 2.2) * 1.8 * (1.0 - wb) + (-5.0 * s) * wb) * idle_w
        excite_arm = (11.0 if self.excited_timer > 0.3 else 0.0) * idle_w
        drag_arm_l = (-12.5 + sway * 1.05 + math.sin(anim_time * 2.4) * 1.6) * db
        drag_arm_r = (+11.5 + sway * 1.05 - math.sin(anim_time * 2.4 + 0.6) * 1.6) * db
        fall_arm_l = (+15.0 + sway * 0.6) * fb
        fall_arm_r = (-15.0 + sway * 0.6) * fb
        self.arm_l.step((breath_arm + excite_arm + drag_arm_l + fall_arm_l) if enable_physics else -12.5 * db, dt)
        self.arm_r.step((-breath_arm - excite_arm + drag_arm_r + fall_arm_r) if enable_physics else +11.5 * db, dt)
        self.body_lean.step(wb * (1.8 * s + max(-1.4, min(1.4, move_vx * flip_sign * 0.014))), dt)

        # Eyes track cursor EVEN WHILE WALKING!
        tx = look_x if enable_eye_tracking else 0.0
        ty = look_y if enable_eye_tracking else 0.0
        if db > 0.02:
            if self.drag_rig_available:
                tx = tx * (1.0 - 0.35 * db) - (sway / 18.0) * 0.25 * db
                ty = ty * (1.0 - 0.45 * db) - vyp * 0.14 * db
            else:
                tx = tx * (1.0 - 0.55 * db) - (sway / 18.0) * 0.45 * db
                ty = ty * (1.0 - 0.65 * db) + (0.42 + vyp * 0.14) * db
        self.eye_x.step(tx, dt)
        self.eye_y.step(ty, dt)

        if not enable_physics:
            self.head_rot.step(tx * 2.5 if enable_eye_tracking else 0.0, dt)
            self.ear_l.step(-11.0 * db, dt)
            self.ear_r.step(+11.0 * db, dt)
            self.tw_l.step(-18.5 * db, dt)
            self.tw_r.step(+19.5 * db, dt)
            self.tail.step(+22.0 * db, dt)
            return

        # Natural head tilt following cursor + gentle bouncy head sway during small-step walk
        idle_head = math.sin(anim_time * 1.4) * 1.3 + wb * (s * 2.0 * flip_sign)
        idle_head += (tx * 5.2 + ty * 1.0) * (1.0 - 0.35 * wb) if enable_eye_tracking else 0.0
        drag_head = -swing * 0.42 + sway * 0.22 + math.sin(anim_time * 1.9) * 1.6
        target_head = idle_head * (1.0 - db) + drag_head * db
        prev_head = self.head_rot.value
        cur_head = self.head_rot.step(target_head, dt)
        head_vel = (cur_head - prev_head) / max(0.001, dt)

        self.ear_twitch_timer -= dt
        if self.ear_twitch_timer <= 0:
            self.ear_twitch_timer = random.uniform(2.6, 6.0)
            if random.random() < 0.5:
                self.ear_l.impulse(random.choice([-105.0, 90.0]))
            else:
                self.ear_r.impulse(random.choice([-90.0, 105.0]))

        ear_bias = -ty * 3.2 if enable_eye_tracking else 0.0
        ear_l_idle = math.sin(anim_time * 2.1) * 1.6 - ear_bias - (cur_head * flip_sign) * 0.25 + wb * (c * 2.4)
        ear_r_idle = math.sin(anim_time * 2.3 + 0.7) * 1.6 + ear_bias - (cur_head * flip_sign) * 0.25 - wb * (c * 2.4)
        ear_l_t = ear_l_idle * idle_w + (-11.0 + sway * 0.35) * db + (+5.0 + sway * 0.2) * fb
        ear_r_t = ear_r_idle * idle_w + (+11.0 + sway * 0.35) * db + (-5.0 + sway * 0.2) * fb
        self.ear_l.step(ear_l_t, dt)
        self.ear_r.step(ear_r_t, dt)

        breeze = math.sin(anim_time * 1.9) * 3.2 + wb * (c * 4.5)
        move_drag = max(-11.0, min(11.0, (-move_vx * 0.085) * flip_sign - head_vel * 0.12))
        tw_l_idle = breeze + move_drag
        tw_r_idle = math.sin(anim_time * 1.9 - 0.55) * 3.4 + wb * (-c * 4.2) + move_drag * 1.05
        tw_l_drag = -18.5 + sway * 1.25 + math.sin(anim_time * 2.1) * 1.5
        tw_r_drag = +19.5 + sway * 1.15 - math.sin(anim_time * 2.1 + 0.5) * 1.5
        tw_l_fall = +14.0 + sway * 0.7
        tw_r_fall = -14.0 + sway * 0.7
        self.tw_l.step(tw_l_idle * idle_w + tw_l_drag * db + tw_l_fall * fb, dt)
        self.tw_r.step(tw_r_idle * idle_w + tw_r_drag * db + tw_r_fall * fb, dt)

        if self.excited_timer > 0 and db < 0.2:
            tail_idle = math.sin(anim_time * 13.5) * 18.0
        elif wb > 0.15:
            tail_idle = s * 8.5 + 3.0
        else:
            tail_idle = math.sin(anim_time * 2.7) * 8.0 + math.sin(anim_time * 5.4) * 2.0
        tail_drag = +22.0 + sway * 1.15 + vyp * 4.5 + math.sin(anim_time * 2.2) * 2.0
        tail_fall = -10.0 + sway * 0.7
        self.tail.step(tail_idle * idle_w + tail_drag * db + tail_fall * fb, dt)

    def _turn_scale_x(self) -> float:
        """Smooth horizontal 2.5D turn dip (1.0 -> 0.78 -> 1.0) during turn-around."""
        if self.turn_progress >= 1.0:
            return 1.0
        return 1.0 - 0.22 * math.sin(self.turn_progress * math.pi)

    def _paint_walk_rig(self, painter: QPainter, target_rect: QRectF, is_blinking: bool, flip_left: bool) -> None:
        S = float(self.canvas_size)
        P = self.meta["walk_pivots"]
        nx, ny = P["neck"][0] * S, P["neck"][1] * S

        s = math.sin(self.stride_phase)
        c = math.cos(self.stride_phase)
        wb = max(0.35, self.walk_blend)

        # Chunky 1.7-head-tall flat-SD symmetric zero-crossing bouncy toddle gait!
        leg_f_rot = (-19.0 + 19.0 * s) * wb
        leg_b_rot = (+26.0 - 20.0 * s) * wb
        leg_f_lift = max(0.0, c) * 6.5 * wb
        leg_b_lift = max(0.0, -c) * 6.5 * wb

        # Natural opposite-phase stubby arm swing
        arm_f_rot = (-14.0 - 14.0 * s) * wb
        arm_b_rot = (+10.0 + 10.0 * s) * wb
        head_deg = s * 2.6 * wb
        tail_deg = -4.0 + self.tail.value * 0.9
        tw_l_deg = 6.0 + c * 5.0 + self.tw_l.value * 0.22
        tw_r_deg = 5.0 - c * 4.5 + self.tw_r.value * 0.22
        bob = self.walk_bob

        # Compose 3/4 head with full seamless happy blink head + smooth open/close mouth
        self._head_buf.fill(Qt.GlobalColor.transparent)
        hp = QPainter(self._head_buf)
        hp.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        hp.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        if is_blinking:
            hp.drawPixmap(0, 0, self.layers["w_blink"])
        else:
            hp.drawPixmap(0, 0, self.layers["w_head"])
        if self.mouth_open_amt < 0.20:
            hp.drawPixmap(0, 0, self.layers["w_mouth_closed"])
        else:
            mx, my = P["mouth"][0] * S, P["mouth"][1] * S
            hp.save()
            hp.translate(mx, my)
            hp.scale(1.0, self.mouth_open_amt)
            hp.translate(-mx, -my)
            hp.drawPixmap(0, 0, self.layers["w_mouth_open"])
            hp.restore()
        hp.end()

        painter.save()
        cx = target_rect.center().x()
        by = target_rect.bottom()
        turn_sx = self._turn_scale_x() * (-1.0 if flip_left else 1.0)
        painter.translate(cx, by)
        painter.scale(turn_sx, 1.0)
        painter.translate(-target_rect.width() / 2.0, -target_rect.height())
        painter.scale(target_rect.width() / S, target_rect.height() / S)

        # Cute forward toddle lean + bouncy hop
        painter.translate(S * 0.5, S - 14.0 - bob)
        painter.rotate(2.0 * wb)
        painter.translate(-S * 0.5, -(S - 14.0))

        # 1. Chunky sky-blue shark tail
        tx, ty = P["tail"][0] * S, P["tail"][1] * S
        painter.save()
        painter.translate(tx, ty)
        painter.rotate(tail_deg)
        painter.translate(-tx, -ty)
        painter.drawPixmap(0, 0, self.layers["w_tail"])
        painter.restore()

        # 2. Fluffy twintails anchored to head ties
        rad = math.radians(head_deg)
        ch, sh = math.cos(rad), math.sin(rad)
        for pkey, lkey, deg in (("twintail_l", "w_twintail_l", tw_l_deg), ("twintail_r", "w_twintail_r", tw_r_deg)):
            px, py = P[pkey][0] * S, P[pkey][1] * S
            rx = nx + (px - nx) * ch - (py - ny) * sh
            ry = ny + (px - nx) * sh + (py - ny) * ch
            painter.save()
            painter.translate(rx, ry)
            painter.rotate(deg + head_deg * 0.4)
            painter.translate(-px, -py)
            painter.drawPixmap(0, 0, self.layers[lkey])
            painter.restore()

        # 3. Back arm & anatomically aligned back leg
        ax, ay = P["arm_back"][0] * S, P["arm_back"][1] * S
        painter.save()
        painter.translate(ax, ay)
        painter.rotate(arm_b_rot)
        painter.translate(-ax, -ay)
        painter.drawPixmap(0, 0, self.layers["w_arm_back"])
        painter.restore()

        lbx, lby = P["leg_back"][0] * S, P["leg_back"][1] * S
        painter.save()
        painter.translate(lbx, lby - leg_b_lift)
        painter.rotate(leg_b_rot)
        painter.translate(-lbx, -lby)
        painter.drawPixmap(0, 0, self.layers["w_leg_back"])
        painter.restore()

        # 4. Anatomically aligned front leg
        lfx, lfy = P["leg_front"][0] * S, P["leg_front"][1] * S
        painter.save()
        painter.translate(lfx, lfy - leg_f_lift)
        painter.rotate(leg_f_rot)
        painter.translate(-lfx, -lfy)
        painter.drawPixmap(0, 0, self.layers["w_leg_front"])
        painter.restore()

        # 5. Sailor dress torso
        painter.drawPixmap(0, 0, self.layers["w_torso"])

        # 6. Front arm (with navy scrunchie!)
        afx, afy = P["arm_front"][0] * S, P["arm_front"][1] * S
        painter.save()
        painter.translate(afx, afy)
        painter.rotate(arm_f_rot)
        painter.translate(-afx, -afy)
        painter.drawPixmap(0, 0, self.layers["w_arm_front"])
        painter.restore()

        # 7. Head pivoting at neck
        painter.save()
        painter.translate(nx, ny)
        painter.rotate(head_deg)
        painter.translate(-nx, -ny)
        painter.drawImage(0, 0, self._head_buf)
        painter.restore()

        painter.restore()

    def _paint_drag_rig(self, painter: QPainter, target_rect: QRectF, is_blinking: bool) -> None:
        """Render the hand-drawn 16-layer horizontal back-up lifted rig with dangling limbs, hair, tail & live peeking eyes."""
        S = float(self.canvas_size)
        DP = self.meta["drag_pivots"]
        nx, ny = DP["neck"][0] * S, DP["neck"][1] * S

        t = self._last_anim_time
        sway = self.drag_sway.value
        swing = self.drag_swing.value
        vyp = self.drag_vy_pull.value
        kick = math.sin(self.drag_kick_phase) * 2.2
        head_deg = -swing * 0.28 + sway * 0.14 + math.sin(t * 1.8) * 1.4
        limb_sy = 1.0 + max(-0.02, min(0.04, vyp * 0.024))

        # 1. Compose live peeking eyes + head + smooth open/close mouth
        if not is_blinking:
            ir_dx = self.eye_x.value * 0.014 * S
            ir_dy = self.eye_y.value * 0.009 * S
            self._eye_buf.fill(Qt.GlobalColor.transparent)
            ep = QPainter(self._eye_buf)
            ep.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            ep.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
            ep.drawPixmap(QPointF(ir_dx, ir_dy), self.layers["d_iris_l"])
            ep.drawPixmap(QPointF(ir_dx, ir_dy), self.layers["d_iris_r"])
            ep.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
            ep.drawPixmap(0, 0, self.layers["d_eye_mask"])
            ep.end()

        self._head_buf.fill(Qt.GlobalColor.transparent)
        hp = QPainter(self._head_buf)
        hp.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        hp.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        if is_blinking:
            hp.drawPixmap(0, 0, self.layers["d_head_blink"])
        else:
            hp.drawPixmap(0, 0, self.layers["d_sclera"])
            hp.drawImage(0, 0, self._eye_buf)
            hp.drawPixmap(0, 0, self.layers["d_head_overlay"])

        if self.mouth_open_amt < 0.25:
            hp.drawPixmap(0, 0, self.layers["d_mouth_closed"])
        else:
            mx, my = DP["mouth"][0] * S, DP["mouth"][1] * S
            m_sy = max(0.35, self.mouth_open_amt)
            hp.save()
            hp.translate(mx, my)
            hp.rotate(21.0)
            hp.scale(1.0, m_sy)
            hp.rotate(-21.0)
            hp.translate(-mx, -my)
            hp.drawPixmap(0, 0, self.layers["d_mouth_open"])
            hp.restore()
        hp.end()

        def draw_part(key: str, px: float, py: float, deg: float, dx: float = 0.0, dy: float = 0.0, sy: float = 1.0) -> None:
            painter.save()
            painter.translate(px + dx, py + dy)
            painter.rotate(deg)
            if sy != 1.0:
                painter.scale(1.0, sy)
            painter.translate(-px, -py)
            painter.drawPixmap(0, 0, self.layers[key])
            painter.restore()

        # 2. Enter 384x384 space & pendulum-swing around pinched center-back cloth apex!
        painter.save()
        cx = target_rect.center().x()
        by = target_rect.bottom()
        painter.translate(cx, by)
        painter.scale(self._turn_scale_x(), 1.0)
        painter.translate(-target_rect.width() / 2.0, -target_rect.height())
        painter.scale(target_rect.width() / S, target_rect.height() / S)

        sc_x, sc_y = DP["scruff"][0] * S, DP["scruff"][1] * S
        painter.translate(sc_x, sc_y)
        painter.rotate(swing)
        if abs(vyp) > 0.01:
            painter.scale(1.0 - vyp * 0.012, 1.0 + vyp * 0.024)
        painter.translate(-sc_x, -sc_y)

        # Back-to-front articulated dangling layers:
        # 1. Sky-blue fish tail
        draw_part("d_tail", DP["tail"][0] * S, DP["tail"][1] * S, sway * 1.15 + math.sin(t * 2.4) * 2.5)
        # 2. Back leg & front leg dangling straight down
        draw_part("d_leg_back", DP["leg_back"][0] * S, DP["leg_back"][1] * S, sway * 1.10 - kick * 0.9, 0.0, vyp * 1.4, limb_sy)
        draw_part("d_leg_front", DP["leg_front"][0] * S, DP["leg_front"][1] * S, sway * 1.25 + kick, 0.0, vyp * 1.6, limb_sy)
        # 3. Back arm dangling straight down under sailor bow
        draw_part("d_arm_back", DP["arm_back"][0] * S, DP["arm_back"][1] * S, sway * 1.05 - math.sin(t * 2.5 + 0.5) * 1.8, 0.0, vyp * 1.4, limb_sy)
        # 4. Right twintail anchored to head's rotated lifebuoy hair tie!
        hrad = math.radians(head_deg)
        ch, sh = math.cos(hrad), math.sin(hrad)
        rx0, ry0 = DP["twintail_r"][0] * S, DP["twintail_r"][1] * S
        rx = nx + (rx0 - nx) * ch - (ry0 - ny) * sh
        ry = ny + (rx0 - nx) * sh + (ry0 - ny) * ch
        draw_part("d_twintail_r", rx0, ry0, sway * 1.35 + head_deg * 0.4 - math.sin(t * 2.1 + 0.6) * 1.8, rx - rx0, ry - ry0 + vyp * 1.5, limb_sy)
        # 5. Pinched horizontal back-up sailor dress torso!
        painter.drawPixmap(0, 0, self.layers["d_torso"])
        # 6. Front arm (in front of torso!)
        draw_part("d_arm_front", DP["arm_front"][0] * S, DP["arm_front"][1] * S, sway * 1.20 + math.sin(t * 2.5) * 1.8, 0.0, vyp * 1.5, limb_sy)
        # 7. Left twintail draping gently OVER the back of the sailor dress!
        lx0, ly0 = DP["twintail_l"][0] * S, DP["twintail_l"][1] * S
        lx = nx + (lx0 - nx) * ch - (ly0 - ny) * sh
        ly = ny + (lx0 - nx) * sh + (ly0 - ny) * ch
        draw_part("d_twintail_l", lx0, ly0, sway * 1.30 + head_deg * 0.4 + math.sin(t * 2.1) * 1.8, lx - lx0, ly - ly0 + vyp * 1.5, limb_sy)
        # 8. Head pivoting gently at neck (stays slightly lifted watching viewer!)
        painter.save()
        painter.translate(nx, ny + vyp * 1.2)
        painter.rotate(head_deg)
        painter.translate(-nx, -ny)
        painter.drawImage(0, 0, self._head_buf)
        painter.restore()

        painter.restore()

    def paint(
        self,
        painter: QPainter,
        target_rect: QRectF,
        is_blinking: bool,
        is_happy: bool = False,
        arm_pose: str = "chest",
    ) -> None:
        """Render horizontal lifted drag rig or Front Live2D rig (idle, walk, happy > <, chest or arms-down pose)."""
        if not self.available:
            return

        if self.drag_rig_available and self.display_pose == "drag_horiz":
            self._paint_drag_rig(
                painter=painter,
                target_rect=target_rect,
                is_blinking=is_blinking,
            )
            return

        S = float(self.canvas_size)
        P = self.meta["pivots"]
        nx, ny = P["neck"][0] * S, P["neck"][1] * S
        flip_x = -1.0 if self.display_pose == "front_right" else 1.0

        # 1. Compose clipped eye layer into reusable _eye_buf (mirror-aware so eyes always track real cursor!)
        if not is_blinking and not is_happy:
            max_sx = self.meta["eye_max_shift"][0] * S
            max_sy = self.meta["eye_max_shift"][1] * S
            ir_dx = (self.eye_x.value * flip_x) * max_sx
            ir_dy = self.eye_y.value * max_sy

            self._eye_buf.fill(Qt.GlobalColor.transparent)
            ep = QPainter(self._eye_buf)
            ep.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            ep.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
            ep.drawPixmap(QPointF(ir_dx, ir_dy), self.layers["iris_left"])
            ep.drawPixmap(QPointF(ir_dx, ir_dy), self.layers["iris_right"])
            ep.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
            ep.drawPixmap(0, 0, self.layers["eye_mask"])
            ep.end()

        # 2. Compose head group into reusable _head_buf
        self._head_buf.fill(Qt.GlobalColor.transparent)
        hp = QPainter(self._head_buf)
        hp.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        hp.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        ear_px_off = -(self.eye_x.value * flip_x) * 2.2
        for key, rot_val in (("ear_left", self.ear_l.value), ("ear_right", self.ear_r.value)):
            px, py = P[key][0] * S, P[key][1] * S
            hp.save()
            hp.translate(px + ear_px_off, py)
            hp.rotate(rot_val)
            hp.translate(-px, -py)
            hp.drawPixmap(0, 0, self.layers[key])
            hp.restore()

        if is_happy and "head_happy" in self.layers:
            hp.drawPixmap(0, 0, self.layers["head_happy"])
        elif is_blinking:
            hp.drawPixmap(0, 0, self.layers["head_blink"])
        else:
            hp.drawPixmap(0, 0, self.layers["sclera"])
            hp.drawImage(0, 0, self._eye_buf)
            hp.drawPixmap(0, 0, self.layers["head_overlay"])

        if is_happy or self.mouth_open_amt < 0.25:
            hp.drawPixmap(0, 0, self.layers["mouth_closed"])
        else:
            mx, my = P["mouth"][0] * S, P["mouth"][1] * S
            m_sy = max(0.35, self.mouth_open_amt)
            hp.save()
            hp.translate(mx, my)
            hp.scale(1.0, m_sy)
            hp.translate(-mx, -my)
            hp.drawPixmap(0, 0, self.layers["mouth_open"])
            hp.restore()
        hp.end()

        # 3. Paint Front Live2D rig with smooth 2.5D horizontal turn + reference small-step pitter-patter walk!
        painter.save()
        cx = target_rect.center().x()
        by = target_rect.bottom()
        painter.translate(cx, by)
        painter.scale(flip_x * self._turn_scale_x(), 1.0)
        painter.translate(-target_rect.width() / 2.0, -target_rect.height())
        painter.scale(target_rect.width() / S, target_rect.height() / S)

        db = self.drag_blend
        fb = self.fall_blend
        wb = self.walk_blend
        vyp = self.drag_vy_pull.value
        scruff_x, scruff_y = self.SCRUFF_X * S, self.SCRUFF_Y * S
        s_ph = math.sin(self.stride_phase)
        c_ph = math.cos(self.stride_phase)
        bob = -self.walk_bob * (1.0 - db)

        # Pendulum swing when lifted, or gentle cute sway while walking
        body_rot = self.drag_swing.value + self.body_lean.value * (1.0 - db)
        if abs(body_rot) > 0.02:
            painter.translate(scruff_x, scruff_y)
            painter.rotate(body_rot)
            painter.translate(-scruff_x, -scruff_y)

        head_drop_y = (6.0 + vyp * 2.0) * db + bob
        head_sy = 1.0 - 0.02 * db
        tail_dy = (3.5 + vyp * 1.8) * db + bob
        leg_dy = (5.0 + vyp * 2.2) * db + bob * 0.35
        arm_dy = (3.0 + vyp * 1.8) * db + bob
        limb_sy = 1.0 + 0.035 * db
        tw_sy = 1.0 + 0.03 * db

        # Back layer 1: Big blue fish tail
        tx, ty = P["tail"][0] * S, P["tail"][1] * S
        painter.save()
        painter.translate(tx, ty + tail_dy)
        painter.rotate(self.tail.value)
        painter.translate(-tx, -ty)
        painter.drawPixmap(0, 0, self.layers["tail"])
        painter.restore()

        # Back layer 2: Twintails anchored to rotated (and bounced/drooped) head life-ring ties
        head_deg = self.head_rot.value * flip_x
        rad = math.radians(head_deg)
        cos_h, sin_h = math.cos(rad), math.sin(rad)
        for key, tw_deg in (("twintail_left", self.tw_l.value), ("twintail_right", self.tw_r.value)):
            px, py = P[key][0] * S, P[key][1] * S
            dx0, dy0 = px - nx, py - ny
            rx = nx + dx0 * cos_h - dy0 * sin_h
            ry = ny + dx0 * sin_h + dy0 * cos_h + head_drop_y
            painter.save()
            painter.translate(rx, ry + 1.5 * db)
            painter.rotate(tw_deg + head_deg * 0.42)
            if db > 0.005:
                painter.scale(1.0, tw_sy)
            painter.translate(-px, -py)
            painter.drawPixmap(0, 0, self.layers[key])
            painter.restore()

        # Legs: TRUE 3/4 crossing walk (matches Ref 1-4) with ZERO clipping / Z-popping!
        # Fixed 3/4 depth order: far leg_left ALWAYS behind near leg_right.
        # Phase-locked rotation + asymmetric stride shift + ground-plane perspective + subtle back-leg shading!
        u_walk = wb * (1.0 - db) * (1.0 - fb)
        behind_amt = max(0.0, -s_ph) * u_walk
        leg_l_deg = (+14.0 * s_ph) * u_walk + self.leg_l.value
        leg_r_deg = (-14.0 * s_ph) * u_walk + self.leg_r.value
        leg_l_dx = (6.0 - 10.0 * s_ph) * u_walk
        leg_r_dx = (-6.0 + 10.0 * s_ph) * u_walk
        leg_l_lift = self.leg_l_lift * (1.0 - db)
        leg_r_lift = self.leg_r_lift * (1.0 - db)
        ll_persp_y = (1.5 * u_walk + 5.0 * behind_amt)
        lr_persp_y = -1.5 * behind_amt
        ll_scale = 1.0 - 0.045 * behind_amt

        # 1) Far leg (leg_left with lifebuoy) — ALWAYS drawn behind near leg_right
        plx, ply = P["leg_left"][0] * S, P["leg_left"][1] * S
        painter.save()
        painter.translate(plx + leg_l_dx, ply + leg_dy - leg_l_lift - ll_persp_y)
        painter.rotate(leg_l_deg)
        if db > 0.005:
            painter.scale(1.0, limb_sy)
        elif ll_scale < 0.999:
            painter.scale(ll_scale, ll_scale)
        painter.translate(-plx, -ply)
        painter.drawPixmap(0, 0, self.layers["leg_left"])
        if behind_amt > 0.02 and "leg_left_shaded" in self.layers:
            painter.setOpacity(behind_amt)
            painter.drawPixmap(0, 0, self.layers["leg_left_shaded"])
            painter.setOpacity(1.0)
        painter.restore()

        # 2) Near leg (leg_right with navy bow) — ALWAYS drawn cleanly in foreground
        prx, pry = P["leg_right"][0] * S, P["leg_right"][1] * S
        painter.save()
        painter.translate(prx + leg_r_dx, pry + leg_dy - leg_r_lift - lr_persp_y)
        painter.rotate(leg_r_deg)
        if db > 0.005:
            painter.scale(1.0, limb_sy)
        painter.translate(-prx, -pry)
        painter.drawPixmap(0, 0, self.layers["leg_right"])
        painter.restore()

        is_flipped = flip_x < 0.0
        use_arms_down = (arm_pose == "down") and self.arms_down_available
        if use_arms_down:
            idle_or_walk_w = max(0.0, 1.0 - db - fb)
            if is_happy:
                cheer_deg = 16.0 + math.sin(self._last_anim_time * 10.5) * 5.5
                al_down_deg = cheer_deg * idle_or_walk_w + self.arm_l.value * (db + fb)
                ar_down_deg = -cheer_deg * idle_or_walk_w + self.arm_r.value * (db + fb)
            else:
                breath_sway = math.sin(self._last_anim_time * 2.2) * 2.4 * (1.0 - wb)
                excite_boost = (
                    (7.5 + math.sin(self._last_anim_time * 8.5) * 2.5)
                    if (self.excited_timer > 0.25 and wb < 0.2)
                    else 0.0
                )
                al_down_deg = (
                    ((-15.0 * s_ph) * wb + breath_sway + excite_boost) * idle_or_walk_w
                    + self.arm_l.value * (db + fb)
                )
                ar_down_deg = (
                    ((+15.0 * s_ph) * wb - breath_sway - excite_boost) * idle_or_walk_w
                    + self.arm_r.value * (db + fb)
                )

            # Swap scrunchie layer when mirrored (flip_x < 0) so scrunchie ALWAYS stays on Saba's right hand!
            al_down_layer = (
                "arm_left_down_bare"
                if (is_flipped and "arm_left_down_bare" in self.layers)
                else "arm_left_down"
            )
            ar_down_layer = (
                "arm_right_down_scrunchie"
                if (is_flipped and "arm_right_down_scrunchie" in self.layers)
                else "arm_right_down"
            )

            # 1) Far hanging arm drawn behind torso_down for zero walk clipping
            alx, aly = P["arm_left_down"][0] * S, P["arm_left_down"][1] * S
            painter.save()
            painter.translate(alx, aly + arm_dy)
            painter.rotate(al_down_deg)
            if db > 0.005:
                painter.scale(1.0, limb_sy)
            painter.translate(-alx, -aly)
            painter.drawPixmap(0, 0, self.layers[al_down_layer])
            painter.restore()

            # 2) Clean arms-down sailor dress torso
            if db > 0.005:
                painter.save()
                painter.translate(scruff_x, scruff_y - 1.5 * db)
                painter.scale(1.0 - 0.042 * db, 1.0 + 0.048 * db)
                painter.translate(-scruff_x, -scruff_y)
                painter.drawPixmap(0, 0, self.layers["torso_down"])
                painter.restore()
            else:
                painter.save()
                painter.translate(0.0, bob)
                painter.drawPixmap(0, 0, self.layers["torso_down"])
                painter.restore()

            # 3) Near hanging arm drawn cleanly in front of torso_down
            arx, ary = P["arm_right_down"][0] * S, P["arm_right_down"][1] * S
            painter.save()
            painter.translate(arx, ary + arm_dy)
            painter.rotate(ar_down_deg)
            if db > 0.005:
                painter.scale(1.0, limb_sy)
            painter.translate(-arx, -ary)
            painter.drawPixmap(0, 0, self.layers[ar_down_layer])
            painter.restore()

            # 4) Right sleeveless shoulder ruffle cap over arm_right_down shoulder (zero seam!)
            if "torso_down_ruffle_r" in self.layers:
                if db > 0.005:
                    painter.save()
                    painter.translate(scruff_x, scruff_y - 1.5 * db)
                    painter.scale(1.0 - 0.042 * db, 1.0 + 0.048 * db)
                    painter.translate(-scruff_x, -scruff_y)
                    painter.drawPixmap(0, 0, self.layers["torso_down_ruffle_r"])
                    painter.restore()
                else:
                    painter.save()
                    painter.translate(0.0, bob)
                    painter.drawPixmap(0, 0, self.layers["torso_down_ruffle_r"])
                    painter.restore()
        else:
            # Torso with gentle walk bounce (or taut pinch when lifted)
            if db > 0.005:
                painter.save()
                painter.translate(scruff_x, scruff_y - 1.5 * db)
                painter.scale(1.0 - 0.042 * db, 1.0 + 0.048 * db)
                painter.translate(-scruff_x, -scruff_y)
                painter.drawPixmap(0, 0, self.layers["torso"])
                painter.restore()
            else:
                painter.save()
                painter.translate(0.0, bob)
                painter.drawPixmap(0, 0, self.layers["torso"])
                painter.restore()

            # Cute stubby flat-SD fists tucked at chest (scrunchie stays on right hand even when mirrored!)
            al_chest_layer = (
                "arm_left_bare"
                if (is_flipped and "arm_left_bare" in self.layers)
                else "arm_left"
            )
            ar_chest_layer = (
                "arm_right_scrunchie"
                if (is_flipped and "arm_right_scrunchie" in self.layers)
                else "arm_right"
            )
            for pkey, lkey, deg, ady in (
                ("arm_left", al_chest_layer, self.arm_l.value, arm_dy + c_ph * 1.4 * wb),
                ("arm_right", ar_chest_layer, self.arm_r.value, arm_dy - c_ph * 1.4 * wb),
            ):
                px, py = P[pkey][0] * S, P[pkey][1] * S
                painter.save()
                painter.translate(px, py + ady)
                painter.rotate(deg)
                if db > 0.005:
                    painter.scale(1.0, limb_sy)
                painter.translate(-px, -py)
                painter.drawPixmap(0, 0, self.layers[lkey])
                painter.restore()

        # Head bounces gently with walk rhythm and tracks cursor live!
        painter.save()
        painter.translate(nx, ny + head_drop_y)
        painter.rotate(head_deg)
        if db > 0.005:
            painter.scale(1.0, head_sy)
        painter.translate(-nx, -ny)
        painter.drawImage(0, 0, self._head_buf)
        painter.restore()

        painter.restore()


class KanikiCrabWidget(QWidget):
    """Independent transparent companion window for Saba's little red crab Kaniki."""

    def __init__(self, pet: "SabaChibiPet") -> None:
        super().__init__(None)
        self.pet = pet
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.apply_window_flags(pet.cfg.get("always_on_top", True))

        crab_path = resource_path("assets_chibi/sprites/crab.png")
        self.crab_pixmap = QPixmap(str(crab_path))
        self.crab_size = max(56, int(pet.sprite_size * 0.42))
        self.bubble_pad = 44
        self.resize(self.crab_size + 44, self.crab_size + self.bubble_pad)

        self.pos_x = 0.0
        self.pos_y = 0.0
        self.mode = "hidden"  # hidden | approach | hang | leave | follow
        self.phase = 0.0
        self.hang_timer = 0.0
        self.hop_timer = 0.0
        self.bubble_text = ""
        self.bubble_timer = 0.0
        self.greeted_saba = False
        self.hide()

    def apply_window_flags(self, on_top: bool) -> None:
        flags = (
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.NoDropShadowWindowHint
        )
        if on_top:
            flags |= Qt.WindowType.WindowStaysOnTopHint
        was_visible = self.isVisible()
        self.setWindowFlags(flags)
        if was_visible:
            self.show()

    def update_scale(self, pet_sprite_size: int) -> None:
        self.crab_size = max(56, int(pet_sprite_size * 0.42))
        self.resize(self.crab_size + 44, self.crab_size + self.bubble_pad)
        if self.isVisible():
            self._snap_to_floor()

    def _work_area(self):
        return self.pet.current_screen().availableGeometry()

    def _snap_to_floor(self) -> None:
        area = self._work_area()
        self.pos_y = float(area.bottom() - self.height() + 6)
        self.move(int(round(self.pos_x)), int(round(self.pos_y)))

    def summon(self, persistent: bool = False) -> None:
        area = self._work_area()
        saba_cx = self.pet.x() + self.pet.width() / 2.0
        spawn_left = saba_cx > area.center().x()
        if spawn_left:
            self.pos_x = float(max(area.left() - self.width() // 2, saba_cx - 320))
        else:
            self.pos_x = float(min(area.right() - self.width() // 2, saba_cx + 240))
        self._snap_to_floor()
        self.mode = "follow" if persistent else "approach"
        self.greeted_saba = False
        self.hang_timer = 5.5
        self.bubble_text = "🦀 🐚"
        self.bubble_timer = 2.0
        self.show()
        self.raise_()

    def dismiss(self) -> None:
        self.mode = "hidden"
        self.hide()

    def tick(self, dt: float) -> None:
        if self.mode == "hidden" or not self.isVisible():
            return

        self.phase += dt
        if self.bubble_timer > 0:
            self.bubble_timer = max(0.0, self.bubble_timer - dt)
            if self.bubble_timer <= 0:
                self.bubble_text = ""
        if self.hop_timer > 0:
            self.hop_timer = max(0.0, self.hop_timer - dt)

        area = self._work_area()
        self.pos_y = float(area.bottom() - self.height() + 6)

        saba_cx = self.pet.x() + self.pet.width() / 2.0
        side_offset = self.pet.sprite_size * 0.56
        target_x = (
            saba_cx - side_offset - self.width() / 2.0
            if saba_cx > area.center().x()
            else saba_cx + side_offset - self.width() / 2.0
        )
        target_x = max(float(area.left()), min(float(area.right() - self.width()), target_x))

        speed = 135.0
        if self.mode in ("approach", "follow"):
            dx = target_x - self.pos_x
            if abs(dx) > 10.0:
                self.pos_x += math.copysign(min(abs(dx), speed * dt), dx)
            else:
                if not self.greeted_saba:
                    self.greeted_saba = True
                    self.hop_timer = 0.8
                    self.bubble_text = "🦀🐚!"
                    self.bubble_timer = 2.6
                    self.pet.on_crab_arrived()
                if self.mode == "approach":
                    self.mode = "hang"
                    self.hang_timer = 5.0
        elif self.mode == "hang":
            self.hang_timer -= dt
            if self.hang_timer <= 0:
                self.mode = "leave"
                self.bubble_text = "🦀👋"
                self.bubble_timer = 1.5
        elif self.mode == "leave":
            go_left = self.pos_x < area.center().x()
            self.pos_x += (-160.0 if go_left else 160.0) * dt
            if self.pos_x < area.left() - self.width() or self.pos_x > area.right() + 20:
                self.dismiss()
                return

        self.move(int(round(self.pos_x)), int(round(self.pos_y)))
        self.update()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.hop_timer = 0.7
            self.bubble_text = "🦀 *click clack*"
            self.bubble_timer = 2.0
            self.pet.spawn_particles("♥", count=3)
            self.pet.rig.trigger_excited(1.6)
            self.update()
        elif event.button() == Qt.MouseButton.RightButton:
            self.pet.show_context_menu(QCursor.pos())

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        moving = self.mode in ("approach", "leave") or (
            self.mode == "follow"
            and abs(
                (self.pet.x() + self.pet.width() / 2.0)
                - (self.pos_x + self.width() / 2.0)
            )
            > self.pet.sprite_size * 0.65
        )
        wobble = math.sin(self.phase * 14.0) * 7.5 if moving else math.sin(self.phase * 3.0) * 2.0
        hop = math.sin((self.hop_timer / 0.7) * math.pi) * 14.0 if self.hop_timer > 0 else 0.0
        if moving:
            hop += abs(math.sin(self.phase * 12.0)) * 4.0

        cx = self.width() / 2.0
        cy = self.height() - self.crab_size / 2.0 - 4.0 - hop

        painter.save()
        painter.translate(cx, cy)
        painter.rotate(wobble)
        target = QRectF(
            -self.crab_size / 2.0,
            -self.crab_size / 2.0,
            self.crab_size,
            self.crab_size,
        )
        painter.drawPixmap(target, self.crab_pixmap, QRectF(self.crab_pixmap.rect()))
        painter.restore()

        if self.bubble_text:
            font = QFont("Microsoft YaHei UI", 9, QFont.Weight.DemiBold)
            painter.setFont(font)
            fm = QFontMetrics(font)
            tw = fm.horizontalAdvance(self.bubble_text) + 14
            th = fm.height() + 8
            bx = max(2.0, min(self.width() - tw - 2.0, (self.width() - tw) / 2.0))
            by = max(2.0, cy - self.crab_size / 2.0 - th - 4.0)
            rect = QRectF(bx, by, tw, th)
            painter.setBrush(QColor(255, 255, 255, 238))
            painter.setPen(QPen(QColor("#D94A4A"), 1.6))
            painter.drawRoundedRect(rect, 9, 9)
            painter.setPen(QColor("#243656"))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, self.bubble_text)

        painter.end()


class SabaDesktopPet(QWidget):
    """Main transparent Windows desktop pet widget for Q-version Sameko Saba (v2.0 Live2D)."""

    def __init__(self) -> None:
        super().__init__(None)
        self.cfg = load_config()
        self.sprite_size = int(self.cfg.get("sprite_size", SIZE_PRESETS["normal"]))
        self.quote_mode = str(self.cfg.get("quote_mode", "zh_en"))
        self.behavior_mode = str(self.cfg.get("behavior_mode", "auto"))
        self.eye_tracking = bool(self.cfg.get("eye_tracking", True))
        self.live_physics = bool(self.cfg.get("live_physics", True))
        raw_pose = str(self.cfg.get("arm_pose", "chest"))
        self.arm_pose = raw_pose if raw_pose in ("chest", "down") else "chest"

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.setWindowTitle(APP_NAME)
        self.apply_window_flags(bool(self.cfg.get("always_on_top", True)))

        icon_file = resource_path("assets_chibi/saba_chibi_icon.png")
        self.app_icon = QIcon(str(icon_file)) if icon_file.exists() else QIcon()
        if not self.app_icon.isNull():
            self.setWindowIcon(self.app_icon)

        # Pre-load Live2D rig + action pose sprites
        self.rig = Live2DRig()
        self.sprites: Dict[str, QPixmap] = {}
        self.sprites_flipped: Dict[str, QPixmap] = {}
        self._load_sprites()

        # Reusable non-blocking context menu (menu.popup never stalls the 60FPS loop!)
        self._context_menu = QMenu(self)

        # Layout padding for speech bubble + particles + dangling margin
        self.top_pad = 86
        self.side_pad = 58
        self.bottom_pad = 18
        self._update_window_dimensions()

        # Animation & state machine variables
        self.state = "idle"  # idle | walk | happy | drag | fall | sit | sleep
        self.facing_right = True
        self.anim_time = 0.0
        self.state_timer = 5.0
        self.walk_frame = 0
        self.walk_frame_timer = 0.0
        self.blink_countdown = random.uniform(2.5, 4.8)
        self.blink_active_timer = 0.0
        self.landing_bounce = 0.0
        self.sleep_zzz_timer = 0.0
        self.idle_quote_timer = random.uniform(12.0, 24.0)
        self.crab_auto_timer = random.uniform(50.0, 100.0)

        # Physics / dragging variables
        self.pos_x = 0.0
        self.pos_y = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.dragging = False
        self.drag_moved = False
        self.press_global = QPoint()
        self.drag_offset = QPoint()
        self.drag_offset_f = QPointF()
        self.last_drag_x = 0.0
        self.last_drag_y = 0.0
        self.swing_angle = 0.0
        self.swing_vel = 0.0

        # Speech bubble & floating particles
        self.bubble_text = ""
        self.bubble_timer = 0.0
        self.particles: List[Particle] = []

        # Pomodoro / Lighthouse reminder timer
        self.reminder_timer = QTimer(self)
        self.reminder_timer.setSingleShot(True)
        self.reminder_timer.timeout.connect(self._on_reminder_finished)
        self.reminder_end_ts: Optional[float] = None

        self.reset_to_taskbar()

        # Companion Kaniki crab
        self.crab = KanikiCrabWidget(self)
        if self.cfg.get("crab_persistent", False):
            QTimer.singleShot(900, lambda: self.crab.summon(persistent=True))

        self._setup_tray()
        QTimer.singleShot(450, lambda: self.say_category("greet", 4.2))

        self.last_tick = time.perf_counter()
        self.loop_timer = QTimer(self)
        self.loop_timer.timeout.connect(self._tick)
        self.loop_timer.start(16)

    def _load_sprites(self) -> None:
        names = ["idle", "blink", "walk_1", "walk_2", "happy", "drag", "sit", "sleep"]
        for name in names:
            path = resource_path(f"assets_chibi/sprites/{name}.png")
            pm = QPixmap(str(path))
            if pm.isNull():
                raise FileNotFoundError(f"Sprite missing or unreadable: {path}")
            self.sprites[name] = pm
            self.sprites_flipped[name] = pm.transformed(QTransform().scale(-1, 1))

    def apply_window_flags(self, on_top: bool) -> None:
        flags = (
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.NoDropShadowWindowHint
        )
        if on_top:
            flags |= Qt.WindowType.WindowStaysOnTopHint
        was_visible = self.isVisible()
        self.setWindowFlags(flags)
        if was_visible:
            self.show()

    def _update_window_dimensions(self) -> None:
        win_w = max(290, self.sprite_size + self.side_pad * 2)
        win_h = self.sprite_size + self.top_pad + self.bottom_pad
        self.resize(win_w, win_h)

    def current_screen(self):
        center = QPoint(int(self.x() + self.width() / 2), int(self.y() + self.height() / 2))
        scr = QGuiApplication.screenAt(center)
        return scr or QGuiApplication.primaryScreen()

    def floor_y(self) -> float:
        area = self.current_screen().availableGeometry()
        foot_margin = self.sprite_size * (14.0 / 384.0)
        return float(area.bottom() - self.height() + self.bottom_pad + foot_margin)

    def reset_to_taskbar(self) -> None:
        area = self.current_screen().availableGeometry()
        self.pos_x = float(area.right() - self.width() - 80)
        self.pos_y = self.floor_y()
        self.vx = 0.0
        self.vy = 0.0
        self.state = "idle"
        self.state_timer = 4.5
        self.move(int(round(self.pos_x)), int(round(self.pos_y)))

    def set_sprite_size(self, new_size: int) -> None:
        new_size = max(110, min(280, int(new_size)))
        if new_size == self.sprite_size:
            return
        old_cx = self.pos_x + self.width() / 2.0
        self.sprite_size = new_size
        self.cfg["sprite_size"] = new_size
        save_config(self.cfg)
        self._update_window_dimensions()
        area = self.current_screen().availableGeometry()
        self.pos_x = max(
            float(area.left() - self.side_pad),
            min(float(area.right() - self.width() + self.side_pad), old_cx - self.width() / 2.0),
        )
        if self.state not in ("drag", "fall"):
            self.pos_y = self.floor_y()
        self.move(int(round(self.pos_x)), int(round(self.pos_y)))
        self.crab.update_scale(new_size)
        self.update()

    def say(self, text: str, duration: float = 3.6) -> None:
        if self.quote_mode == "off":
            return
        self.bubble_text = text
        self.bubble_timer = duration
        self.update()

    def say_category(self, category: str, duration: float = 3.6) -> None:
        if self.quote_mode == "off":
            return
        bank = QUOTES.get(self.quote_mode, QUOTES["zh_en"])
        lines = bank.get(category)
        if lines:
            self.say(random.choice(lines), duration)

    def spawn_particles(self, symbol: str = "♥", count: int = 5) -> None:
        palette = {
            "♥": QColor("#FF6B8B"),
            "✨": QColor("#F6C744"),
            "🐟": QColor("#3AB4E6"),
            "Zzz": QColor("#6BA8DE"),
            "♪": QColor("#4A90D9"),
        }
        base_col = palette.get(symbol, QColor("#3AB4E6"))
        cx = self.width() / 2.0
        cy = self.top_pad + self.sprite_size * 0.25
        for _ in range(count):
            self.particles.append(
                Particle(
                    x=cx + random.uniform(-self.sprite_size * 0.28, self.sprite_size * 0.28),
                    y=cy + random.uniform(-12, 18),
                    vx=random.uniform(-24, 24),
                    vy=random.uniform(-55, -28),
                    text=symbol,
                    color=QColor(base_col),
                    size=random.randint(12, 17),
                    life=0.0,
                    max_life=random.uniform(1.0, 1.65),
                )
            )

    def pat_head(self) -> None:
        was_sleeping = self.state == "sleep"
        self.state = "happy"
        self.state_timer = 1.25
        self.landing_bounce = 0.28
        self.rig.trigger_excited(2.6)
        self.spawn_particles(random.choice(["♥", "✨", "🐟"]), count=6)
        self.say_category("wake" if was_sleeping else "happy", 3.4)
        self.update()

    def on_crab_arrived(self) -> None:
        if self.state not in ("drag", "fall"):
            self.state = "happy"
            self.state_timer = 1.6
            self.rig.trigger_excited(3.2)
            self.spawn_particles("♥", count=5)
            self.spawn_particles("✨", count=3)
            self.say_category("crab_greet", 4.2)

    def start_reminder(self, minutes: int) -> None:
        self.reminder_timer.start(minutes * 60 * 1000)
        self.reminder_end_ts = time.time() + minutes * 60
        if self.quote_mode == "en":
            self.say(f"⏰ Lighthouse timer set for {minutes} min! yoho!", 3.6)
        else:
            self.say(f"⏰ 已开启 {minutes} 分钟灯塔守望提醒！加油哦~ 🐟", 3.8)

    def cancel_reminder(self) -> None:
        self.reminder_timer.stop()
        self.reminder_end_ts = None
        self.say("⏰ 已取消提醒~" if self.quote_mode != "en" else "⏰ Timer canceled!", 2.5)

    def _on_reminder_finished(self) -> None:
        self.reminder_end_ts = None
        self.state = "happy"
        self.state_timer = 2.6
        self.rig.trigger_excited(4.0)
        self.spawn_particles("✨", count=8)
        self.spawn_particles("🐟", count=4)
        self.say_category("timer_done", 7.0)
        if hasattr(self, "tray") and self.tray.isVisible():
            self.tray.showMessage(
                "Sameko Saba 灯塔提醒 🐟",
                "yoho! 专注时间到啦，记得起来喝水休息一下哦~",
                self.app_icon,
                5000,
            )

    def _choose_next_auto_state(self) -> None:
        if self.behavior_mode == "stay":
            self.state = "idle"
            self.state_timer = 5.0
            return
        if self.behavior_mode == "sit":
            self.state = "sit"
            self.state_timer = 8.0
            return
        if self.behavior_mode == "sleep":
            self.state = "sleep"
            self.state_timer = 10.0
            return

        roll = random.random()
        if roll < 0.36:
            self.state = "walk"
            area = self.current_screen().availableGeometry()
            margin = 120
            if self.pos_x < area.left() + margin:
                self.facing_right = True
            elif self.pos_x > area.right() - self.width() - margin:
                self.facing_right = False
            else:
                self.facing_right = random.choice([True, False])
            self.state_timer = random.uniform(2.6, 5.5)
        elif roll < 0.74:
            # Favor Live2D interactive idle so user enjoys eye tracking & tail physics!
            self.state = "idle"
            self.state_timer = random.uniform(4.5, 8.5)
        elif roll < 0.90:
            self.state = "sit"
            self.state_timer = random.uniform(5.5, 9.5)
            if random.random() < 0.45:
                self.say_category("sit", 3.6)
        else:
            self.state = "sleep"
            self.state_timer = random.uniform(8.5, 14.0)
            if random.random() < 0.5:
                self.say_category("sleep", 3.8)

    def _compute_cursor_look(self) -> tuple[float, float]:
        """Compute smooth normalized look vector [-1..1] from Saba's eyes to global mouse cursor."""
        cursor = QCursor.pos()
        eye_frac = self.rig.meta.get("pivots", {}).get("eye_center", [0.5, 0.39])
        eye_gx = self.pos_x + (self.width() - self.sprite_size) / 2.0 + eye_frac[0] * self.sprite_size
        eye_gy = self.pos_y + self.top_pad + eye_frac[1] * self.sprite_size
        dx = float(cursor.x()) - eye_gx
        dy = float(cursor.y()) - eye_gy
        # Smooth saturation across desktop distance
        lx = math.tanh(dx / 320.0)
        ly = math.tanh(dy / 260.0)
        return lx, ly

    def _tick(self) -> None:
        now = time.perf_counter()
        dt = min(0.05, max(0.001, now - self.last_tick))
        self.last_tick = now
        self.anim_time += dt

        if self.bubble_timer > 0:
            self.bubble_timer = max(0.0, self.bubble_timer - dt)
            if self.bubble_timer <= 0:
                self.bubble_text = ""

        if self.landing_bounce > 0:
            self.landing_bounce = max(0.0, self.landing_bounce - dt * 1.4)

        alive: List[Particle] = []
        for p in self.particles:
            p.life += dt
            if p.life < p.max_life:
                p.x += p.vx * dt
                p.y += p.vy * dt
                p.vy += 12.0 * dt
                alive.append(p)
        self.particles = alive

        if self.state in ("idle", "walk", "drag"):
            if self.blink_active_timer > 0:
                self.blink_active_timer -= dt
            else:
                self.blink_countdown -= dt
                if self.blink_countdown <= 0:
                    self.blink_active_timer = 0.145
                    self.blink_countdown = random.uniform(2.6, 5.4)
        else:
            self.blink_active_timer = 0.0

        if self.state in ("idle", "walk") and not self.bubble_text:
            self.idle_quote_timer -= dt
            if self.idle_quote_timer <= 0:
                self.idle_quote_timer = random.uniform(16.0, 32.0)
                self.say_category("idle", 3.6)

        if self.behavior_mode == "auto" and not self.cfg.get("crab_persistent", False):
            self.crab_auto_timer -= dt
            if self.crab_auto_timer <= 0:
                self.crab_auto_timer = random.uniform(70.0, 140.0)
                if self.crab.mode == "hidden" and self.state not in ("drag", "fall", "sleep"):
                    self.crab.summon(persistent=False)

        area = self.current_screen().availableGeometry()
        fy = self.floor_y()
        min_x = float(area.left() - self.side_pad + 12)
        max_x = float(area.right() - self.width() + self.side_pad - 12)
        prev_x = self.pos_x
        move_vx = 0.0
        move_vy = 0.0

        if self.state == "drag":
            # Smoothly ease grab anchor right onto the exact pinched cloth peak on her back!
            sc_fx, sc_fy = self.rig.drag_scruff_frac()
            scruff_ox = self.width() / 2.0 + (sc_fx - 0.5) * self.sprite_size
            scruff_oy = self.top_pad + sc_fy * self.sprite_size
            ease = min(1.0, dt * 15.0)
            self.drag_offset_f.setX(self.drag_offset_f.x() + (scruff_ox - self.drag_offset_f.x()) * ease)
            self.drag_offset_f.setY(self.drag_offset_f.y() + (scruff_oy - self.drag_offset_f.y()) * ease)

            gcur = QCursor.pos()
            cur_x, cur_y = float(gcur.x()), float(gcur.y())
            raw_vx = max(-900.0, min(900.0, (cur_x - self.last_drag_x) / dt))
            raw_vy = max(-900.0, min(900.0, (cur_y - self.last_drag_y) / dt))
            self.last_drag_x = cur_x
            self.last_drag_y = cur_y
            vel_alpha = min(1.0, dt * 18.0)
            self.vx += (raw_vx - self.vx) * vel_alpha
            self.vy += (raw_vy - self.vy) * vel_alpha

            self.pos_x = cur_x - self.drag_offset_f.x()
            self.pos_y = cur_y - self.drag_offset_f.y()
            self.move(int(round(self.pos_x)), int(round(self.pos_y)))

            move_vx = self.vx
            move_vy = self.vy

            # Fallback pendulum swing (positive vx -> clockwise -> bottom trails left)
            target_angle = max(-18.0, min(18.0, self.vx * 0.024))
            spring_acc = (target_angle - self.swing_angle) * 48.0 - self.swing_vel * 7.5
            self.swing_vel += spring_acc * dt
            self.swing_angle += self.swing_vel * dt

        elif self.state == "fall":
            self.vy += 1750.0 * dt
            self.pos_x += self.vx * dt
            self.pos_y += self.vy * dt
            self.vx *= max(0.0, 1.0 - dt * 2.2)
            self.swing_angle *= max(0.0, 1.0 - dt * 8.0)
            move_vx = self.vx
            move_vy = self.vy

            if self.pos_x < min_x:
                self.pos_x = min_x
                self.vx = abs(self.vx) * 0.45
            elif self.pos_x > max_x:
                self.pos_x = max_x
                self.vx = -abs(self.vx) * 0.45

            if self.pos_y >= fy:
                self.pos_y = fy
                impact_vx = self.vx
                self.vy = 0.0
                self.vx = 0.0
                self.swing_angle = 0.0
                self.landing_bounce = 0.36
                self.rig.trigger_landing_impulse(impact_vx)
                self.state = "idle"
                self.state_timer = 3.2
                self.spawn_particles("✨", count=3)

            self.move(int(round(self.pos_x)), int(round(self.pos_y)))

        else:
            self.swing_angle *= max(0.0, 1.0 - dt * 12.0)
            if abs(self.pos_y - fy) > 1.0:
                self.pos_y += (fy - self.pos_y) * min(1.0, dt * 14.0)

            if self.behavior_mode == "follow" and self.state != "happy":
                cursor_x = float(QCursor.pos().x())
                center_x = self.pos_x + self.width() / 2.0
                dx = cursor_x - center_x
                if abs(dx) > 48.0:
                    self.state = "walk"
                    self.facing_right = dx > 0
                    speed = min(155.0, 72.0 + abs(dx) * 0.28)
                    self.pos_x += math.copysign(speed * dt, dx)
                    self.pos_x = max(min_x, min(max_x, self.pos_x))
                else:
                    if self.state != "idle":
                        self.state = "idle"
                        self.state_timer = 3.0
            else:
                if self.state == "walk":
                    speed = 74.0
                    self.pos_x += (speed if self.facing_right else -speed) * dt
                    if self.pos_x <= min_x:
                        self.pos_x = min_x
                        self.facing_right = True
                    elif self.pos_x >= max_x:
                        self.pos_x = max_x
                        self.facing_right = False

                elif self.state == "sleep":
                    self.sleep_zzz_timer -= dt
                    if self.sleep_zzz_timer <= 0:
                        self.sleep_zzz_timer = 1.25
                        self.spawn_particles("Zzz", count=1)

                self.state_timer -= dt
                if self.state_timer <= 0:
                    self._choose_next_auto_state()

            move_vx = (self.pos_x - prev_x) / dt
            self.move(int(round(self.pos_x)), int(round(self.pos_y)))

        # Step full-body Live2D skeletal rig & physics smoothly every frame!
        lx, ly = self._compute_cursor_look()
        self.rig.update(
            dt=dt,
            anim_time=self.anim_time,
            look_x=lx,
            look_y=ly,
            move_vx=move_vx,
            is_walking=(self.state == "walk"),
            facing_right=self.facing_right,
            is_talking=(bool(self.bubble_text) and self.bubble_timer > 0.25),
            enable_eye_tracking=self.eye_tracking,
            enable_physics=self.live_physics,
            move_vy=move_vy,
            is_dragging=(self.state == "drag"),
            is_falling=(self.state == "fall"),
        )

        self.crab.tick(dt)
        self.update()

    def _current_pixmap(self) -> QPixmap:
        if self.state in ("drag", "fall"):
            return self.sprites["drag"]
        if self.state == "happy":
            return self.sprites["happy"]
        if self.state == "sit":
            return self.sprites["sit"]
        if self.state == "sleep":
            return self.sprites["sleep"]
        if self.state == "walk":
            key = "walk_1" if self.walk_frame == 0 else "walk_2"
            return self.sprites[key] if self.facing_right else self.sprites_flipped[key]
        if self.blink_active_timer > 0:
            return self.sprites["blink"]
        return self.sprites["idle"]

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        use_rig = (
            self.state in ("idle", "walk", "drag", "fall", "happy")
            and self.rig.available
            and (self.eye_tracking or self.live_physics or self.arm_pose == "down")
        )

        sx = 1.0
        sy = 1.0
        dy = 0.0
        rot = 0.0 if use_rig else self.swing_angle

        if self.state == "idle" or (self.state == "walk" and use_rig):
            breath = math.sin(self.anim_time * 2.6)
            sy = 1.0 + breath * 0.013
            sx = 1.0 - breath * 0.008
        elif self.state == "drag" and use_rig:
            breath = math.sin(self.anim_time * 2.4)
            sy = 1.0 + breath * 0.007
            sx = 1.0 - breath * 0.005
        elif self.state == "walk":
            step_wave = abs(math.sin(self.anim_time * 9.2))
            dy = -step_wave * 6.5
            rot = (2.4 if self.facing_right else -2.4) * math.sin(self.anim_time * 9.2)
            sy = 1.0 + step_wave * 0.022
            sx = 1.0 - step_wave * 0.016
        elif self.state == "happy":
            jump = abs(math.sin(self.anim_time * 10.5))
            dy = -jump * 14.0
            sy = 1.0 + jump * 0.045
            sx = 1.0 - jump * 0.032
        elif self.state == "sit":
            breath = math.sin(self.anim_time * 2.3)
            sy = 1.0 + breath * 0.012
            sx = 1.0 - breath * 0.008
        elif self.state == "sleep":
            breath = math.sin(self.anim_time * 1.55)
            sy = 1.0 + breath * 0.020
            sx = 1.0 - breath * 0.012

        if self.landing_bounce > 0:
            b = math.sin(self.landing_bounce * math.pi * 5.0) * self.landing_bounce
            sx *= 1.0 + b * 0.30
            sy *= 1.0 - b * 0.26

        cx = self.width() / 2.0
        foot_y = self.top_pad + self.sprite_size
        collar_y = self.top_pad + self.sprite_size * 0.24

        painter.save()
        if self.state == "drag" and not use_rig:
            painter.translate(cx, collar_y)
            painter.rotate(rot)
            painter.scale(sx, sy)
            target = QRectF(
                -self.sprite_size / 2.0,
                -self.sprite_size * 0.24,
                self.sprite_size,
                self.sprite_size,
            )
            pm = self._current_pixmap()
            painter.drawPixmap(target, pm, QRectF(pm.rect()))
        else:
            painter.translate(cx, foot_y + dy)
            painter.rotate(rot)
            painter.scale(sx, sy)
            target = QRectF(
                -self.sprite_size / 2.0,
                -self.sprite_size,
                self.sprite_size,
                self.sprite_size,
            )
            if use_rig:
                self.rig.paint(
                    painter=painter,
                    target_rect=target,
                    is_blinking=(self.blink_active_timer > 0),
                    is_happy=(self.state == "happy"),
                    arm_pose=self.arm_pose,
                )
            else:
                pm = self._current_pixmap()
                painter.drawPixmap(target, pm, QRectF(pm.rect()))
        painter.restore()

        # Floating particles
        for p in self.particles:
            alpha = max(0.0, 1.0 - (p.life / p.max_life))
            col = QColor(p.color)
            col.setAlpha(int(alpha * 255))
            p_font = QFont("Segoe UI Emoji", p.size, QFont.Weight.Bold)
            painter.setFont(p_font)
            painter.setPen(col)
            painter.drawText(QPointF(p.x, p.y), p.text)

        if self.bubble_text:
            self._draw_speech_bubble(painter, self.bubble_text)

        painter.end()

    def _draw_speech_bubble(self, painter: QPainter, text: str) -> None:
        font = QFont("Microsoft YaHei UI", 10, QFont.Weight.DemiBold)
        painter.setFont(font)
        fm = QFontMetrics(font)

        max_w = self.width() - 24
        text_rect = fm.boundingRect(
            0,
            0,
            max_w - 22,
            64,
            Qt.TextFlag.TextWordWrap | Qt.AlignmentFlag.AlignCenter,
            text,
        )
        bw = min(max_w, max(64, text_rect.width() + 24))
        bh = max(30, text_rect.height() + 14)

        bx = (self.width() - bw) / 2.0
        by = max(4.0, self.top_pad - bh - 12.0)

        alpha_ratio = min(1.0, self.bubble_timer / 0.45) if self.bubble_timer < 0.45 else 1.0
        alpha = int(244 * alpha_ratio)

        shadow_rect = QRectF(bx + 2, by + 3, bw, bh)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(24, 44, 78, int(42 * alpha_ratio)))
        painter.drawRoundedRect(shadow_rect, 13, 13)

        path = QPainterPath()
        rect = QRectF(bx, by, bw, bh)
        path.addRoundedRect(rect, 13, 13)

        tail_x = self.width() / 2.0
        tail = QPainterPath()
        tail.moveTo(tail_x - 7, by + bh - 1)
        tail.lineTo(tail_x, by + bh + 8)
        tail.lineTo(tail_x + 7, by + bh - 1)
        tail.closeSubpath()
        path = path.united(tail)

        painter.setBrush(QColor(255, 255, 255, alpha))
        painter.setPen(QPen(QColor(45, 74, 124, int(235 * alpha_ratio)), 2.0))
        painter.drawPath(path)

        painter.setPen(QColor(29, 51, 88, int(255 * alpha_ratio)))
        painter.drawText(
            rect.adjusted(10, 4, -10, -4),
            Qt.TextFlag.TextWordWrap | Qt.AlignmentFlag.AlignCenter,
            text,
        )

    # --- Mouse Interactions ---

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.drag_moved = False
            self.press_global = event.globalPosition().toPoint()
            self.drag_offset = self.press_global - self.frameGeometry().topLeft()
            self.drag_offset_f = QPointF(self.drag_offset)
            self.last_drag_x = float(self.press_global.x())
            self.last_drag_y = float(self.press_global.y())
        elif event.button() == Qt.MouseButton.RightButton:
            self.show_context_menu(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event) -> None:
        if not self.dragging:
            return
        gpos = event.globalPosition().toPoint()
        if not self.drag_moved and (gpos - self.press_global).manhattanLength() > 7:
            self.drag_moved = True
            self.state = "drag"
            self.last_drag_x = float(gpos.x())
            self.last_drag_y = float(gpos.y())
            self.vx = 0.0
            self.vy = 0.0
            self.rig.trigger_lift_impulse()
            self.say_category("drag", 3.0)

        if self.drag_moved:
            self.pos_x = float(gpos.x()) - self.drag_offset_f.x()
            self.pos_y = float(gpos.y()) - self.drag_offset_f.y()
            self.move(int(round(self.pos_x)), int(round(self.pos_y)))
            self.update()

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self.dragging:
            self.dragging = False
            if self.drag_moved:
                fy = self.floor_y()
                if self.pos_y < fy - 8:
                    self.state = "fall"
                    self.vy = max(-180.0, min(180.0, self.vy * 0.25))
                    self.vx = max(-380.0, min(380.0, self.vx * 0.45))
                else:
                    self.pos_y = fy
                    self.state = "idle"
                    self.state_timer = 3.5
                    self.landing_bounce = 0.25
                    self.rig.trigger_landing_impulse(self.vx * 0.2)
            else:
                self.pat_head()

    def mouseDoubleClickEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            if self.crab.mode == "hidden":
                self.crab.summon(persistent=bool(self.cfg.get("crab_persistent", False)))
            else:
                self.pat_head()

    def wheelEvent(self, event) -> None:
        delta = event.angleDelta().y()
        if delta > 0:
            self.set_sprite_size(self.sprite_size + 12)
        elif delta < 0:
            self.set_sprite_size(self.sprite_size - 12)

    # --- Non-Blocking Context Menu & System Tray ---

    def _populate_menu(self, menu: QMenu) -> None:
        menu.clear()
        menu.setStyleSheet(
            """
            QMenu {
                background-color: #FFFFFF;
                color: #1E3256;
                border: 2px solid #2D4A7C;
                border-radius: 10px;
                padding: 6px;
                font-family: "Microsoft YaHei UI", "Segoe UI";
                font-size: 13px;
            }
            QMenu::item {
                padding: 6px 20px 6px 14px;
                border-radius: 6px;
            }
            QMenu::item:selected {
                background-color: #E3F4FD;
                color: #16325C;
            }
            QMenu::separator {
                height: 1px;
                background: #D9E6F4;
                margin: 4px 8px;
            }
            """
        )

        act_pat = QAction("💙 摸摸头 (yoho!)", menu)
        act_pat.triggered.connect(self.pat_head)
        menu.addAction(act_pat)

        act_crab = QAction("🦀 召唤小红螃蟹 Kaniki 送贝壳", menu)
        act_crab.triggered.connect(lambda: self.crab.summon(persistent=False))
        menu.addAction(act_crab)

        act_crab_keep = QAction("🦀 常驻小红螃蟹陪伴", menu)
        act_crab_keep.setCheckable(True)
        act_crab_keep.setChecked(bool(self.cfg.get("crab_persistent", False)))
        act_crab_keep.toggled.connect(self._toggle_crab_persistent)
        menu.addAction(act_crab_keep)

        menu.addSeparator()

        # Live2D interactive toggles
        act_eye = QAction("👀 眼神实时追着鼠标看", menu)
        act_eye.setCheckable(True)
        act_eye.setChecked(self.eye_tracking)
        act_eye.toggled.connect(self._toggle_eye_tracking)
        menu.addAction(act_eye)

        act_phys = QAction("✨ 双马尾/鱼尾/耳朵实时物理", menu)
        act_phys.setCheckable(True)
        act_phys.setChecked(self.live_physics)
        act_phys.toggled.connect(self._toggle_live_physics)
        menu.addAction(act_phys)

        menu.addSeparator()

        # Arm / standing pose switcher (synced across idle, walking, happy, and falling!)
        pose_menu = menu.addMenu("🙌 站姿与手势切换")
        pose_group = QActionGroup(pose_menu)
        for key, label in [
            ("chest", "✊ 胸前小拳（经典默认）"),
            ("down", "🙌 自然垂手（外八小手）"),
        ]:
            act = QAction(label, pose_menu)
            act.setCheckable(True)
            act.setChecked(self.arm_pose == key)
            act.triggered.connect(lambda _chk, k=key: self._set_arm_pose(k))
            pose_group.addAction(act)
            pose_menu.addAction(act)

        # Behavior mode submenu
        mode_menu = menu.addMenu("🐟 行动模式")
        mode_group = QActionGroup(mode_menu)
        modes = [
            ("auto", "自由散步 & 玩耍 (默认)"),
            ("stay", "乖乖站立看鼠标 (Live2D 最佳)"),
            ("follow", "追着鼠标跑 🖱️"),
            ("sit", "任务栏得意坐姿 :3"),
            ("sleep", "打瞌睡 Zzz"),
        ]
        for key, label in modes:
            act = QAction(label, mode_menu)
            act.setCheckable(True)
            act.setChecked(self.behavior_mode == key)
            act.triggered.connect(lambda _chk, k=key: self._set_behavior_mode(k))
            mode_group.addAction(act)
            mode_menu.addAction(act)

        size_menu = menu.addMenu("📏 桌宠大小 (滚轮可微调)")
        size_group = QActionGroup(size_menu)
        for key, label in [
            ("mini", "迷你小鱼 (136px)"),
            ("normal", '标准 "35cm" (184px)'),
            ("large", "大号清晰 (240px)"),
        ]:
            px_val = SIZE_PRESETS[key]
            act = QAction(label, size_menu)
            act.setCheckable(True)
            act.setChecked(abs(self.sprite_size - px_val) <= 10)
            act.triggered.connect(lambda _chk, s=px_val: self.set_sprite_size(s))
            size_group.addAction(act)
            size_menu.addAction(act)

        quote_menu = menu.addMenu("💬 气泡台词")
        quote_group = QActionGroup(quote_menu)
        for key, label in [
            ("zh_en", "中英双语 (推荐)"),
            ("en", "原味英语 (EN)"),
            ("off", "安静模式 (关闭气泡)"),
        ]:
            act = QAction(label, quote_menu)
            act.setCheckable(True)
            act.setChecked(self.quote_mode == key)
            act.triggered.connect(lambda _chk, k=key: self._set_quote_mode(k))
            quote_group.addAction(act)
            quote_menu.addAction(act)

        timer_menu = menu.addMenu("⏰ 灯塔番茄钟 / 喝水提醒")
        if self.reminder_end_ts:
            rem_min = max(1, int(math.ceil((self.reminder_end_ts - time.time()) / 60.0)))
            info = QAction(f"⏳ 剩余约 {rem_min} 分钟", timer_menu)
            info.setEnabled(False)
            timer_menu.addAction(info)
            cancel_act = QAction("❌ 取消当前提醒", timer_menu)
            cancel_act.triggered.connect(self.cancel_reminder)
            timer_menu.addAction(cancel_act)
            timer_menu.addSeparator()
        for mins, label in [
            (25, "🍅 25 分钟番茄钟"),
            (45, "💧 45 分钟喝水伸懒腰"),
            (60, "🌊 60 分钟灯塔巡逻提醒"),
        ]:
            act = QAction(label, timer_menu)
            act.triggered.connect(lambda _chk, m=mins: self.start_reminder(m))
            timer_menu.addAction(act)

        menu.addSeparator()

        act_top = QAction("📌 始终置顶", menu)
        act_top.setCheckable(True)
        act_top.setChecked(bool(self.cfg.get("always_on_top", True)))
        act_top.toggled.connect(self._toggle_always_on_top)
        menu.addAction(act_top)

        act_reset = QAction("⚓ 回到任务栏默认位置", menu)
        act_reset.triggered.connect(self.reset_to_taskbar)
        menu.addAction(act_reset)

        act_toggle_vis = QAction("🙈 暂时躲起来" if self.isVisible() else "🐟 召唤 Saba 出来", menu)
        act_toggle_vis.triggered.connect(self._toggle_visibility)
        menu.addAction(act_toggle_vis)

        menu.addSeparator()

        act_quit = QAction("🚪 退出 Saba 桌宠", menu)
        act_quit.triggered.connect(self._quit_app)
        menu.addAction(act_quit)

    def show_context_menu(self, global_pos: QPoint) -> None:
        # Use non-blocking popup() instead of modal exec() so 60FPS Live2D loop never pauses!
        self._populate_menu(self._context_menu)
        self._context_menu.popup(global_pos)

    def _setup_tray(self) -> None:
        self.tray = QSystemTrayIcon(self.app_icon, self)
        self.tray.setToolTip("Sameko Saba Live2D 桌宠 v2.0 (yoho! 🐟)")
        self.tray.activated.connect(self._on_tray_activated)
        self._tray_menu = QMenu(self)
        self._tray_menu.aboutToShow.connect(lambda: self._populate_menu(self._tray_menu))
        self._populate_menu(self._tray_menu)
        self.tray.setContextMenu(self._tray_menu)
        self.tray.show()

    def _on_tray_activated(self, reason) -> None:
        if reason in (
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick,
        ):
            self.show()
            self.raise_()
            self.pat_head()

    def _toggle_eye_tracking(self, checked: bool) -> None:
        self.eye_tracking = checked
        self.cfg["eye_tracking"] = checked
        save_config(self.cfg)
        if checked:
            self.say("👀 眼神追踪已开启！🐟" if self.quote_mode != "en" else "👀 Eye tracking ON! 🐟", 2.6)

    def _toggle_live_physics(self, checked: bool) -> None:
        self.live_physics = checked
        self.cfg["live_physics"] = checked
        save_config(self.cfg)
        if checked:
            self.rig.trigger_excited(1.8)

    def _set_arm_pose(self, pose: str) -> None:
        if pose not in ("chest", "down"):
            return
        self.arm_pose = pose
        self.cfg["arm_pose"] = pose
        save_config(self.cfg)
        self.landing_bounce = 0.22
        self.rig.trigger_excited(0.7)
        if self.state in ("sit", "sleep"):
            self.state = "idle"
            self.state_timer = 4.5
        if pose == "down":
            self.say(
                "🙌 切换为自然垂手站姿啦~ 走路也会跟着摆手哦！🐟"
                if self.quote_mode != "en"
                else "🙌 Switched to relaxed arms-down pose! 🐟",
                3.2,
            )
        else:
            self.say(
                "✊ 切回经典胸前小拳站姿啦~ 🐟"
                if self.quote_mode != "en"
                else "✊ Switched back to classic chest-fists pose! 🐟",
                2.8,
            )
        self.update()

    def _set_behavior_mode(self, mode: str) -> None:
        self.behavior_mode = mode
        self.cfg["behavior_mode"] = mode
        save_config(self.cfg)
        if mode == "sit":
            self.state = "sit"
            self.say_category("sit", 3.5)
        elif mode == "sleep":
            self.state = "sleep"
            self.say_category("sleep", 3.5)
        elif mode == "stay":
            self.state = "idle"
            self.say("👀 乖乖站好盯着你啦~ 🐟" if self.quote_mode != "en" else "👀 Watching your mouse! 🐟", 2.8)
        elif mode == "follow":
            self.state = "idle"
            self.say("🖱️ 鱼鱼锁定你的鼠标啦！🐟" if self.quote_mode != "en" else "🖱️ Following your cursor! 🐟", 3.0)
        else:
            self.state = "idle"
            self.state_timer = 2.0

    def _set_quote_mode(self, mode: str) -> None:
        self.quote_mode = mode
        self.cfg["quote_mode"] = mode
        save_config(self.cfg)
        if mode == "off":
            self.bubble_text = ""
            self.bubble_timer = 0.0
        else:
            self.say_category("greet", 3.0)

    def _toggle_always_on_top(self, checked: bool) -> None:
        self.cfg["always_on_top"] = checked
        save_config(self.cfg)
        self.apply_window_flags(checked)
        self.crab.apply_window_flags(checked)

    def _toggle_crab_persistent(self, checked: bool) -> None:
        self.cfg["crab_persistent"] = checked
        save_config(self.cfg)
        if checked:
            self.crab.summon(persistent=True)
        else:
            self.crab.dismiss()

    def _toggle_visibility(self) -> None:
        if self.isVisible():
            self.hide()
            self.crab.hide()
        else:
            self.show()
            self.raise_()
            if self.cfg.get("crab_persistent", False):
                self.crab.show()

    def _quit_app(self) -> None:
        self.crab.close()
        self.tray.hide()
        QApplication.quit()


def _write_crash_log(text: str) -> Path:
    log_file = config_path().parent / "crash.log"
    try:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        with log_file.open("a", encoding="utf-8") as f:
            f.write(f"\n=== {time.strftime('%Y-%m-%d %H:%M:%S')} ({APP_NAME} v{APP_VERSION}) ===\n")
            f.write(text)
    except Exception:
        pass
    return log_file


def _run_smoke_test(pet: SabaDesktopPet) -> int:
    """Headless full-state render/physics self-test used by CI before releasing EXE."""
    pet.loop_timer.stop()
    assert pet.rig.available, "Front Live2D rig failed to load!"
    assert pet.rig.drag_rig_available, "Drag Live2D rig failed to load!"
    assert pet.rig.arms_down_available, "Arms-down Live2D pose layers failed to load!"
    for req_layer in (
        "torso_down",
        "torso_down_ruffle_r",
        "arm_left_down",
        "arm_right_down",
        "arm_left_down_bare",
        "arm_right_down_scrunchie",
        "arm_left_bare",
        "arm_right_scrunchie",
        "head_happy",
    ):
        assert req_layer in pet.rig.layers, f"Missing rig layer: {req_layer}"
    assert not pet.crab.crab_pixmap.isNull(), "Kaniki crab sprite failed to load!"

    buf = QImage(pet.width(), pet.height(), QImage.Format.Format_ARGB32_Premultiplied)
    for pose in ("chest", "down"):
        pet.arm_pose = pose
        for st in ("idle", "walk", "drag", "fall", "sit", "sleep", "happy"):
            pet.state = st
            for facing_r in ((False, True) if st == "walk" else (True,)):
                pet.facing_right = facing_r
                for blink_t in (0.0, 0.1):
                    pet.blink_active_timer = blink_t
                    pet.bubble_text = "yoho! 🦈" if blink_t > 0 else ""
                    pet.bubble_timer = 2.0 if blink_t > 0 else 0.0
                    for _ in range(4):
                        pet._tick()
                        buf.fill(Qt.GlobalColor.transparent)
                        pet.render(buf)
    pet.crab.summon(persistent=False)
    pet.crab.tick(0.016)
    cbuf = QImage(pet.crab.width(), pet.crab.height(), QImage.Format.Format_ARGB32_Premultiplied)
    cbuf.fill(Qt.GlobalColor.transparent)
    pet.crab.render(cbuf)
    pet.crab.close()
    pet.tray.hide()
    pet.close()
    return 0


def main() -> int:
    smoke_mode = "--smoke-test" in sys.argv
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName(APP_NAME)

    def _excepthook(exc_type, exc_value, exc_tb) -> None:
        tb_str = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        log_file = _write_crash_log(tb_str)
        if smoke_mode:
            sys.stderr.write(tb_str)
            sys.exit(1)
        try:
            QMessageBox.critical(
                None,
                f"{APP_NAME} 启动异常",
                f"程序遇到异常，日志已保存到:\n{log_file}\n\n{exc_type.__name__}: {exc_value}",
            )
        except Exception:
            pass
        sys.exit(1)

    sys.excepthook = _excepthook

    pet = SabaDesktopPet()
    if smoke_mode:
        return _run_smoke_test(pet)
    pet.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
