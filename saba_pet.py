#!/usr/bin/env python3
"""
Sameko Saba Q-Version Desktop Pet for Windows (PyQt6)
Classic Sailor Outfit Edition + Kaniki Red Crab Companion

Features:
- True 32-bit per-pixel transparent always-on-top frameless Windows pet
- Walks atop the Windows taskbar with smooth 60 FPS breathing, blinking & bouncy stride
- Interactive drag-and-drop with pendulum tilt physics, gravity fall, and landing bounce
- Headpat reactions, iconic Saba quotes (bilingual / English / off), floating particles
- Summonable / persistent Kaniki red crab companion scuttling across the taskbar
- Follow-cursor mode, size presets + scroll wheel zoom, lighthouse Pomodoro / hydration timer
- Windows system tray icon + right-click context menu + persistent JSON settings
"""

from __future__ import annotations

import json
import math
import os
import random
import sys
import time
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
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QTransform,
)
from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon, QWidget


APP_NAME = "Sameko Saba Desktop Pet"
APP_VERSION = "1.0.0"

SIZE_PRESETS = {
    "mini": 136,
    "normal": 184,
    "large": 240,
}

QUOTES = {
    "zh_en": {
        "greet": [
            "yoho! 🐟 我是 Saba！",
            "yoho!! 灯塔守望员已上线 🐟",
            "鱼鱼来桌面报到啦~ yoho!",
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
            "呜哇~ 舒服~ 🐟💙",
            "蟹哥最好啦！yoho! 🦀",
        ],
        "drag": [
            "呜哇！快把鱼放下来！🐟",
            "W-wait! 别拎着水手领啦！",
            "要晕船了…不对，鱼不会晕船！",
            "放开这条 35cm 的鱼！！",
            "飞起来啦？！yoho—!!",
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
            "yoho! 🐟 i'm saba the fish!",
            "yoho!! lighthouse keeper reporting in! 🐟",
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
    """Return a writable config.json path (AppData on Windows if script dir is read-only)."""
    if hasattr(sys, "_MEIPASS"):
        appdata = os.environ.get("APPDATA")
        if appdata:
            cfg_dir = Path(appdata) / "SabaDesktopPet"
            cfg_dir.mkdir(parents=True, exist_ok=True)
            return cfg_dir / "config.json"
        return Path.home() / ".saba_desktop_pet.json"
    local_cfg = Path(__file__).resolve().parent / "config.json"
    try:
        local_cfg.parent.mkdir(parents=True, exist_ok=True)
        return local_cfg
    except OSError:
        return Path.home() / ".saba_desktop_pet.json"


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


def load_config() -> dict:
    defaults = {
        "sprite_size": SIZE_PRESETS["normal"],
        "always_on_top": True,
        "quote_mode": "zh_en",
        "behavior_mode": "auto",  # auto | follow | sit | sleep | stay
        "crab_persistent": False,
        "sound_chime": False,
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


class KanikiCrabWidget(QWidget):
    """Independent transparent companion window for Saba's little red crab Kaniki."""

    def __init__(self, pet: "SabaDesktopPet") -> None:
        super().__init__(None)
        self.pet = pet
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.apply_window_flags(pet.cfg.get("always_on_top", True))

        crab_path = resource_path("assets/sprites/crab.png")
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
        screen = self.pet.current_screen()
        return screen.availableGeometry()

    def _snap_to_floor(self) -> None:
        area = self._work_area()
        self.pos_y = float(area.bottom() - self.height() + 6)
        self.move(int(round(self.pos_x)), int(round(self.pos_y)))

    def summon(self, persistent: bool = False) -> None:
        area = self._work_area()
        saba_cx = self.pet.x() + self.pet.width() / 2.0
        # Spawn from whichever side gives a cute entrance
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
                step = math.copysign(min(abs(dx), speed * dt), dx)
                self.pos_x += step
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
    """Main transparent Windows desktop pet widget for Q-version Sameko Saba."""

    def __init__(self) -> None:
        super().__init__(None)
        self.cfg = load_config()
        self.sprite_size = int(self.cfg.get("sprite_size", SIZE_PRESETS["normal"]))
        self.quote_mode = str(self.cfg.get("quote_mode", "zh_en"))
        self.behavior_mode = str(self.cfg.get("behavior_mode", "auto"))

        # Transparent frameless always-on-top window
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.setWindowTitle(APP_NAME)
        self.apply_window_flags(bool(self.cfg.get("always_on_top", True)))

        # Window icon
        icon_file = resource_path("assets/saba_icon.png")
        self.app_icon = QIcon(str(icon_file)) if icon_file.exists() else QIcon()
        if not self.app_icon.isNull():
            self.setWindowIcon(self.app_icon)

        # Load sprite assets
        self.sprites: Dict[str, QPixmap] = {}
        self.sprites_flipped: Dict[str, QPixmap] = {}
        self._load_sprites()

        # Layout padding for speech bubble + particles + swing margin
        self.top_pad = 86
        self.side_pad = 54
        self.bottom_pad = 10
        self._update_window_dimensions()

        # Animation & state machine variables
        self.state = "idle"  # idle | walk | happy | drag | fall | sit | sleep
        self.facing_right = True
        self.anim_time = 0.0
        self.state_timer = 3.5
        self.walk_frame = 0
        self.walk_frame_timer = 0.0
        self.blink_countdown = random.uniform(2.5, 4.8)
        self.blink_active_timer = 0.0
        self.landing_bounce = 0.0
        self.sleep_zzz_timer = 0.0
        self.idle_quote_timer = random.uniform(10.0, 20.0)
        self.crab_auto_timer = random.uniform(45.0, 90.0)

        # Physics / dragging variables
        self.pos_x = 0.0
        self.pos_y = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.dragging = False
        self.drag_moved = False
        self.press_global = QPoint()
        self.drag_offset = QPoint()
        self.last_drag_x = 0.0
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

        # Place on taskbar right-ish area
        self.reset_to_taskbar()

        # Companion Kaniki crab
        self.crab = KanikiCrabWidget(self)
        if self.cfg.get("crab_persistent", False):
            QTimer.singleShot(900, lambda: self.crab.summon(persistent=True))

        # System tray icon
        self._setup_tray()

        # Greet user
        QTimer.singleShot(450, lambda: self.say_category("greet", 4.0))

        # Main 60 FPS timer
        self.last_tick = time.perf_counter()
        self.loop_timer = QTimer(self)
        self.loop_timer.timeout.connect(self._tick)
        self.loop_timer.start(16)

    def _load_sprites(self) -> None:
        names = ["idle", "blink", "walk_1", "walk_2", "happy", "drag", "sit", "sleep"]
        for name in names:
            path = resource_path(f"assets/sprites/{name}.png")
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
        win_w = max(280, self.sprite_size + self.side_pad * 2)
        win_h = self.sprite_size + self.top_pad + self.bottom_pad
        self.resize(win_w, win_h)

    def current_screen(self):
        center = QPoint(int(self.x() + self.width() / 2), int(self.y() + self.height() / 2))
        scr = QGuiApplication.screenAt(center)
        return scr or QGuiApplication.primaryScreen()

    def floor_y(self) -> float:
        area = self.current_screen().availableGeometry()
        # Visual feet sit ~14px above bottom of 384px sprite; align snugly atop Windows taskbar!
        foot_margin = self.sprite_size * (14.0 / 384.0)
        return float(area.bottom() - self.height() + self.bottom_pad + foot_margin)

    def reset_to_taskbar(self) -> None:
        area = self.current_screen().availableGeometry()
        self.pos_x = float(area.right() - self.width() - 80)
        self.pos_y = self.floor_y()
        self.vx = 0.0
        self.vy = 0.0
        self.state = "idle"
        self.state_timer = 3.0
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
        if self.state != "drag" and self.state != "fall":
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
        self.state_timer = 1.7
        self.landing_bounce = 0.28
        self.spawn_particles(random.choice(["♥", "✨", "🐟"]), count=6)
        self.say_category("wake" if was_sleeping else "happy", 3.4)
        self.update()

    def on_crab_arrived(self) -> None:
        if self.state not in ("drag", "fall"):
            self.state = "happy"
            self.state_timer = 2.0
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
        self.state_timer = 3.2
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
            self.state_timer = 4.0
            return
        if self.behavior_mode == "sit":
            self.state = "sit"
            self.state_timer = 8.0
            return
        if self.behavior_mode == "sleep":
            self.state = "sleep"
            self.state_timer = 10.0
            return

        # Weighted playful autonomous behavior
        roll = random.random()
        if roll < 0.42:
            self.state = "walk"
            area = self.current_screen().availableGeometry()
            margin = 120
            if self.pos_x < area.left() + margin:
                self.facing_right = True
            elif self.pos_x > area.right() - self.width() - margin:
                self.facing_right = False
            else:
                self.facing_right = random.choice([True, False])
            self.state_timer = random.uniform(2.8, 6.2)
        elif roll < 0.68:
            self.state = "idle"
            self.state_timer = random.uniform(2.8, 5.5)
        elif roll < 0.88:
            self.state = "sit"
            self.state_timer = random.uniform(6.0, 11.0)
            if random.random() < 0.45:
                self.say_category("sit", 3.6)
        else:
            self.state = "sleep"
            self.state_timer = random.uniform(9.0, 16.0)
            if random.random() < 0.5:
                self.say_category("sleep", 3.8)

    def _tick(self) -> None:
        now = time.perf_counter()
        dt = min(0.05, max(0.001, now - self.last_tick))
        self.last_tick = now
        self.anim_time += dt

        # Update bubble timer
        if self.bubble_timer > 0:
            self.bubble_timer = max(0.0, self.bubble_timer - dt)
            if self.bubble_timer <= 0:
                self.bubble_text = ""

        # Update landing bounce decay
        if self.landing_bounce > 0:
            self.landing_bounce = max(0.0, self.landing_bounce - dt * 1.4)

        # Update particles
        alive: List[Particle] = []
        for p in self.particles:
            p.life += dt
            if p.life < p.max_life:
                p.x += p.vx * dt
                p.y += p.vy * dt
                p.vy += 12.0 * dt  # gentle buoyant drift
                alive.append(p)
        self.particles = alive

        # Natural blinking in idle state
        if self.state == "idle":
            if self.blink_active_timer > 0:
                self.blink_active_timer -= dt
            else:
                self.blink_countdown -= dt
                if self.blink_countdown <= 0:
                    self.blink_active_timer = 0.145
                    self.blink_countdown = random.uniform(2.6, 5.4)
        else:
            self.blink_active_timer = 0.0

        # Occasional spontaneous idle chatter
        if self.state in ("idle", "walk") and not self.bubble_text:
            self.idle_quote_timer -= dt
            if self.idle_quote_timer <= 0:
                self.idle_quote_timer = random.uniform(16.0, 32.0)
                self.say_category("idle", 3.6)

        # Occasional surprise Kaniki visit in auto mode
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

        # State-specific motion & physics
        if self.state == "drag":
            # Smooth spring-damper pendulum angle driven by cursor motion
            target_angle = max(-22.0, min(22.0, -self.vx * 0.032))
            spring_acc = (target_angle - self.swing_angle) * 55.0 - self.swing_vel * 9.0
            self.swing_vel += spring_acc * dt
            self.swing_angle += self.swing_vel * dt
            self.vx *= max(0.0, 1.0 - dt * 10.0)

        elif self.state == "fall":
            self.vy += 1750.0 * dt
            self.pos_x += self.vx * dt
            self.pos_y += self.vy * dt
            self.vx *= max(0.0, 1.0 - dt * 2.2)
            self.swing_angle *= max(0.0, 1.0 - dt * 8.0)

            if self.pos_x < min_x:
                self.pos_x = min_x
                self.vx = abs(self.vx) * 0.45
            elif self.pos_x > max_x:
                self.pos_x = max_x
                self.vx = -abs(self.vx) * 0.45

            if self.pos_y >= fy:
                self.pos_y = fy
                self.vy = 0.0
                self.vx = 0.0
                self.swing_angle = 0.0
                self.landing_bounce = 0.36
                self.state = "idle"
                self.state_timer = 1.6
                self.spawn_particles("✨", count=3)

            self.move(int(round(self.pos_x)), int(round(self.pos_y)))

        else:
            # Grounded states
            self.swing_angle *= max(0.0, 1.0 - dt * 12.0)
            if abs(self.pos_y - fy) > 1.0:
                self.pos_y += (fy - self.pos_y) * min(1.0, dt * 14.0)

            # Follow cursor mode overrides idle/walk seamlessly
            if self.behavior_mode == "follow" and self.state not in ("happy",):
                cursor_x = float(QCursor.pos().x())
                center_x = self.pos_x + self.width() / 2.0
                dx = cursor_x - center_x
                if abs(dx) > 42.0:
                    self.state = "walk"
                    self.facing_right = dx > 0
                    speed = min(200.0, 95.0 + abs(dx) * 0.35)
                    self.pos_x += math.copysign(speed * dt, dx)
                    self.pos_x = max(min_x, min(max_x, self.pos_x))
                    self.walk_frame_timer += dt
                    if self.walk_frame_timer >= 0.21:
                        self.walk_frame_timer = 0.0
                        self.walk_frame = 1 - self.walk_frame
                else:
                    if self.state != "idle":
                        self.state = "idle"
                        self.state_timer = 2.0
            else:
                if self.state == "walk":
                    speed = 86.0
                    self.pos_x += (speed if self.facing_right else -speed) * dt
                    if self.pos_x <= min_x:
                        self.pos_x = min_x
                        self.facing_right = True
                    elif self.pos_x >= max_x:
                        self.pos_x = max_x
                        self.facing_right = False
                    self.walk_frame_timer += dt
                    if self.walk_frame_timer >= 0.23:
                        self.walk_frame_timer = 0.0
                        self.walk_frame = 1 - self.walk_frame

                elif self.state == "sleep":
                    self.sleep_zzz_timer -= dt
                    if self.sleep_zzz_timer <= 0:
                        self.sleep_zzz_timer = 1.25
                        self.spawn_particles("Zzz", count=1)

                self.state_timer -= dt
                if self.state_timer <= 0:
                    self._choose_next_auto_state()

            self.move(int(round(self.pos_x)), int(round(self.pos_y)))

        # Tick companion crab
        self.crab.tick(dt)
        self.update()

    def _current_pixmap(self) -> QPixmap:
        if self.state == "drag":
            return self.sprites["drag"]
        if self.state == "fall":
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
        # idle
        if self.blink_active_timer > 0:
            return self.sprites["blink"]
        return self.sprites["idle"]

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        pm = self._current_pixmap()

        # Compute squash/stretch & bouncy offsets anchored at Saba's feet (or collar when dragged)
        sx = 1.0
        sy = 1.0
        dy = 0.0
        rot = self.swing_angle

        if self.state == "idle":
            breath = math.sin(self.anim_time * 2.8)
            sy = 1.0 + breath * 0.015
            sx = 1.0 - breath * 0.010
        elif self.state == "walk":
            step_wave = abs(math.sin(self.anim_time * 9.2))
            dy = -step_wave * 7.5
            rot = (2.6 if self.facing_right else -2.6) * math.sin(self.anim_time * 9.2)
            sy = 1.0 + step_wave * 0.025
            sx = 1.0 - step_wave * 0.018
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
            sx *= 1.0 + b * 0.35
            sy *= 1.0 - b * 0.30

        cx = self.width() / 2.0
        foot_y = self.top_pad + self.sprite_size
        collar_y = self.top_pad + self.sprite_size * 0.24

        painter.save()
        if self.state == "drag":
            # Pivot around collar for authentic dangling feel!
            painter.translate(cx, collar_y)
            painter.rotate(rot)
            painter.scale(sx, sy)
            target = QRectF(
                -self.sprite_size / 2.0,
                -self.sprite_size * 0.24,
                self.sprite_size,
                self.sprite_size,
            )
            painter.drawPixmap(target, pm, QRectF(pm.rect()))
        else:
            # Pivot at feet so breathing/hopping never sinks below taskbar!
            painter.translate(cx, foot_y + dy)
            painter.rotate(rot)
            painter.scale(sx, sy)
            target = QRectF(
                -self.sprite_size / 2.0,
                -self.sprite_size,
                self.sprite_size,
                self.sprite_size,
            )
            painter.drawPixmap(target, pm, QRectF(pm.rect()))
        painter.restore()

        # Draw floating particles
        for p in self.particles:
            alpha = max(0.0, 1.0 - (p.life / p.max_life))
            col = QColor(p.color)
            col.setAlpha(int(alpha * 255))
            p_font = QFont("Segoe UI Emoji", p.size, QFont.Weight.Bold)
            painter.setFont(p_font)
            painter.setPen(col)
            painter.drawText(QPointF(p.x, p.y), p.text)

        # Draw crisp nautical speech bubble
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

        # Fade out smoothly in the final 0.45s
        alpha_ratio = min(1.0, self.bubble_timer / 0.45) if self.bubble_timer < 0.45 else 1.0
        alpha = int(244 * alpha_ratio)

        # Soft shadow
        shadow_rect = QRectF(bx + 2, by + 3, bw, bh)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(24, 44, 78, int(42 * alpha_ratio)))
        painter.drawRoundedRect(shadow_rect, 13, 13)

        # Bubble body + tail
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
            self.last_drag_x = float(self.press_global.x())
        elif event.button() == Qt.MouseButton.RightButton:
            self.show_context_menu(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event) -> None:
        if not self.dragging:
            return
        gpos = event.globalPosition().toPoint()
        if not self.drag_moved and (gpos - self.press_global).manhattanLength() > 7:
            self.drag_moved = True
            self.state = "drag"
            self.say_category("drag", 3.0)

        if self.drag_moved:
            dx = float(gpos.x()) - self.last_drag_x
            self.last_drag_x = float(gpos.x())
            self.vx = dx * 28.0
            new_top_left = gpos - self.drag_offset
            self.pos_x = float(new_top_left.x())
            self.pos_y = float(new_top_left.y())
            self.move(new_top_left)
            self.update()

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self.dragging:
            self.dragging = False
            if self.drag_moved:
                fy = self.floor_y()
                if self.pos_y < fy - 8:
                    self.state = "fall"
                    self.vy = 0.0
                    self.vx = max(-380.0, min(380.0, self.vx * 0.45))
                else:
                    self.pos_y = fy
                    self.state = "idle"
                    self.state_timer = 2.0
                    self.landing_bounce = 0.25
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

    # --- Context Menu & System Tray ---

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

        # Quick actions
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

        # Behavior mode submenu
        mode_menu = menu.addMenu("🐟 行动模式")
        mode_group = QActionGroup(mode_menu)
        modes = [
            ("auto", "自由散步 & 玩耍 (默认)"),
            ("follow", "追着鼠标跑 🖱️"),
            ("sit", "任务栏得意坐姿 :3"),
            ("sleep", "打瞌睡 Zzz"),
            ("stay", "乖乖站立发呆"),
        ]
        for key, label in modes:
            act = QAction(label, mode_menu)
            act.setCheckable(True)
            act.setChecked(self.behavior_mode == key)
            act.triggered.connect(lambda _chk, k=key: self._set_behavior_mode(k))
            mode_group.addAction(act)
            mode_menu.addAction(act)

        # Size submenu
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

        # Quote language submenu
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

        # Lighthouse reminder submenu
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

        # Window options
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

    def _build_menu(self) -> QMenu:
        menu = QMenu(self)
        self._populate_menu(menu)
        return menu

    def show_context_menu(self, global_pos: QPoint) -> None:
        menu = self._build_menu()
        menu.exec(global_pos)
        menu.deleteLater()

    def _setup_tray(self) -> None:
        self.tray = QSystemTrayIcon(self.app_icon, self)
        self.tray.setToolTip("Sameko Saba 桌宠 (yoho! 🐟)")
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
        elif mode == "follow":
            self.state = "idle"
            self.say("🖱️ 鱼鱼锁定你的鼠标啦！🐟" if self.quote_mode != "en" else "🖱️ Following your cursor! 🐟", 3.0)
        else:
            self.state = "idle"
            self.state_timer = 1.5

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


def main() -> int:
    # Enable crisp HiDPI scaling on Windows 10/11 (125%, 150%, 200%)
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName(APP_NAME)

    pet = SabaDesktopPet()
    pet.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
