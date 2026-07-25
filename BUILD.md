# 打包为独立可执行程序

本指南说明如何将OCR识别工具打包为独立的.exe文件（Windows）或可执行文件（其他平台）。

## 方法对比

| 方法 | 优点 | 缺点 | 推荐度 |
|------|------|------|--------|
| **PyInstaller** | 简单易用，支持多平台 | 打包后体积大，启动慢 | ⭐⭐⭐⭐ |
| **Nuitka** | 体积小，启动快，性能好 | 配置复杂，编译时间长 | ⭐⭐⭐⭐⭐ |
| **cx_Freeze** | 稳定可靠 | 功能较少 | ⭐⭐⭐ |

**推荐**：开发/测试用PyInstaller，生产环境用Nuitka。

---

## 方法一：使用PyInstaller（最简单）

### 1. 安装PyInstaller

```bash
pip install pyinstaller
```

### 2. 基础打包命令

```bash
# 最简单的方式（自动检测依赖）
pyinstaller --onefile --windowed gui.py

# 指定名称
pyinstaller --onefile --windowed --name "开关通断图OCR识别工具" gui.py

# 添加图标
pyinstaller --onefile --windowed --icon=icon.ico gui.py
```

### 3. 高级打包命令

```bash
pyinstaller --onefile --windowed --name "OCR开关识别" \\
    --hidden-import transformers \\
    --hidden-import transformers.models \\
    --hidden-import einops \\
    --hidden-import fitz \\
    --hidden-import pymupdf \\
    --hidden-import torch \\
    --hidden-import torch._C \\
    --add-data "config.py;." \\
    --add-data "README.md;." \\
    --add-data "USAGE.md;." \\
    gui.py
```

### 4. 使用spec文件（推荐）

```bash
# 1. 生成spec配置
python build.py

# 2. 执行打包
pyinstaller app.spec
```

打包完成后，在`dist/`目录找到生成的exe文件。

---

## 方法二：使用Nuitka（更优，推荐生产环境）

Nuitka将Python代码编译为C++再编译为机器码，性能更好，体积更小。

### 1. 安装Nuitka

```bash
pip install nuitka
```

### 2. 安装Visual Studio Build Tools（Windows）

Nuitka需要C++编译器：

```bash
# 下载并安装 Visual Studio Build Tools
# https://visualstudio.microsoft.com/downloads/#build-tools-for-visual-studio-2022

# 或使用chocolatey安装
choco install visualstudio2019buildtools
```

### 3. 打包命令

```bash
python -m nuitka \\
    --standalone \\
    --onefile \\
    --windows-console-mode=disable \\
    --enable-plugin=tk-inter \\
    --include-package=transformers \\
    --include-package=torch \\
    --include-package=fitz \\
    --include-package=pymupdf \\
    --include-package=einops \\
    --include-package=addict \\
    --include-package=easydict \\
    --include-data-file=config.py=. \\
    --include-data-file=README.md=. \\
    --include-data-file=USAGE.md=. \\
    --output-filename="开关通断图OCR识别工具.exe" \\
    gui.py
```

### 4. Nuitka优化选项

```bash
python -m nuitka \\
    --standalone \\
    --onefile \\
    --windows-console-mode=disable \\
    --enable-plugin=tk-inter \\
    --remove-output \\
    --output-dir=./dist \\
    --standalone \\
    --mingw \\
    --clang \\
    --jobs=8 \\
    --lto=yes \\
    --remove-output \\
    gui.py
```

---

## 方法三：使用build.py脚本（最便捷）

项目已提供`build.py`脚本，可以自动生成配置：

```bash
python build.py
```

按提示选择即可。

---

## 打包注意事项

### 1. 模型文件处理

**重要**：Unlimited-OCR模型（约7GB）不建议打包进exe，原因：
- exe体积会变得巨大（7GB+）
- 启动时间极长
- 更新困难

**推荐方案**：
- 首次运行时自动下载模型到本地`models/`目录
- 或提供模型下载脚本，让用户手动下载
- 在打包的exe中内置模型下载逻辑

### 2. 显存要求

打包后的程序仍然需要NVIDIA GPU：
- 最小显存：6GB（使用512x512图像）
- 推荐显存：8GB+（使用640x640图像）
- 理想显存：12GB+（使用1024x1024图像）

### 3. 文件大小

| 组件 | 大小 |
|------|------|
| PyTorch CUDA | ~2GB |
| Transformers | ~500MB |
| 其他依赖 | ~300MB |
| 程序本身 | ~100KB |
| **总计（不含模型）** | **~3GB** |

打包后的exe会很大，这是正常的。

### 4. 杀毒软件误报

打包的exe可能会被杀毒软件误报，建议：
- 使用代码签名证书签名
- 上传到VirusTotal检查
- 指导用户添加信任

### 5. 启动速度

- PyInstaller：首次启动需要解压，可能较慢（30秒-2分钟）
- Nuitka：启动较快（5-15秒）
- 建议首次运行显示加载提示

---

## 打包前检查清单

- [ ] 程序能在开发环境正常运行
- [ ] 所有依赖都已安装
- [ ] 测试了主要功能（识别、解析、导出）
- [ ] 准备图标文件（icon.ico，建议256x256）
- [ ] 准备说明文档（README等）
- [ ] 有足够的磁盘空间（至少10GB）
- [ ] 确认目标系统配置（Windows/Linux/Mac）

---

## 快速打包脚本

我已为你准备了`build.py`脚本，包含：

1. **自动收集依赖** - 列出所有需要打包的模块
2. **生成spec文件** - PyInstaller的高级配置
3. **打包命令生成** - 一键生成打包命令
4. **Nuitka配置** - 支持Nuitka打包

使用方法：

```bash
# 查看打包说明
python build.py

# 生成spec文件
python build.py --generate-spec

# 直接打包（需要先安装pyinstaller）
python build.py --build
```

---

## 分发指南

### Windows分发

1. 打包生成`dist/开关通断图OCR识别工具.exe`
2. 创建一个`release`文件夹
3. 复制以下文件：
   ```
   release/
   ├── 开关通断图OCR识别工具.exe
   ├── README.md
   ├── INSTALL.md
   ├── USAGE.md
   └── models/  (可选，或提供下载脚本)
   ```
4. 压缩为zip或使用Inno Setup创建安装包

### 包含模型的分发方案

**方案A：在线下载（推荐）**
- exe只包含程序代码
- 首次运行时自动下载模型
- 提供模型下载脚本

**方案B：离线安装包**
- 模型单独提供
- 安装程序包含模型文件
- 适合内网环境

**方案C：混合方案**
- 小型exe（不含模型）
- 提供可选的大型模型包
- 用户根据需要下载

---

## 常见问题

### Q: 打包后运行报错"找不到模块"

A: 使用`--hidden-import`显式指定模块，或编辑spec文件的`hiddenimports`列表

### Q: 打包后的exe无法识别图片

A: 确保包含了`PIL`、`opencv-python`等图像处理模块

### Q: 打包后体积太大

A: 使用Nuitka替代PyInstaller，或排除不需要的模块

### Q: 杀毒软件误报

A: 这是正常现象，可以：
1. 提交给杀毒软件厂商白名单
2. 使用代码签名
3. 提供源码让用户自己打包

### Q: 启动很慢

A: 正常现象，PyInstaller需要解压资源。可以：
1. 使用Nuitka加速
2. 减少包含的模块
3. 使用SSD运行

---

## 下一步

现在让我继续安装依赖并测试程序！
