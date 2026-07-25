# GitHub推送配置

## 需要的信息

你的GitHub用户名和邮箱用于提交记录。

## 临时配置（用于测试）

```bash
git config user.name "xiaowulai"
git config user.email "xiaowulai@github.com"
```

## 正式配置（推荐）

使用你的真实GitHub信息：

```bash
git config user.name "你的GitHub用户名"
git config user.email "你的GitHub邮箱"
```

## 检查配置

```bash
git config user.name
git config user.email
```

## 修改配置

如果配置错了，可以重新设置：

```bash
git config user.name "新的用户名"
git config user.email "新的邮箱"
```
