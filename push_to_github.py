# 自动化推送脚本
# 配置Git信息并推送到GitHub

import subprocess
import sys

def run_command(cmd, description=""):
    """运行命令并返回结果"""
    print(f"\n{'='*60}")
    if description:
        print(f"[执行] {description}")
    print(f"[命令] {' '.join(cmd)}")
    print('='*60)

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"[OK] 成功")
        if result.stdout:
            print(result.stdout)
    else:
        print(f"[X] 失败 (退出码: {result.returncode})")
        if result.stderr:
            print(f"[错误] {result.stderr}")

    return result.returncode == 0

def main():
    print("="*60)
    print("推送到GitHub仓库")
    print("="*60)

    # GitHub信息
    github_username = "xiaowulai"
    repo_name = "Industrial-Drawing-Recognition"

    print(f"\n目标仓库: https://github.com/{github_username}/{repo_name}.git")
    print(f"分支: main")
    print(f"操作: 覆盖推送（force push）")

    # 确认
    print("\n" + "="*60)
    response = input("确认推送？这将覆盖远程仓库的main分支 (y/n): ")
    if response.lower() != 'y':
        print("已取消")
        return

    # 配置Git用户信息
    print("\n" + "="*60)
    print("步骤 1: 配置Git用户信息")
    print("="*60)

    git_name = input(f"输入Git用户名 [{github_username}]: ").strip() or github_username
    git_email = input("输入Git邮箱: ").strip()

    if not git_email:
        print("[X] 邮箱不能为空")
        return

    # 配置本地仓库信息
    run_command(["git", "config", "user.name", git_name], "配置用户名")
    run_command(["git", "config", "user.email", git_email], "配置邮箱")

    # 步骤2: 添加远程仓库
    print("\n" + "="*60)
    print("步骤 2: 配置远程仓库")
    print("="*60)

    remote_url = f"https://github.com/{github_username}/{repo_name}.git"

    # 检查是否已存在origin
    result = subprocess.run(["git", "remote", "-v"], capture_output=True, text=True)
    if "origin" in result.stdout:
        print("[!] 远程仓库已存在，更新URL")
        run_command(["git", "remote", "set-url", "origin", remote_url], "更新远程仓库")
    else:
        run_command(["git", "remote", "add", "origin", remote_url], "添加远程仓库")

    # 步骤3: 添加所有文件
    print("\n" + "="*60)
    print("步骤 3: 添加文件到暂存区")
    print("="*60)

    # 创建.gitignore（如果不存在）
    if not os.path.exists('.gitignore'):
        print("[!] 创建.gitignore文件")
        gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
.venv

# IDE
.vscode/
.idea/
*.swp
*.swo

# 模型文件
models/
*.bin
*.safetensors

# 输出文件
outputs/
*.png
*.jpg

# 日志
*.log

# 系统
.DS_Store
Thumbs.db

# PyInstaller
build/
dist/
*.spec
"""
        with open('.gitignore', 'w', encoding='utf-8') as f:
            f.write(gitignore_content)
        print("[OK] .gitignore已创建")

    run_command(["git", "add", "."], "添加所有文件")

    # 步骤4: 提交
    print("\n" + "="*60)
    print("步骤 4: 提交更改")
    print("="*60)

    commit_message = input("输入提交信息 [Initial commit]: ").strip() or "Initial commit"

    result = run_command(
        ["git", "commit", "-m", commit_message, "-m", f"Author: {git_name} <{git_email}>"],
        "提交更改"
    )

    if not result:
        print("[X] 提交失败，可能是没有更改")
        # 尝试强制提交
        print("[!] 尝试使用 --allow-empty...")
        run_command(["git", "commit", "--allow-empty", "-m", commit_message], "提交（允许空）")

    # 步骤5: 推送
    print("\n" + "="*60)
    print("步骤 5: 推送到GitHub")
    print("="*60)

    print("[!] 将使用强制推送覆盖远程main分支")
    confirm = input("确认强制推送？(yes/no): ").strip().lower()

    if confirm == "yes":
        success = run_command(
            ["git", "push", "--force", "--set-upstream", "origin", "main"],
            "强制推送到main分支"
        )

        if success:
            print("\n" + "="*60)
            print("[OK] 推送成功！")
            print("="*60)
            print(f"\n仓库地址: https://github.com/{github_username}/{repo_name}")
            print("\n下一步:")
            print("  1. 访问GitHub确认文件已上传")
            print("  2. 设置仓库描述和标签")
            print("  3. 启用GitHub Pages（可选）")
    else:
        print("\n[X] 已取消推送")

    print("\n" + "="*60)
    print("完成")
    print("="*60)

if __name__ == "__main__":
    import os
    main()
