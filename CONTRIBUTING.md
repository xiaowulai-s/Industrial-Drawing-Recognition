# 🤝 贡献指南

感谢您对工业图纸识别系统 (Industrial Drawing Recognition) 的关注！

## 如何贡献

### 报告问题

如果您发现bug或有功能建议，请通过以下方式报告：

1. **查看现有Issues** - 确保问题未被报告
2. **创建新Issue** - 提供详细信息

**Issue模板**:
```markdown
**问题描述**
清晰描述问题或建议

**复现步骤**（如适用）
1. 步骤1
2. 步骤2
3. ...

**预期行为**
描述您期望发生什么

**实际行为**
描述实际发生了什么

**环境信息**
- OS: [如 Windows 11]
- Python: [如 3.12.0]
- PyTorch: [如 2.13.0]
- 版本: [如 2.0.0]

**截图**
如适用，添加截图帮助说明问题

**其他信息**
任何其他相关信息
```

### 提交代码

#### 1. Fork仓库

点击GitHub页面右上角的 "Fork" 按钮

#### 2. 克隆到本地

```bash
git clone https://github.com/你的用户名/Industrial-Drawing-Recognition.git
cd Industrial-Drawing-Recognition
```

#### 3. 创建分支

```bash
# 创建特性分支
git checkout -b feature/amazing-feature

# 或修复bug
git checkout -b fix/bug-description
```

分支命名规范：
- `feature/xxx` - 新功能
- `fix/xxx` - Bug修复
- `docs/xxx` - 文档更新
- `refactor/xxx` - 代码重构
- `test/xxx` - 测试相关

#### 4. 进行修改

```bash
# 进行代码修改
# ...

# 运行测试
python test.py
python verify.py

# 检查代码
# 确保代码符合项目规范
```

#### 5. 提交更改

```bash
# 添加文件
git add .

# 提交（遵循提交信息规范）
git commit -m "feat: 添加XXX功能

- 功能描述1
- 功能描述2
- 修复了XXX问题

Closes #123"
```

**提交信息规范**:
- `feat:` - 新功能
- `fix:` - Bug修复
- `docs:` - 文档更新
- `style:` - 代码格式（不影响功能）
- `refactor:` - 重构
- `test:` - 测试
- `chore:` - 构建/工具

#### 6. 推送到Fork

```bash
git push origin feature/amazing-feature
```

#### 7. 创建Pull Request

1. 访问GitHub上的Fork仓库
2. 点击 "New pull request"
3. 填写PR模板

**PR模板**:
```markdown
## 描述

清晰描述这个PR的目的和内容

## 变更类型

- [ ] Bug修复
- [ ] 新功能
- [ ] 文档更新
- [ ] 代码重构

## 测试

- [ ] 已通过所有测试
- [ ] 已手动测试
- [ ] 添加了新的测试用例

## 相关Issues

Closes #123
Related to #456

## 截图（如适用）

添加截图展示变更

## 检查清单

- [ ] 代码符合项目风格
- [ ] 已添加注释（如需要）
- [ ] 已更新文档（如需要）
- [ ] 所有测试通过
- [ ] 提交信息清晰
```

---

## 开发指南

### 开发环境设置

#### 1. 克隆仓库

```bash
git clone https://github.com/xiaowulai-s/Industrial-Drawing-Recognition.git
cd Industrial-Drawing-Recognition
```

#### 2. 创建虚拟环境

```bash
# 创建
python -m venv venv

# 激活
# Windows:
venv\Scripts\activate

# Linux/macOS:
source venv/bin/activate

# Git Bash on Windows:
source venv/Scripts/activate
```

#### 3. 安装依赖

```bash
# 安装依赖
pip install -r requirements.txt

# 安装开发依赖
pip install -r requirements-dev.txt

# 安装PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

#### 4. 验证安装

```bash
python verify.py
```

#### 5. 安装预提交钩子（可选）

```bash
# 安装pre-commit
pip install pre-commit

# 安装钩子
pre-commit install
```

### 代码规范

#### Python代码风格

遵循PEP 8规范：

```python
# 好的示例
def recognize_switch(image_path: str) -> List[SwitchStatus]:
    """识别开关状态

    Args:
        image_path: 图片路径

    Returns:
        开关状态列表
    """
    pass


# 不好的示例
def rec(img):
    pass
```

**命名规范**:
- 文件名: `snake_case.py`
- 类名: `PascalCase`
- 函数/变量: `snake_case`
- 常量: `UPPER_CASE`

**注释规范**:
- 所有公共函数必须包含docstring
- 复杂逻辑添加行内注释
- 使用中文或英文，保持统一

#### 导入顺序

```python
# 1. 标准库
import os
import sys
from pathlib import Path

# 2. 第三方库
import torch
import pandas as pd
from PIL import Image

# 3. 本地模块
from config import MODEL_NAME
from ocr_engine import OCREngine
```

#### 类型提示

推荐使用类型提示：

```python
from typing import List, Optional, Dict

def parse_switches(text: str) -> List[SwitchStatus]:
    """解析开关状态"""
    pass
```

### 测试

#### 运行所有测试

```bash
python test.py
```

#### 验证安装

```bash
python verify.py
```

#### 编写测试

为新增功能编写测试用例：

```python
# test_your_feature.py

def test_new_feature():
    """测试新功能"""
    # 测试代码
    assert True
```

### 文档

#### 更新文档

如有必要，更新相关文档：

- 更新README.md
- 更新USAGE.md
- 更新CHANGELOG.md
- 添加注释

#### 文档规范

- 使用Markdown格式
- 中文为主，代码注释用英文
- 添加示例代码
- 保持格式统一

---

## 提交流程

### Pull Request流程

```
提交PR
   ↓
自动检查（CI）
   ↓
代码审查
   ↓
修改建议（如有）
   ↓
批准合并
   ↓
合并到master
```

### 代码审查清单

审查者会检查：
- [ ] 代码质量和风格
- [ ] 功能完整性
- [ ] 测试覆盖率
- [ ] 文档完整性
- [ ] 性能影响
- [ ] 安全性
- [ ] 向后兼容性

### 合并要求

- ✅ 所有CI检查通过
- ✅ 至少1名维护者审查通过
- ✅ 无明显问题
- ✅ 文档已更新

---

## 行为准则

### 我们的承诺

为了营造开放和友好的环境，我们承诺：
- 尊重不同观点和经验
- 优雅地接受建设性批评
- 关注对社区最有利的事情
- 对其他社区成员表示同理心

### 不可接受的行为

- 使用性别化的语言或图像
- 人身攻击或政治攻击
- 公开骚扰
- 未经明确许可发布他人的私人信息
- 其他不道德或不专业的行为

---

## 许可证

贡献的代码将遵循项目的 Apache 2.0 许可证。

---

## 问题？

如有问题，请：

1. 查看 [USAGE.md](USAGE.md)
2. 搜索 [Issues](https://github.com/xiaowulai-s/Industrial-Drawing-Recognition/issues)
3. 创建新的Issue
4. 联系维护者

---

**感谢您的贡献！** 🎉

**版本**: 2.0.0
**最后更新**: 2026-07-26
