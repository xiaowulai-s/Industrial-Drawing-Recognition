# 删除master分支指南

## 当前状态

- ✅ **本地分支**: 只有main（已删除master）
- ⚠️ **远程分支**: main + master（需要删除master）

仓库地址: https://github.com/xiaowulai-s/Industrial-Drawing-Recognition

---

## 方法1：通过GitHub网站删除（推荐）

### 步骤：

1. **访问GitHub仓库**
   ```
   https://github.com/xiaowulai-s/Industrial-Drawing-Recognition
   ```

2. **点击分支下拉菜单**
   - 在页面顶部找到 "main" 旁边的下拉箭头
   - 或者访问：https://github.com/xiaowulai-s/Industrial-Drawing-Recognition/branches

3. **找到master分支**
   - 在分支列表中找到 "master"

4. **点击删除图标**
   - 在master分支右侧有一个红色的垃圾桶图标 🗑️
   - 点击它

5. **确认删除**
   - 在弹出框中输入 "master"
   - 点击 "I understand, delete this branch"

完成！

---

## 方法2：使用GitHub Desktop

### 步骤：

1. **打开GitHub Desktop**
2. **进入仓库**: Industrial-Drawing-Recognition
3. **点击菜单**: Repository → Show in Finder（或Explorer）
4. **在GitHub网站**:
   - 点击 "Pull requests" 标签
   - 点击 "New pull request"
   - Base: `main`，Compare: `master`
   - 创建PR（可选）

5. **删除分支**:
   - 访问 https://github.com/xiaowulai-s/Industrial-Drawing-Recognition/branches
   - 找到master → 点击垃圾桶图标

---

## 方法3：使用GitHub CLI

```bash
# 1. 安装GitHub CLI
# https://cli.github.com/

# 2. 登录
gh auth login

# 3. 删除远程master分支
gh api -X DELETE /repos/xiaowulai-s/Industrial-Drawing-Recognition/git/refs/heads/master

# 4. 或者直接删除
gh repo edit xiaowulai-s/Industrial-Drawing-Recognition --delete-branch master
```

---

## 方法4：创建Pull Request然后删除

### 步骤：

1. **访问GitHub**
2. **点击 "Pull requests" 标签**
3. **点击 "New pull request"**
4. **配置PR**:
   - Base: `main`
   - Compare: `master`
5. **创建PR**
6. **Merge PR**
7. **删除master分支**（GitHub会提示）

---

## 方法5：使用API（需要Token）

```bash
# 1. 创建Personal Access Token
# 访问: https://github.com/settings/tokens
# 勾选 repo 权限

# 2. 使用curl删除
curl -X DELETE \
  https://api.github.com/repos/xiaowulai-s/Industrial-Drawing-Recognition/git/refs/heads/master \
  -H "Authorization: token YOUR_TOKEN" \
  -H "Accept: application/vnd.github.v3+json"

# 3. 验证
curl https://api.github.com/repos/xiaowulai-s/Industrial-Drawing-Recognition/branches
```

---

## 推荐方案

**最简单的方法**：使用方法1（GitHub网站）

1. 访问：https://github.com/xiaowulai-s/Industrial-Drawing-Recognition/branches
2. 找到master
3. 点击垃圾桶图标 🗑️
4. 确认删除

**耗时**: 10秒

---

## 删除后验证

访问：https://github.com/xiaowulai-s/Industrial-Drawing-Recognition/branches

应该只看到：
- ✅ main

不应该看到：
- ❌ master

---

## 防止GitHub创建master分支

### 设置默认分支

1. **访问仓库设置**
   ```
   https://github.com/xiaowulai-s/Industrial-Drawing-Recognition/settings
   ```

2. **找到 "Default branch"**
   - 选择 "main"
   - 点击 "Update"

3. **删除master后设置**
   - GitHub通常会自动设置main为默认

---

## 常见问题

### Q1: 为什么还有master分支？

A: GitHub默认创建master分支，或者之前推送时包含了master。

### Q2: 删除master会影响代码吗？

A: 不会。代码已经在main分支，删除master只是删除分支引用。

### Q3: 可以恢复删除的master吗？

A: 可以，在30天内可以恢复：
```bash
# 找到master的最后commit
git reflog

# 恢复
git checkout -b master <commit-hash>
git push origin master
```

### Q4: 为什么GitHub推荐删除master？

A: industry standard已经改为使用main作为默认分支名。

---

## 快速命令（如果使用GitHub CLI）

```bash
# 登录
gh auth login

# 删除master
gh api -X DELETE /repos/xiaowulai-s/Industrial-Drawing-Recognition/git/refs/heads/master

# 验证
gh repo view xiaowulai-s/Industrial-Drawing-Recognition --json defaultBranchRef
```

---

**推荐**: 使用方法1（GitHub网站），最简单直接！

**链接**: https://github.com/xiaowulai-s/Industrial-Drawing-Recognition/branches
