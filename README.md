# Python 3.15 学习手册 + taskman 实战项目

> 修订版：工具链已改为 **uv 主线**（第 1、4 章），venv + pip 降为底层原理与内网降级方案（1.7 节）。

## 包内容

| 文件/目录 | 说明 |
|---|---|
| `Python3.15学习手册.md` | 6 章循序渐进手册：uv 环境配置 → 基础语法 → 进阶特性 → 工程化 → 实战项目 → 附录。每行代码均有中文注释，章首附官方文档链接 |
| `taskman/` | 手册第 5 章的实战项目：零第三方依赖的待办事项 CLI，含 7 个单元测试，开箱即跑 |

> 验证说明：手册示例在 Python 3.13.2 上全部实测通过；uv 命令用 uv 0.14.0 实测（init/add/lock/tree/run/build 等），仅实际装包环节与 `uv python install` 的安装收尾因本机安全策略限制未走完（下载已验证成功，你自己的终端不受此限制），已按官方文档编写并标注；3.9 节「3.15 专属新特性」需 3.15 解释器，已对照官方 What's New 编写并标注。

## 在 Mac 上快速开始

```bash
# 1) 装 uv（手册主线工具，≈ pnpm + nvm 合体）
brew install uv

# 2) 装最新 Python 并跑手册示例
uv python install 3.15
uv run --python 3.15 python hello.py

# 3) 实战项目（零依赖，两种方式任选）
cd taskman
# 方式一：免安装直接跑
PYTHONPATH=src python3 -m unittest discover -s tests -v   # 跑测试
PYTHONPATH=src python3 -m taskman add "试试我"             # 试用 CLI
# 方式二：uv 安装成正式命令
uv sync && uv run taskman --help
```

## 上传到自己的 GitHub（私有仓库）

1. 在 https://github.com/new 创建私有仓库，例如 `python-learning`（不要勾选初始化 README）。
2. 在解压目录执行：

```bash
git init                          # 初始化 git 仓库
git add .                         # 暂存全部文件
git commit -m "Python 3.15 学习手册与 taskman 项目"   # 提交
git branch -M main                # 主分支命名为 main
git remote add origin git@github.com:你的用户名/python-learning.git   # 关联远程仓库（SSH 方式）
git push -u origin main           # 推送
```

> 若未配置 SSH key，可改用 HTTPS 地址 `https://github.com/你的用户名/python-learning.git`，推送时按提示登录。
