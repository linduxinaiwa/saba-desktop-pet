# Sameko Saba Q 版 Windows 桌宠 v2.0（类 Live2D 物理版）

基于虚拟主播 **Sameko Saba（鲨鱼子 Saba）** 官方经典水手服设定制作的轻量透明置顶 Windows 桌面宠物，附带 **类 Live2D 眼神追踪 + 弹簧物理** 与粉丝吉祥物 **小红螃蟹 Kaniki** 互动！

## 主要功能

- **类 Live2D 实时互动（v2.0 新增）**：
  - 👀 **全局眼神实时追踪**：无论鼠标在 Windows 桌面哪个角落，Saba 的青金色瞳孔都会实时跟着鼠标转，搭配 2.5D 柔和歪头与耳朵视差。
  - 🐟 **双马尾 & 大蓝鱼尾 & 双耳实时物理**：13 个分层零件独立弹簧阻尼物理驱动（微风轻拂、落地惯性弹跳、随机耳抖、摸头兴奋狂摇大尾巴）。
  - 💬 **说话口型同步 + 零卡顿异步右键菜单**：冒泡说话时嘴型同步开合，打开右键菜单也不暂停 60FPS 动画。
- **32 位真透明无边框置顶窗口**：边缘平滑无白边/绿边，空白处自动穿透点击，不遮挡桌面操作。
- **完整 Q 版互动动作 + 60FPS 物理微动**：
  - 沿着 Windows 任务栏上方左右自由散步（自动识别任务栏高度）
  - 左键点击「摸摸头」开心欢呼 + 冒泡台词 + 爱心/星星/小鱼粒子
  - 左键拖拽拎起：慌张表情 + 随鼠标速度晃动的钟摆摇摆物理，松手后重力落回任务栏并带 Q 弹落地回弹
  - 标志性得意坐姿 `:3` & 蜷缩打瞌睡（飘出 `Zzz`）
- **小红螃蟹 Kaniki 联动**：双击 Saba 或在右键菜单中召唤，Kaniki 会举着小贝壳沿任务栏横着爬过来送礼物；也支持勾选「常驻小红螃蟹陪伴」。
- **丰富右键菜单 & 系统托盘**：
  - 行动模式：自由行动 / 追着鼠标跑 / 得意坐姿 / 打瞌睡 / 原地站立
  - 体型调节：迷你 / 标准 "35cm" / 大号，支持鼠标滚轮在 Saba 身上直接无极缩放
  - 气泡台词：中英双语（保留 `yoho!`、`Pey-pah-boat!`、`certified fish` 等原味梗）/ 纯英语 / 安静关闭
  - 灯塔番茄钟：内置 25 / 45 / 60 分钟喝水与休息提醒

## Windows 直接下载运行（最简单 · 免装 Python）

1. 打开本仓库右侧的 **[Releases](../../releases/latest)** 页面。
2. 下载最新发布的 **`SabaDesktopPet.exe`**。
3. 双击运行即可把 Saba 放到 Windows 任务栏上！（如遇 Windows SmartScreen 安全提示，点击「更多信息」→「仍要运行」即可。）

> 如果想开机自动启动：按 `Win + R` 输入 `shell:startup` 回车，把 `SabaDesktopPet.exe` 的快捷方式放进打开的文件夹里即可。

## 从源码运行 / 本地自行打包

1. 确保电脑已安装 **Python 3.10+**（从 [python.org](https://www.python.org/downloads/) 下载，安装时勾选 **Add python.exe to PATH**）。
2. 双击运行 **`run_saba.bat`**（首次会自动创建 `.venv` 并安装 `PyQt6`，随后无黑框静默启动）。
3. 如需本地打包独立 `.exe`，双击 **`build_exe.bat`**，生成文件位于 `dist\SabaDesktopPet.exe`。

## 文件结构

```text
saba-desktop-pet/
├── saba_pet.py          # Windows PyQt6 桌宠主程序
├── requirements.txt     # 依赖清单 (PyQt6)
├── run_saba.bat         # Windows 一键安装并静默启动
├── build_exe.bat        # Windows 一键打包单文件 EXE
├── README.md            # 使用说明
└── assets/
    ├── saba_icon.ico    # Windows 托盘与 EXE 图标
    ├── saba_icon.png
    └── sprites/         # 9 张透明精修 Q 版精灵素材
        ├── idle.png / blink.png
        ├── walk_1.png / walk_2.png
        ├── happy.png / drag.png
        ├── sit.png / sleep.png
        └── crab.png
```
