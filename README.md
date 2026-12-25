# Sameko Saba Q 版 Windows 桌宠（`SabaChibiPet.exe`）

基于虚拟主播 **Sameko Saba（鲨鱼子 Saba）** 经典水手服设定制作的 1.7 头身粗线扁平 Q 版透明置顶 Windows 桌面宠物，附带 **类 Live2D 实时蓝瞳追视 + 弹簧骨骼物理** 与竖条黑眼小红螃蟹 **Kaniki** 互动！

## 主要功能

- **类 Live2D 实时骨骼物理**：
  - 💙 **深海蓝→天青蓝双眸全局追视**：无论站立、小碎步散步还是被拎起来，Saba 的蓝瞳都会实时追踪鼠标，搭配 2.5D 柔和歪头与耳朵视差。
  - 🦷 **自然闭口微笑 + 娇小双小虎牙**：闭嘴待机时自然微笑不露牙，冒泡说话或开心时嘴型同步开合，露出两颗娇小白色小虎牙。
  - 🐾 **零穿模 C¹ 非交叉小碎步**：沿 Windows 任务栏自动小碎步散步，固定 3/4 前后层次、只向外抬脚不穿模，搭配实心红白救生圈脚环与轻快晃身。
  - 🎒 **横拎背朝上悬垂物理**：左键抓住衣服后背拎起时，双马尾、鱼尾与四肢自然下垂并随鼠标拖动摆动，松手后重力落回任务栏并带 Q 弹落地回弹。
  - 💬 **零卡顿异步右键菜单**：打开菜单或切换设置不会卡停 60FPS 动画。
- **32 位真透明无边框置顶窗口**：粗勾线边缘平滑无锯齿，空白处自动穿透点击，不遮挡日常桌面操作。
- **小红螃蟹 Kaniki 联动**：双击 Saba 或在右键菜单中召唤，竖条黑眼（`| |`）小红螃蟹 Kaniki 会沿任务栏横着爬过来送礼物；也支持常驻陪伴。
- **丰富右键菜单 & 系统托盘**：
  - 行动模式：自由行动 / 追着鼠标跑 / 得意坐姿 / 打瞌睡 / 原地站立
  - 体型调节：迷你 / 标准 "35cm" / 大号，支持鼠标滚轮无极缩放
  - 气泡台词：中英双语（保留 `yoho!`、`Pey-pah-boat!`、`certified fish` 等原味梗）/ 纯英语 / 安静关闭
  - 灯塔番茄钟：内置 25 / 45 / 60 分钟喝水与休息提醒

## Windows 直接下载运行（最简单 · 免装 Python）

1. 打开本仓库右侧的 **[Releases](../../releases/latest)** 页面。
2. 下载最新发布的 **`SabaChibiPet.exe`**。
3. 双击运行即可把 Saba 放到 Windows 任务栏上！（如遇 Windows SmartScreen 安全提示，点击「更多信息」→「仍要运行」即可。）

> 如果想开机自动启动：按 `Win + R` 输入 `shell:startup` 回车，把 `SabaChibiPet.exe` 的快捷方式放进打开的文件夹里即可。

## 从源码运行 / 本地自行打包

1. 确保电脑已安装 **Python 3.10+**（从 [python.org](https://www.python.org/downloads/) 下载，安装时勾选 **Add python.exe to PATH**）。
2. 双击运行 **`run_saba.bat`**（首次会自动创建 `.venv` 并安装 `PyQt6`，随后无黑框静默启动）。
3. 如需本地打包独立 `.exe`，双击 **`build_exe.bat`**，生成文件位于 `dist\SabaChibiPet.exe`。

## 文件结构

```text
saba-desktop-pet/
├── saba_chibi_pet.py        # Windows PyQt6 桌宠主程序
├── requirements.txt         # 依赖清单 (PyQt6)
├── run_saba.bat             # Windows 一键安装并静默启动
├── build_exe.bat            # Windows 一键打包单文件 EXE
├── README.md                # 使用说明
└── assets_chibi/
    ├── saba_chibi_icon.ico  # Windows 托盘与 EXE 图标
    ├── saba_chibi_icon.png
    ├── rig/                 # 正面/行走/悬垂分层骨骼素材与 rig_meta.json
    └── sprites/             # 备用静态帧与坐姿/打瞌睡/蟹哥 Kaniki 素材
```
