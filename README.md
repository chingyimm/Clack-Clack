# Clack-Clack 🐈

一只会在桌面上陪你打字的黑色小猫。你敲键盘，它跟着一起"哒哒"敲，并发出机械键盘的按键声。

零第三方依赖：只用 Python 标准库（`tkinter` + `winsound`），不需要 pip 安装任何东西。

## 效果

- 无边框、始终置顶、背景透明的小猫，蹲在屏幕右下角
- 检测到你在打字时，小猫快速上下抖动，并随机播放 4 种"哒哒"音
- 鼠标左键拖动可以放到任意位置，位置会记住
- 右键菜单：静音 / 回到右下角 / 退出
- 双击小猫，单独听一声按键音

## 快速开始

**Windows（推荐）**

1. 安装 Python 3（python.org 下载，安装时勾选 `Add Python to PATH`）
2. 下载本仓库，解压到任意目录
3. 双击 `启动小猫.bat`，小猫出现在右下角

> 想让它开机自启：右键 `启动小猫.vbs` → 创建快捷方式 → 放进
> `shell:startup` 目录（Win+R 输入 `shell:startup` 回车即可打开）。

**macOS / Linux**

```bash
python3 cat_pet.py
```

macOS 和 Linux 不支持窗口透明抠色，会退化成一个无边框的小深色窗口，其余功能一致。

## 目录结构

```
Clack-Clack/
├── cat_pet.py          # 桌宠主程序
├── index.html          # 浏览器预览版（敲键盘就能看效果，无需 Python）
├── 启动小猫.bat         # Windows 一键启动
├── 启动小猫.vbs         # Windows 静默启动（无命令行窗口）
├── assets/
│   ├── cat.png         # 带透明通道的贴图（网页用）
│   ├── cat_colkey.png  # 抠色版贴图（Windows 透明用）
│   └── cat_icon.png    # 图标
├── sounds/             # 4 个合成按键音
└── tools/make_sounds.py # 音效合成脚本，可重新生成音效
```

## 自定义

- **换音效**：把 `sounds/clack_1.wav ~ clack_4.wav` 换成自己的录音即可（保持文件名）
- **重新合成音效**：`python3 tools/make_sounds.py`
- **改大小**：替换 `assets/cat.png` 与 `assets/cat_colkey.png`，保持两张图内容一致
- **调节灵敏度**：`cat_pet.py` 里 `poll_keys()` 的 `after(45, ...)` 是轮询间隔（毫秒）

## 常见问题

**Q：双击 bat 闪一下就没了？**
没装 Python，或安装时没勾选 Add to PATH。重装 Python 时勾上即可。

**Q：没有声音？**
Windows 下先右键 → 取消静音；确认 `sounds/` 里的 wav 文件存在。

**Q：小猫是黑色方块？**
说明系统没启用透明抠色（多见于 Linux/macOS），属于预期表现；Windows 上是透明背景。

**Q：打字时它不动？**
打字检测依赖 Windows `GetAsyncKeyState`，仅在 Windows 生效；其他系统可以用双击/点击触发。
