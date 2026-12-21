# Python 3.15 学习手册：从环境配置到实战项目

> **目标版本**：Python 3.15.3（2026-12-08 发布，当前最新稳定版，已在 python.org 官网核实）
> **编写日期**：2026-12-21（修订：工具链改为 uv 主线）
> **读者假设**：你有编程基础（熟悉 JavaScript/TypeScript/Node.js），零 Python 基础。手册中会大量使用 Node 生态做对照。
> **代码约定**：所有示例代码逐行注释；标注「可直接运行」的示例均为完整脚本，保存为 `.py` 文件后 `python 文件名.py` 即可运行。
> **验证说明**：本手册编写机安装的是 Python 3.13.2。全部 24 个独立示例脚本、实战项目 taskman 的 7 个测试用例及完整 CLI 命令序列均已在本机实际运行验证通过，且语法向前兼容 3.15。uv 命令使用 uv 0.14.0（2026-12-17 发布）实测：`init` / `add --frozen` / `lock`（真实解析 requests 及全部间接依赖）/ `tree` / `run` / `build`（产出 wheel+sdist）/ `pip install --dry-run` 全部通过；`uv add`/`uv sync` 的**实际装包环节**因本机安全策略拦截 uv 的内部文件替换操作未能实测；`uv python install 3.15` 实测下载与解压成功，仅安装收尾的目录替换被同一安全策略拦截（用户自己的终端不受此限制，可直接运行）——相关命令按 uv 官方文档编写并已标注。仅第 3.9 节「Python 3.15 专属新特性」中的代码需要 3.15+ 解释器（内容对照官方 What's New 文档编写，本机无法运行验证，已明确标注）。实战项目已组装为随附的 `taskman/` 目录，开箱即跑。

---

## 目录

- 第 1 章 环境配置：uv 安装、Python 版本管理、项目工作流、编辑器、底层原理与内网降级
- 第 2 章 基础语法：类型、字符串、控制流、容器、函数、模块、异常、文件
- 第 3 章 进阶特性：面向对象、类型提示、生成器、装饰器、并发、3.15 新特性
- 第 4 章 工程化：项目结构、依赖管理、代码质量、测试、日志、打包发布
- 第 5 章 实战项目：taskman —— 一个完整的待办事项命令行工具
- 第 6 章 附录：学习路线、官方文档索引、Node↔Python 对照总表、常见错误

---

## 第 0 章 开始之前：官方文档地图

学 Python 和学 Node 一样，**官方文档是第一手资料**，中文教程/博客经常滞后或出错。先把这张地图收藏：

| 文档 | 地址 | 用途 | Node 对照 |
|---|---|---|---|
| 官方教程 Tutorial | https://docs.python.org/3/tutorial/ | 系统入门，本手册第 2、3 章与其章节对应 | MDN 入门教程 |
| 标准库参考 Library Reference | https://docs.python.org/3/library/ | 每个内置模块的 API 细节，查得最多 | Node.js API 文档 |
| 语言参考 Language Reference | https://docs.python.org/3/reference/ | 语法本身的精确定义（缩进、求值规则等） | ECMAScript 规范 |
| 3.15 新特性 What's New | https://docs.python.org/3/whatsnew/3.15.html | 本手册版本依据 | Node 各版本 Changelog |
| uv 官方文档 | https://docs.astral.sh/uv/ | 第 1、4 章工具链主线依据 | pnpm 文档 |
| Windows 安装指南 | https://docs.python.org/3/using/windows.html | 第 1 章备选安装方式依据 | — |
| venv 虚拟环境 | https://docs.python.org/3/library/venv.html | 1.7 节底层原理依据 | — |
| 打包用户指南 | https://packaging.python.org/ | 第 4 章依据（PyPA 官方维护） | npm 文档 |
| PEP 索引 | https://peps.python.org/ | 每个语言特性的设计提案（如 PEP 810 懒导入） | TC39 提案仓库 |
| 中文翻译（可能滞后） | https://docs.python.org/zh-cn/3/ | 英文吃力时对照看 | — |

**版本节奏**：Python 每年 10 月发一个大版本（3.14 → 2025-10，3.15 → 2026-10），每个版本维护 5 年。3.15 的支持期到 2031-10（见 PEP 790）。`docs.python.org/3/` 永远指向最新稳定版文档，查旧版本用 `docs.python.org/3.13/` 这种形式。

**Python 与 Node 的心智模型差异（先记住这 5 条）**：

1. **缩进即语法**。Python 没有 `{}` 和 `;`，用 4 空格缩进划分代码块，缩进错了直接报 `IndentationError`。
2. **同步为主**。Python 默认同步执行，没有 Node 那种「一切皆回调/事件循环」的包袱；异步（asyncio）是可选的，第 3.8 节讲。
3. **标准库巨大**。文件、JSON、CSV、HTTP、SQLite、压缩、日期……全部内置，不像 Node 很多能力要装第三方包。
4. **一个解释器全局共享，靠虚拟环境隔离项目**。Node 的 `node_modules` 天然按项目隔离；Python 默认把包装到全局，所以**每个项目必须有虚拟环境**——本手册用 uv 自动管理这件事（1.5 节），原理见 1.7 节。这是新手第一大坑。
5. **命名风格**：变量/函数用 `snake_case`（不是 camelCase），类用 `PascalCase`，常量用 `UPPER_SNAKE`。官方风格指南 PEP 8：https://peps.python.org/pep-0008/

---

## 第 1 章 环境配置

> 官方依据：https://docs.astral.sh/uv/ （uv 工具链主线）、https://docs.python.org/3/using/windows.html （Windows 备选安装）、https://docs.python.org/3/tutorial/interpreter.html （解释器）
> 本章主线：**先装 uv，再用 uv 管 Python 版本和项目依赖**——就像 Node 世界先装 pnpm/nvm，而不是裸用 npm。venv + pip 是 uv 自动化掉的底层机制，放在 1.7 节讲原理兼作内网降级方案。

### 1.1 安装 uv（第一个要装的工具）

`uv` 是 Rust 写的新一代 Python 包/项目管理器（Astral 出品，和 Ruff 同门），一个工具取代 pip + venv + pyenv + pip-tools + pipx 的组合，速度快 10~100 倍。**对照关系：uv ≈ pnpm + nvm + npx 的合体**。它是独立二进制，本身不依赖 Python。

**Windows 安装（三选一）**：

```powershell
# 方式 A：winget（Windows 自带包管理器，外网环境推荐）
winget install --id=astral-sh.uv -e

# 方式 B：官方安装脚本（外网环境；下载走 GitHub，公司内网会被墙）
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 方式 C：pip 安装（内网推荐！uv 在 PyPI 上发布了 wheel，走国内镜像即可，本机实测可行）
# 前提：机器上已有任意 Python（你的机器有 3.13.2）
python -m pip install uv -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**Mac 安装（回家用）**：

```bash
# 方式 A：Homebrew（推荐）
brew install uv

# 方式 B：官方安装脚本
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**验证与升级**：

```powershell
# 查看版本（本手册编写时最新为 0.14.0，2026-12-17 发布）
uv --version

# 升级：官方脚本/winget 装的用 self update；pip 装的用 pip 升级
uv self update
# 或：python -m pip install -U uv -i https://pypi.tuna.tsinghua.edu.cn/simple
```

> **本机现状提示**：你机器上原来有 uv 0.1.26（2024 年早期版本，没有 `init/add/sync` 等新命令）。本次修订已用方式 C 装了 0.14.0 并实测。注意 `uv self update` 只对官方安装脚本装的版本有效，pip 渠道装的要用 pip 升级。

### 1.2 安装 Python：uv 管理（推荐）或官方安装包

**方式 A：uv 管理多版本（推荐，≈ nvm）**

```powershell
# 安装指定版本的 Python（uv 下载独立构建版，不污染系统；≈ nvm install 22）
# 下载源在 GitHub，内网可能受限（编写机实测下载成功）；失败就用系统已有版本，见下方说明
uv python install 3.15

# 列出已安装/可用的版本（≈ nvm ls）
uv python list --only-installed

# 给当前项目钉住版本：写入 .python-version 文件（≈ .nvmrc）
uv python pin 3.13
```

> uv 会**自动发现系统里已有的 Python**（你的 3.13.2 就能直接被 uv 使用），所以内网装不了新版本也不影响本手册学习——项目里用 `uv python pin 3.13` 或 `uv init --python 3.13` 指定即可。想体验 3.15 新特性，回家在 Mac 上 `uv python install 3.15`。

**让 `python` 命令全局可用（macOS/Linux 常见坑）**：uv 装的 Python 默认**不进 PATH**（有意设计，不干扰系统自带 Python），所以装完直接敲 `python --version` 会报 `command not found`。解决办法：

```bash
# 让 uv 在 ~/.local/bin 生成 python / python3 命令（已装过 3.15 也会补上命令）
uv python install 3.15 --default

# brew 装的 uv 通常没把 ~/.local/bin 加进 PATH，补一行到 zsh 配置
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc

python --version   # Python 3.15.3
```

不想改全局的话，在项目里用 `uv run python xxx.py` 也完全可以（自动用项目钉住的版本），这也是日常更推荐的方式。

**方式 B：官方安装包（Windows 备选）**

Python 3.15 起，Windows 官方推荐用 **Python Install Manager（安装管理器）** 管理多版本：

1. 打开 https://www.python.org/downloads/ ，下载 "Python install manager"（也可从 Microsoft Store 搜 "Python Install Manager"）。
2. 安装后在 PowerShell 中执行：

```powershell
# 安装最新的 Python 3.15（py 是安装管理器提供的启动器命令）
py install 3.15

# 列出本机已安装的所有 Python 版本（对照 nvm ls）
py list

# 用指定版本运行脚本（对照 nvm use 的效果，但按次指定，不改全局）
py -3.15 hello.py
```

或者下载 "standalone installer for Python 3.15.3"（64-bit）传统安装包，运行安装器时**务必勾选 "Add python.exe to PATH"**，选 "Install Now"。

**验证安装**（新开一个终端窗口再执行，让 PATH 生效）：

```powershell
# 查看版本，应输出 Python 3.15.3（或你安装的版本）
python --version

# 查看解释器可执行文件的完整路径（排查"装哪了/用的哪个"）
python -c "import sys; print(sys.executable)"
```

**常见安装问题**：

| 现象 | 原因与解决 |
|---|---|
| `python` 命令打开 Microsoft Store | Windows 的"应用执行别名"占位符在捣乱。设置 → 应用 → 高级应用设置 → 应用执行别名，关闭 `python.exe`/`python3.exe` 两项；或改用 `py` 命令 |
| `'python' 不是内部或外部命令` | 安装时没勾 PATH。重新运行安装器选 Modify 勾上，或改用 `py` |
| macOS `zsh: command not found: python` | uv 装的 Python 默认不进 PATH。按上文"让 `python` 命令全局可用"操作，或项目里用 `uv run python` |
| 公司内网装包超时 | 见 1.5/1.7 节镜像配置；纯标准库示例（本手册绝大部分）不需要联网装包 |

### 1.3 第一个程序与运行方式

新建文件 `hello.py`（用任意编辑器，UTF-8 编码保存）：

```python
# 示例：第一个 Python 程序（可直接运行：python hello.py）
# 第 1 行：调用内置函数 print，把字符串输出到标准输出（对照 console.log）
print("Hello, Python 3.15!")
# 第 2 行：print 可以接收多个参数，默认用空格连接后输出
print("1 + 1 =", 1 + 1)
# 第 3 行：f-string 格式化字符串（对照 JS 模板字符串 `...${}`），3.6+ 支持
name = "Glodon"          # 定义变量：不需要 let/const/var，直接赋值即创建
print(f"你好, {name}")   # f"..." 中的 {name} 会被替换为变量的值
```

运行与预期输出：

```powershell
python hello.py
# Hello, Python 3.15!
# 1 + 1 = 2
# 你好, Glodon
```

**四种运行方式**（对照 Node）：

```powershell
python hello.py        # 运行脚本文件（对照 node hello.js）
python                 # 进入交互式解释器 REPL，逐行执行（对照 node 无参数）
python -c "print(6*7)" # 直接执行一段代码字符串（对照 node -e "..."）
python -m http.server  # 以模块方式运行标准库的 HTTP 服务器（对照 npx 跑工具）
```

> 在 uv 项目里（1.5 节起），统一用 `uv run python hello.py`——它自动使用项目的虚拟环境和依赖，**不需要手动激活环境**（对照 `pnpm exec node hello.js`）。

> **REPL 提示**：3.13 起官方 REPL 全新升级（彩色提示符、多行编辑、F1 帮助、粘贴模式 F3），3.15 的 `python --help` 也带彩色。输入 `exit()` 或 Ctrl+Z 回车退出。REPL 里输入 `_` 代表上一次表达式的结果。

### 1.4 解释器、字节码与 `__pycache__`

Python 是「编译到字节码 + 虚拟机解释执行」的语言：`.py` 源码先被编译成字节码，再由 CPython 虚拟机执行。导入模块时字节码会缓存到 `__pycache__/` 目录（`.pyc` 文件），下次导入更快。

- `__pycache__/` 相当于构建缓存，**应加入 `.gitignore`**，不要提交。
- 不需要像 TS 那样手动 `tsc` 编译，运行 `python xxx.py` 时自动完成。
- 3.13 起提供实验性 JIT 编译器，3.15 继续增强（官方 What's New「Upgraded experimental JIT compiler」一节），普通用户无感知。

### 1.5 uv 项目工作流（本章核心）

> 官方依据：https://docs.astral.sh/uv/guides/projects/
> 心智对照：`uv init` ≈ pnpm init，`uv add` ≈ pnpm add，`uv run` ≈ pnpm exec，`uv sync` ≈ pnpm install --frozen-lockfile，`uv.lock` ≈ pnpm-lock.yaml。

**完整工作流**（以下命令中 init/add --frozen/lock/tree/run/build 已在本机 uv 0.14.0 实测）：

```powershell
# 1) 初始化项目：生成 pyproject.toml、main.py、README.md、.python-version
#    --python 3.13 指定用系统已有的 3.13（内网下载不了 3.15 时的写法；外网可写 3.15）
uv init demo --python 3.13
cd demo

# 2) 添加运行时依赖：一条命令自动做四件事——
#    创建 .venv 虚拟环境 + 写入 pyproject.toml + 生成/更新 uv.lock + 安装进 .venv
uv add requests

# 3) 添加开发依赖（写入 [dependency-groups] dev，≈ devDependencies）
uv add --dev pytest ruff

# 4) 运行：自动确保环境与锁文件一致，然后在项目环境里执行（不用激活！）
uv run python main.py
uv run pytest               # 跑项目内安装的 pytest

# 5) 换机器/拉代码后还原环境（按 uv.lock 精确安装，≈ pnpm install --frozen-lockfile）
uv sync

# 6) 查看依赖树（排查"这个包是谁带进来的"，≈ pnpm why）
uv tree

# 7) 移除依赖（自动更新 pyproject.toml + uv.lock + 环境）
uv remove requests

# 8) 升级锁文件中的依赖版本（在 pyproject 声明的范围内取最新）
uv lock --upgrade
```

**本机实测输出示例**（`uv tree`，requests 的完整间接依赖一目了然）：

```text
demo v0.1.0
├── requests v2.34.2
│   ├── certifi v2026.11.20
│   ├── charset-normalizer v3.5.3
│   ├── idna v3.22
│   └── urllib3 v2.8.1
├── pytest v9.2.0 (group: dev)
└── ruff (group: dev)
```

**内网镜像配置**（uv 默认源是 pypi.org，内网直连会超时）：

```powershell
# PowerShell：设置当前会话的默认源为清华镜像（写进 $PROFILE 可永久生效）
$env:UV_DEFAULT_INDEX = "https://pypi.tuna.tsinghua.edu.cn/simple"

# cmd.exe：set UV_DEFAULT_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple
# Mac/Linux：export UV_DEFAULT_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple
# 公司有内部 PyPI 代理时，把 URL 换成内部地址即可
```

**要点**：

- `.venv/` 由 uv 自动创建和管理，**加入 `.gitignore`，不提交**（和 node_modules 一样）；`pyproject.toml` 和 `uv.lock` **要提交**。
- 永远用 `uv run xxx` 代替「激活环境再跑」——uv 每次运行前自动校验环境，不会忘激活、不会装错地方。
- 删除环境重来：删掉 `.venv` 目录后 `uv sync` 即可完整重建，无副作用。
- `uv add`/`uv sync` 的实际装包环节在本机被安全策略拦截未能实测（命令语义按官方文档编写）；`uv python install` 实测下载成功、收尾被同一策略拦截。你自己的终端不受此限制，两类命令均可直接运行。

### 1.6 VS Code 配置

1. 安装扩展：**Python**（Microsoft 出品，自带 Pylance 语言服务器，提供补全/跳转/类型检查）。
2. 打开项目文件夹后，`Ctrl+Shift+P` → 输入 `Python: Select Interpreter` → 选择 `.venv` 里的那个解释器（uv 创建的也是标准 `.venv`，VS Code 自动识别）。之后 VS Code 的终端会自动激活环境，调试也用它。
3. 按 F5 调试：首次会让你选 "Python File"，等价于生成如下 `.vscode/launch.json`：

```jsonc
// .vscode/launch.json —— VS Code 调试配置（jsonc 支持注释）
{
  "version": "0.2.0",            // 调试配置格式版本，固定值
  "configurations": [            // 调试配置列表，可配多套
    {
      "name": "Python: 当前文件", // 显示在调试下拉框里的名字
      "type": "debugpy",         // 使用 Python 官方调试器 debugpy
      "request": "launch",       // launch=启动新进程调试（attach=附加到已有进程）
      "program": "${file}",      // 调试目标=当前打开的文件
      "console": "integratedTerminal" // 在集成终端里运行（可交互输入）
    }
  ]
}
```

4. 推荐设置（`.vscode/settings.json`）：保存时自动格式化、开启类型检查提示：

```jsonc
// .vscode/settings.json —— 项目级编辑器设置
{
  "python.analysis.typeCheckingMode": "basic", // Pylance 基础类型检查（对照 TS 的 checkJs）
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff", // 用 Ruff 扩展格式化（需安装 Ruff 扩展，见第 4 章）
    "editor.formatOnSave": true,                     // 保存即格式化（对照 Prettier）
    "editor.tabSize": 4                              // Python 官方风格：4 空格缩进（PEP 8）
  }
}
```

### 1.7 底层原理与内网降级：venv + pip

> 官方依据：https://docs.python.org/3/library/venv.html 、https://pip.pypa.io/en/stable/
> 定位：uv 帮你自动化掉的底层机制。**懂原理**（排查环境问题必备）+ **降级方案**（内网装不了 uv 时用）。日常开发请回到 1.5 节的 uv 工作流。

**为什么需要虚拟环境**：`pip install` 默认把包装进全局解释器目录，所有项目共享——A 项目要 `requests 2.28`、B 项目要 `requests 2.32` 就冲突了。虚拟环境 = 给每个项目复制一套独立的「解释器入口 + 包目录」。uv 的 `.venv` 就是标准 venv，只是创建/激活/安装全被自动化了。

**手动 venv 全流程**（uv 不可用时的降级路线）：

```powershell
cd my-project                          # 进入项目目录
python -m venv .venv                   # 创建虚拟环境（uv 内部做的第一件事）
.venv\Scripts\Activate.ps1             # 激活（PowerShell）；命令行前出现 (.venv) 前缀
# cmd.exe 用 .venv\Scripts\activate.bat；Git Bash 用 source .venv/Scripts/activate
# Mac/Linux 用 source .venv/bin/activate
# PowerShell 报"禁止运行脚本"时先执行（只需一次）：
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
python -c "import sys; print(sys.executable)"  # 验证：路径应指向项目内 .venv
python -m pip install requests         # 此时装包只进 .venv，不污染全局
deactivate                             # 退出虚拟环境
```

**pip 基本命令**（对照 npm；uv 的 `uv pip` 子命令完全兼容这些写法）：

```powershell
python -m pip install requests         # 安装（≈ npm install xxx）
python -m pip install "requests==2.32.3"  # 指定版本（注意 Python 用 ==）
python -m pip freeze > requirements.txt   # 导出依赖快照（简易锁文件）
python -m pip install -r requirements.txt # 按清单还原（≈ npm ci）
python -m pip uninstall requests       # 卸载
python -m pip list                     # 查看已安装
```

> **为什么写 `python -m pip` 而不是直接 `pip`**：`-m pip` 保证用的是「当前这个 python」对应的 pip，多版本/多虚拟环境下不会装错地方。这是官方推荐写法。

**pip 镜像配置**（内网必配）：

```powershell
# 把清华镜像设为全局默认源（写入用户级 pip 配置，一次配置永久生效）
python -m pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

> 如果公司内网连国内公网镜像也不通，需要问运维要**企业内部 PyPI 代理地址**（类似 npm 的 verdaccio 私服），把 URL 换成内部地址即可（uv 同样适用）。本手册的通用示例与实战项目**只用标准库，零第三方依赖**，不装包也能全部跑通。

### 1.8 本章检查清单

- [ ] `uv --version` 能输出版本号（内网用 pip 渠道安装）
- [ ] `python --version` 能输出版本号
- [ ] 能运行 `hello.py` 并看到输出
- [ ] 会 `uv init` / `uv add` / `uv run` / `uv sync` 四件套
- [ ] 知道 `pyproject.toml` + `uv.lock` 要提交、`.venv/` 不提交
- [ ] 理解 venv 隔离原理，内网会降级到手动 venv + pip + 镜像
- [ ] VS Code 选对了项目 `.venv` 解释器
- [ ] `.gitignore` 里写了 `.venv/` 和 `__pycache__/`

---
## 第 2 章 基础语法

> 官方依据：https://docs.python.org/3/tutorial/introduction.html 至 https://docs.python.org/3/tutorial/errors.html （教程第 3~8 章）
> 本章每个示例都是完整可运行脚本，逐行注释。建议边读边敲，改改参数看输出变化。

### 2.1 变量与基本类型

> 官方依据：https://docs.python.org/3/library/stdtypes.html

```python
# 示例：基本类型一览（可直接运行）
# Python 是动态类型语言：变量无需声明类型，赋值即创建（和 JS 一样，但没有 let/const）

age = 30                    # int 整数：任意精度，不会像 JS Number 那样超过 2^53 丢精度
price = 19.99               # float 浮点数：IEEE 754 双精度，和 JS Number 相同
is_active = True            # bool 布尔：注意首字母大写（True/False，不是 true/false）
name = " CIMCube "          # str 字符串：单双引号等价，没有 JS 那种反引号字符串（用 f-string）
nothing = None              # NoneType：表示"空"，对照 JS 的 null（Python 没有 undefined）

# type() 查看任意对象的类型（对照 typeof，但返回的是类型对象）
print(type(age))            # <class 'int'>
print(type(price))          # <class 'float'>
print(type(is_active))      # <class 'bool'>
print(type(name))           # <class 'str'>
print(type(nothing))        # <class 'NoneType'>

# 大整数用下划线分隔提高可读性（JS 也支持 1_000_000）
big = 1_000_000_000         # 就是 10 亿，下划线只是视觉分隔
print(big * big)            # 1000000000000000000 —— 精确！JS 里这已经丢精度了

# 类型转换：用类型名作为函数（对照 Number()/String()/Boolean()）
print(int("42"))            # 42：字符串转整数
print(int(3.99))            # 3：浮点转整数是"向零截断"，不是四舍五入！
print(float("3.14"))        # 3.14：字符串转浮点
print(str(42))              # "42"：数字转字符串
print(bool(0))              # False：0、0.0、""、空容器、None 都是"假值"
print(bool("False"))        # True：非空字符串都是真值（哪怕内容是 "False"）

# 多重赋值与交换（Python 特色，JS 需要解构或临时变量）
a, b = 1, 2                 # 同时给两个变量赋值（右边先打包成元组再解包）
a, b = b, a                 # 一行交换两个变量
print(a, b)                 # 2 1

# 变量命名规则：字母/下划线开头，区分大小写；官方风格用 snake_case（PEP 8）
user_name = "liuh"          # 推荐：snake_case
# userName = "liuh"         # 能运行，但不符合 Python 社区风格
```

**要点**：`isinstance(x, int)` 用于判断类型（比 `type(x) == int` 更推荐，支持继承关系）；`int` 无精度上限是 Python 做数值计算的天然优势。

### 2.2 字符串与 f-string

> 官方依据：https://docs.python.org/3/tutorial/introduction.html#strings 、https://docs.python.org/3/library/string.html#formatstrings

```python
# 示例：字符串操作（可直接运行）
s = "Hello, Python"         # 单双引号完全等价，按内容选（含单引号就用双引号包）

# --- 索引与切片（和 JS 的 at()/slice() 类似，但语法是方括号） ---
print(s[0])                 # H：索引从 0 开始
print(s[-1])                # n：负索引从末尾数，-1 是最后一个字符
print(s[0:5])               # Hello：切片 [起:止)，含头不含尾（对照 slice(0,5)）
print(s[7:])                # Python：省略止=到末尾
print(s[:5])                # Hello：省略起=从头开始
print(s[::-1])              # nohtyP ,olleH：步长 -1 = 反转字符串（惯用写法）

# --- 常用方法（字符串不可变，所有方法都返回新字符串，对照 JS） ---
print(s.upper())            # HELLO, PYTHON（对照 toUpperCase）
print(s.lower())            # hello, python
print(s.replace("Python", "3.15"))  # Hello, 3.15（对照 replace，但默认替换全部）
print(s.split(", "))        # ['Hello', 'Python']：按分隔符切成列表（对照 split）
print("-".join(["a", "b", "c"]))    # a-b-c：用分隔符连接列表（注意：JS 是 arr.join，Python 反过来）
print("  pad  ".strip())    # pad：去两端空白（对照 trim）
print(s.startswith("Hello"))# True：前缀判断（对照 startsWith）
print(s.find("Python"))     # 7：子串位置，找不到返回 -1（对照 indexOf）
print(len(s))               # 12：长度是内置函数 len()，不是 .length 属性

# --- f-string 格式化（3.6+，对照 JS 模板字符串） ---
name, score = "小明", 95.5678   # 多重赋值
print(f"{name} 得了 {score} 分")        # 小明 得了 95.5678 分：{} 内放任意表达式
print(f"{score:.2f}")                   # 95.57：:.2f 表示保留两位小数（格式说明符）
print(f"{1234567:,}")                   # 1,234,567：千分位分隔
print(f"{42:>10}")                      # '        42'：右对齐占 10 列（< 左对齐，^ 居中）
print(f"{0.85:.1%}")                    # 85.0%：百分比格式
print(f"{name=}")                       # name='小明'：= 调试语法，自动打印"变量名=值"（3.8+）

# --- 三引号多行字符串（对照 JS 反引号多行） ---
poem = """第一行
第二行"""                    # 三引号内可以直接换行，无需 \n
print(poem)                 # 输出两行

# --- 编码：Python 3 字符串天生 Unicode（和 JS 一样） ---
cn = "中文"                  # 直接写中文，源码默认 UTF-8
print(len(cn))              # 2：len 数的是字符数不是字节数
print(cn.encode("utf-8"))   # b'\xe4\xb8\xad\xe6\x96\x87'：encode 得到 bytes（字节串）
print(b'\xe4\xb8\xad\xe6\x96\x87'.decode("utf-8"))  # 中文：decode 还原
# 注意：3.15 起 open() 等 I/O 默认编码就是 UTF-8（PEP 686）；旧版本在 Windows 上
# 默认是 GBK！所以跨版本代码请始终显式写 encoding="utf-8"（见 2.11 节）。
```

### 2.3 运算符

> 官方依据：https://docs.python.org/3/reference/expressions.html#operator-precedence

```python
# 示例：运算符（可直接运行）
# --- 算术 ---
print(7 / 2)                # 3.5：单斜杠永远是浮点除法（JS 相同）
print(7 // 2)               # 3：双斜杠是整除（向下取整），JS 要 Math.floor
print(7 % 2)                # 1：取余
print(2 ** 10)              # 1024：幂运算（JS 是 2**10 或 Math.pow，Python 只有 **）

# --- 比较：可以链式写（Python 特色） ---
x = 5                       # 定义测试变量
print(1 < x < 10)           # True：链式比较，等价 1<x and x<10（JS 不能这样写！）
print(x == 5)               # True：相等判断用 ==（Python 没有 ===，因为不做隐式类型转换）
print("5" == 5)             # False：字符串和数字永远不相等，不会像 JS 那样隐式转换

# --- 逻辑：用英文单词，不是 && || ! ---
print(True and False)       # False：与（对照 &&）
print(True or False)        # True：或（对照 ||）
print(not True)             # False：非（对照 !）
# and/or 也返回操作数本身（短路求值），可当"默认值"用：
nickname = "" or "匿名"      # "匿名"：空串为假，取右边（对照 JS 的 || 默认值写法）

# --- 成员与身份 ---
print("py" in "python")     # True：in 判断包含（对照 includes）
print(3 in [1, 2, 3])       # True：列表成员判断
print(3 not in [1, 2])      # True：取反形式
a = [1, 2]                  # 创建列表 a
b = [1, 2]                  # 创建内容相同的另一个列表 b
print(a == b)               # True：== 比较"值"
print(a is b)               # False：is 比较"是否同一个对象"（引用身份）
# is 的正确用途：判断 None。永远写 x is None，不写 x == None
print(None is None)         # True

# --- 海象运算符 :=（3.8+，PEP 572）：在表达式内部赋值 ---
data = [1, 2, 3, 4, 5]      # 测试数据
if (n := len(data)) > 3:    # 先把 len(data) 赋给 n，再判断 n>3，避免调用两次
    print(f"列表有 {n} 个元素，超过 3 个")  # 列表有 5 个元素，超过 3 个
```

### 2.4 输入与输出

> 官方依据：https://docs.python.org/3/library/functions.html#print 、https://docs.python.org/3/library/functions.html#input

```python
# 示例：输入输出（可直接运行；input 那行会等你在终端输入）
# print 的完整签名：print(*objects, sep=' ', end='\n', file=sys.stdout)
print("a", "b", "c")            # a b c：多参数默认空格分隔
print("a", "b", sep="-")        # a-b：sep 自定义分隔符
print("不换行", end="")          # end="" 取消末尾换行
print("→接在后面")               # 输出：不换行→接在后面

# input() 从标准输入读一行，返回的永远是 str（对照 Node readline）
answer = input("请输入你的名字: ")   # 阻塞等待用户输入（Python 默认同步，没有回调）
print(f"你好, {answer}!")           # 用输入的内容打招呼
# 需要数字时必须显式转换：
# num = int(input("年龄: "))        # 取消注释可体验：输入非数字会抛 ValueError
```

### 2.5 控制流：if / match / for / while

> 官方依据：https://docs.python.org/3/tutorial/controlflow.html

```python
# 示例：控制流（可直接运行）
# --- if/elif/else：注意冒号 + 缩进，没有括号和花括号 ---
score = 85                      # 测试分数
if score >= 90:                 # 条件后写冒号，下一行缩进 4 空格进入分支
    grade = "A"                 # 分支体：缩进相同的连续行属于同一块
elif score >= 80:               # elif = else if（不是 else if 两个词）
    grade = "B"                 # 85 命中这个分支
else:                           # 兜底分支
    grade = "C"                 # 不会执行
print(grade)                    # B

# --- match/case 结构化模式匹配（3.10+，PEP 634，比 switch 强大得多） ---
command = {"action": "move", "x": 3, "y": 4}   # 用字典模拟一条指令
match command:                                  # 对 command 做模式匹配
    case {"action": "move", "x": x, "y": y}:    # 匹配字典结构，并把 x/y 绑定到变量
        print(f"移动到 ({x}, {y})")              # 移动到 (3, 4)
    case {"action": "stop"}:                    # 匹配另一种结构
        print("停止")                            # 不命中
    case _:                                     # _ 是通配符，兜底（对照 default）
        print("未知指令")                        # 不命中
# match 还能匹配类型、序列、类实例，第 3 章 OOP 后再回看官方教程 4.6 节

# --- for：Python 的 for 本质是 forEach（遍历可迭代对象），没有 C 式三段 for ---
fruits = ["苹果", "香蕉", "橙子"]   # 列表
for fruit in fruits:               # 依次取出每个元素（对照 for...of）
    print(fruit)                   # 逐行打印三种水果

# range() 生成数字序列（对照 Array.from({length:n})）
for i in range(3):                 # range(3) 产生 0,1,2（含头不含尾）
    print(i, end=" ")              # 0 1 2 （end=" " 让它们同行）
print()                            # 补一个换行

# enumerate() 同时拿下标和元素（对照 entries()）
for i, fruit in enumerate(fruits, start=1):  # start=1 让下标从 1 开始
    print(f"{i}. {fruit}")         # 1. 苹果 / 2. 香蕉 / 3. 橙子

# zip() 并行遍历多个列表（按最短的截断）
names = ["张三", "李四"]            # 姓名列表
ages = [25, 30]                    # 年龄列表
for name, age in zip(names, ages): # 每轮取一对 (name, age)
    print(f"{name}: {age}岁")      # 张三: 25岁 / 李四: 30岁

# --- while 与 break/continue ---
count = 0                          # 计数器初始化
while True:                        # 无限循环，靠 break 退出
    count += 1                     # Python 没有 ++ 运算符！自增写 += 1
    if count == 2:                 # 命中 2 时
        continue                   # 跳过本轮剩余语句（和 JS 相同）
    if count > 4:                  # 超过 4 时
        break                      # 跳出循环（和 JS 相同）
    print(count, end=" ")          # 1 3 4
print()                            # 换行

# --- 循环的 else 子句（Python 特色：循环"正常走完没被 break"才执行） ---
for n in range(2, 10):             # 找 2~9 里的因子
    if 10 % n == 0:                # 找到能整除 10 的数
        print(f"10 能被 {n} 整除")  # 10 能被 2 整除
        break                      # 找到就跳出 → else 不执行
else:                              # 只有循环没被 break 时才走这里
    print("10 是质数")              # 不会执行
```

### 2.6 容器：list / tuple / dict / set

> 官方依据：https://docs.python.org/3/tutorial/datastructures.html 、https://docs.python.org/3/library/stdtypes.html#mapping-types-dict

```python
# 示例：四大容器（可直接运行）
# --- list 列表：可变有序序列（对照 Array） ---
nums = [3, 1, 4, 1, 5]      # 字面量创建
nums.append(9)              # 尾部追加（对照 push）
nums.insert(0, 0)           # 在索引 0 插入（对照 unshift）
last = nums.pop()           # 弹出末尾元素并返回（对照 pop）
nums.remove(1)              # 删除第一个值为 1 的元素（按值删，不是按下标）
print(nums)                 # [0, 3, 4, 1, 5]
print(nums[1:3])            # [3, 4]：切片返回新列表
nums.sort()                 # 原地排序（对照 sort，但默认按数值不是按字符串！）
print(nums)                 # [0, 1, 3, 4, 5]
print(sorted(nums, reverse=True))  # [5, 4, 3, 1, 0]：sorted 返回新列表，不改原列表
print(len(nums), 3 in nums) # 5 True

# --- tuple 元组：不可变序列（JS 没有直接对应物，类似 Object.freeze 的数组） ---
point = (3, 4)              # 圆括号创建；创建后不能增删改
x, y = point                # 解包赋值（对照解构 const [x,y] = point）
print(x, y)                 # 3 4
single = (42,)              # 单元素元组必须带逗号！(42) 只是数字 42 加括号
print(len(single))          # 1
# 用途：函数返回多值、字典的键、保证数据不被误改

# --- dict 字典：键值映射（对照 Object / Map，3.7+ 保证插入序） ---
user = {"name": "小明", "age": 25}   # 字面量创建，键可以是任意可哈希对象
print(user["name"])                  # 小明：方括号取值（键不存在会抛 KeyError！）
print(user.get("email", "无"))       # 无：get 取值，不存在返回默认值（安全写法）
user["email"] = "a@b.com"            # 新增/修改键值
del user["age"]                      # 删除键
print("name" in user)                # True：判断键是否存在（对照 in 运算符）
for key, value in user.items():      # items() 同时遍历键值（对照 Object.entries）
    print(f"{key} = {value}")        # name = 小明 / email = a@b.com
print(list(user.keys()))             # ['name', 'email']：所有键
print(list(user.values()))           # ['小明', 'a@b.com']：所有值
merged = user | {"age": 30}          # | 合并字典，右边覆盖左边（3.9+，PEP 584）
print(merged)                        # {'name': '小明', 'email': 'a@b.com', 'age': 30}

# --- set 集合：无序去重（对照 Set） ---
tags = {"python", "cli", "python"}   # 花括号创建，重复自动去掉
tags.add("tutorial")                 # 添加（对照 add）
print(tags)                          # {'python', 'cli', 'tutorial'}（顺序不保证）
print("cli" in tags)                 # True：成员判断 O(1)，比列表快得多
a, b = {1, 2, 3}, {2, 3, 4}          # 两个集合
print(a & b)                         # {2, 3}：交集
print(a | b)                         # {1, 2, 3, 4}：并集
print(a - b)                         # {1}：差集（a 有 b 没有）
print(len(set([1, 1, 2, 2, 3])))     # 3：列表去重的惯用写法 set(list)

# --- 解包进阶：* 收集剩余元素（对照 JS 剩余参数 ...rest） ---
first, *rest = [1, 2, 3, 4]          # first=1，rest=[2,3,4]
print(first, rest)                   # 1 [2, 3, 4]
head, *mid, tail = [1, 2, 3, 4, 5]   # 两头各取一个，中间全收
print(head, mid, tail)               # 1 [2, 3, 4] 5
```

### 2.7 推导式（Comprehension）

> 官方依据：https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions

推导式是 Python 最有辨识度的语法：一行完成「遍历 + 变换 + 过滤」，替代 `map/filter` 链。

```python
# 示例：推导式（可直接运行）
nums = [1, 2, 3, 4, 5, 6]            # 原始数据

# 列表推导式：[表达式 for 变量 in 可迭代对象 if 条件]
squares = [n * n for n in nums]              # 每个元素平方（对照 nums.map(n=>n*n)）
evens = [n for n in nums if n % 2 == 0]      # 只留偶数（对照 filter）
even_squares = [n * n for n in nums if n % 2 == 0]  # 过滤+变换一步到位
print(squares)                       # [1, 4, 9, 16, 25, 36]
print(evens)                         # [2, 4, 6]
print(even_squares)                  # [4, 16, 36]

# 字典推导式：{键表达式: 值表达式 for ...}
square_map = {n: n * n for n in nums}        # 数字→平方的映射
print(square_map)                    # {1: 1, 2: 4, 3: 9, 4: 16, 5: 25, 6: 36}

# 集合推导式：自动去重
words = ["apple", "bat", "apple", "cat"]     # 含重复单词
lengths = {len(w) for w in words}            # 每个单词的长度，去重
print(lengths)                       # {3, 5}

# 生成器表达式：把 [] 换成 ()，惰性求值不占内存（第 3.3 节细讲）
total = sum(n * n for n in nums)     # 边生成边求和，不创建中间列表
print(total)                         # 91

# 嵌套循环推导式（读法：从左到右就是 for 的嵌套顺序）
pairs = [(x, y) for x in [1, 2] for y in ["a", "b"]]  # 双重循环
print(pairs)                         # [(1, 'a'), (1, 'b'), (2, 'a'), (2, 'b')]
```

### 2.8 函数

> 官方依据：https://docs.python.org/3/tutorial/controlflow.html#defining-functions

```python
# 示例：函数（可直接运行）
# --- 基本定义：def 名字(参数): 缩进函数体 ---
def greet(name):                     # def 声明函数（对照 function greet(name)）
    """向某人打招呼。                # 三引号文档字符串 docstring：函数的自述文档
    这是 Python 的文档惯例，help(greet) 会显示它。
    """                              # docstring 结束
    return f"你好, {name}!"          # return 返回值（不写 return 则返回 None）

print(greet("小明"))                 # 你好, 小明!
print(greet.__doc__.splitlines()[0]) # 向某人打招呼。：docstring 可在运行时读取

# --- 默认参数与关键字参数 ---
def connect(host, port=8080, *, timeout=30):  # port 有默认值；* 之后的参数必须按名传
    """模拟建立连接。timeout 是"仅关键字参数"，防止调用方传一堆位置参数看不懂。"""
    return f"{host}:{port} (超时{timeout}s)"  # 返回拼接的连接描述

print(connect("localhost"))                  # localhost:8080 (超时30s)：用默认值
print(connect("localhost", 3000))            # localhost:3000 (超时30s)：位置传参
print(connect("localhost", timeout=60))      # localhost:8080 (超时60s)：关键字传参
# connect("localhost", 3000, 60)             # 报错！timeout 在 * 后，必须写 timeout=60

# --- 可变参数 *args / **kwargs（对照 JS 的 ...rest，但分位置/关键字两种） ---
def demo(*args, **kwargs):           # args 收集多余位置参数成元组；kwargs 收集关键字参数成字典
    print("位置参数:", args)          # 元组形式
    print("关键字参数:", kwargs)      # 字典形式

demo(1, 2, mode="fast", debug=True)  # 位置参数: (1, 2) / 关键字参数: {'mode': 'fast', 'debug': True}

# --- 返回多个值（本质是返回元组+解包） ---
def min_max(numbers):                # 接收一个列表
    return min(numbers), max(numbers)  # 逗号把两个值打包成元组返回

lo, hi = min_max([3, 1, 4])          # 调用处直接解包成两个变量
print(lo, hi)                        # 1 4

# --- 经典大坑：可变默认参数 ---
def bad_append(item, box=[]):        # 错误示范：默认值 [] 在函数定义时只创建一次！
    box.append(item)                 # 每次调用共享同一个列表
    return box                       # 返回那个共享列表

print(bad_append(1))                 # [1]
print(bad_append(2))                 # [1, 2] ← 意外！上次追加的 1 还在

def good_append(item, box=None):     # 正确写法：默认值用 None
    if box is None:                  # 每次调用时判断
        box = []                     # 在函数体内新建列表，互不影响
    box.append(item)                 # 追加元素
    return box                       # 返回独立列表

print(good_append(1))                # [1]
print(good_append(2))                # [2] ← 正确

# --- lambda 匿名函数（对照箭头函数，但只能写单个表达式） ---
double = lambda x: x * 2             # 等价 def double(x): return x*2
print(double(21))                    # 42
# 主要用途：给 sorted/max 等传一次性比较规则
users = [{"name": "b", "age": 30}, {"name": "a", "age": 25}]  # 待排序数据
print(sorted(users, key=lambda u: u["age"]))  # 按 age 升序（key 指定排序依据）

# --- 作用域：函数内赋值默认创建局部变量（没有 var/let 的块级作用域概念） ---
counter = 0                          # 模块级（全局）变量
def increment():                     # 定义函数
    global counter                   # 声明要修改全局变量（不声明则下面赋值会创建局部变量）
    counter += 1                     # 修改全局 counter
increment()                          # 调用
print(counter)                       # 1
# 实践中尽量避免 global，用参数传入+返回值传出更清晰
```

### 2.9 模块与包

> 官方依据：https://docs.python.org/3/tutorial/modules.html

```python
# 示例：模块导入（可直接运行）
# --- import 的几种形式 ---
import math                          # 导入整个模块，用 math.xxx 访问（对照 import * as math）
print(math.sqrt(16))                 # 4.0：平方根
print(math.pi)                       # 3.141592653589793：圆周率常量

from math import factorial           # 只导入某个名字，直接用（对照 import { factorial }）
print(factorial(5))                  # 120：5 的阶乘

from datetime import datetime as dt  # as 起别名（对照 import { x as y }）
print(dt.now().year)                 # 当前年份（如 2026）

# --- 标准库速览：这些全部内置，无需安装 ---
import random                        # 随机数
import json                          # JSON 序列化（对照 JSON.parse/stringify）
import os                            # 操作系统接口
from pathlib import Path             # 现代路径操作（2.11 节详讲）
from collections import Counter      # 计数器

print(random.randint(1, 6))          # 掷骰子：1~6 随机整数（含两端）
print(json.dumps({"a": 1}, ensure_ascii=False))  # {"a": 1}：对象转 JSON 字符串
print(os.cpu_count())                # CPU 核心数
print(Counter("abracadabra").most_common(2))     # [('a', 5), ('b', 2)]：词频 Top2

# --- 自己的模块 ---
# 任何 .py 文件都是模块：同目录下有 utils.py，就能 import utils
# 包 = 含 __init__.py 的目录（对照 npm 包的 index.js 入口）：
#   mypkg/__init__.py
#   mypkg/core.py      →  from mypkg.core import some_func
# 第 5 章实战项目会完整演示包结构。

# --- __name__ 守卫：脚本/模块双用途的关键 ---
def main():                          # 把主逻辑放进 main 函数是惯例
    print("作为脚本运行")             # 主逻辑

if __name__ == "__main__":           # 直接 python 本文件时 __name__=="__main__"；
    main()                           # 被 import 时 __name__=="模块名"，此块不执行。
# 对照 Node 的 require.main === module 判断。每个可执行脚本都应这样写。
```

### 2.10 异常处理

> 官方依据：https://docs.python.org/3/tutorial/errors.html

```python
# 示例：异常处理（可直接运行）
# --- 基本结构 try/except/else/finally ---
def divide(a, b):                    # 定义除法函数
    try:                             # 尝试执行可能出错的代码
        result = a / b               # b=0 时抛 ZeroDivisionError
    except ZeroDivisionError:        # 捕获特定异常类型（对照 catch，但按类型过滤）
        print("除数不能为 0")         # 处理错误
        return None                  # 返回 None 表示失败
    else:                            # 没发生异常才执行（Python 特色，JS 没有）
        return result                # 返回正常结果
    finally:                         # 无论如何都执行（清理资源用，和 JS 相同）
        pass                         # pass 是空语句占位符（这里演示用，无实际操作）

print(divide(10, 2))                 # 5.0
print(divide(10, 0))                 # 除数不能为 0 → None

# --- 捕获异常对象、多种异常 ---
try:                                 # 尝试
    value = int("abc")               # 字符串转整数失败，抛 ValueError
except (ValueError, TypeError) as e: # 一个 except 捕获多种类型，as e 拿到异常对象
    print(f"转换失败: {e}")           # 转换失败: invalid literal for int() with base 10: 'abc'

# --- 主动抛出与自定义异常 ---
class ConfigError(Exception):        # 自定义异常：继承 Exception 即可（对照 extends Error）
    """配置相关错误的基类。"""        # docstring
    pass                             # 空类体，仅用作类型标记

def load_port(text):                 # 解析端口号
    port = int(text)                 # 先转整数（失败会抛 ValueError）
    if not 1 <= port <= 65535:       # 端口范围校验
        raise ConfigError(f"端口 {port} 超出范围")  # raise 主动抛出（对照 throw）
    return port                      # 校验通过返回

try:                                 # 调用并捕获
    load_port("99999")               # 超范围，抛 ConfigError
except ConfigError as e:             # 按自定义类型捕获
    print(f"配置错误: {e}")           # 配置错误: 端口 99999 超出范围

# --- 异常链：raise ... from ...（保留原始原因，排查神器） ---
try:                                 # 外层
    try:                             # 内层
        int("xyz")                   # 原始错误 ValueError
    except ValueError as e:          # 捕获原始错误
        raise ConfigError("端口配置非法") from e  # from e 把原异常挂为新异常的 __cause__
except ConfigError as e:             # 捕获包装后的异常
    print(f"{e}，根因: {e.__cause__}")  # 端口配置非法，根因: invalid literal ...

# --- ExceptionGroup 与 except*（3.11+，并发场景多个异常一起抛） ---
try:                                 # 尝试
    raise ExceptionGroup("批量错误", [ValueError("v"), TypeError("t")])  # 抛异常组
except* ValueError as eg:            # except* 按类型"筛出"组内匹配的异常
    print(f"值错误 {len(eg.exceptions)} 个")   # 值错误 1 个
except* TypeError as eg:             # 剩下的 TypeError 在这里处理
    print(f"类型错误 {len(eg.exceptions)} 个") # 类型错误 1 个
```

**要点**：Python 社区推崇 EAFP（Easier to Ask Forgiveness than Permission）——先做再捕获异常，而不是先做一堆 if 检查。捕获要**具体到异常类型**，裸 `except:` 会吞掉一切错误（包括 Ctrl+C），是反模式。

### 2.11 文件与 pathlib

> 官方依据：https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files 、https://docs.python.org/3/library/pathlib.html

```python
# 示例：文件读写（可直接运行；会在当前目录创建 demo_output 文件夹）
from pathlib import Path             # Path：面向对象的文件路径（替代字符串拼接路径）
import json                          # JSON 读写
import csv                           # CSV 读写

# --- pathlib 基础 ---
workdir = Path("demo_output")        # 创建路径对象（此时还不碰磁盘）
workdir.mkdir(exist_ok=True)         # 创建目录；exist_ok=True 表示已存在不报错
note = workdir / "note.txt"          # / 运算符拼接路径（跨平台自动用对分隔符！）
print(note.resolve())                # 打印绝对路径
print(note.name, note.suffix)        # note.txt .txt：文件名与扩展名
print(note.exists())                 # False：是否存在

# --- 写文本文件：with 语句保证自动关闭（对照 try/finally 的语法糖） ---
with open(note, "w", encoding="utf-8") as f:  # w=覆盖写；显式 encoding 是跨版本好习惯
    f.write("第一行\n")               # write 写入字符串（\n 需自己写）
    f.write("第二行\n")               # 再写一行
# with 块结束，文件自动 close，即使中途抛异常也会关

# --- 读文本文件 ---
with open(note, "r", encoding="utf-8") as f:  # r=只读（默认模式）
    content = f.read()               # read() 一次读全部内容为字符串
print(content)                       # 两行文本

with open(note, encoding="utf-8") as f:      # 省略模式默认 r
    for line in f:                   # 直接遍历文件对象=逐行读（大文件不爆内存）
        print(line.rstrip())         # rstrip 去掉行尾换行符再打印

# pathlib 快捷方法（小文件一行搞定，内部自动开关文件）
note.write_text("覆盖写入的新内容", encoding="utf-8")  # 一行写文件
print(note.read_text(encoding="utf-8"))               # 一行读文件

# --- JSON 文件（对照 fs.writeFileSync + JSON.stringify） ---
data = {"name": "taskman", "version": "1.0", "tags": ["cli", "python"]}  # 待存数据
json_path = workdir / "data.json"    # 目标路径
with open(json_path, "w", encoding="utf-8") as f:  # 打开写
    json.dump(data, f, ensure_ascii=False, indent=2)  # dump 写入文件；ensure_ascii=False 保留中文；indent 美化
loaded = json.loads(json_path.read_text(encoding="utf-8"))  # loads 从字符串解析
print(loaded["tags"])                # ['cli', 'python']

# --- CSV 文件 ---
csv_path = workdir / "scores.csv"    # 目标路径
with open(csv_path, "w", encoding="utf-8", newline="") as f:  # newline="" 防 Windows 多空行
    writer = csv.writer(f)           # 创建 CSV 写入器
    writer.writerow(["姓名", "分数"])  # 写表头
    writer.writerows([["小明", 90], ["小红", 95]])  # 批量写数据行
with open(csv_path, encoding="utf-8", newline="") as f:  # 打开读
    for row in csv.reader(f):        # 逐行解析成字符串列表
        print(row)                   # ['姓名', '分数'] / ['小明', '90'] / ...

# --- 目录遍历 ---
for p in sorted(workdir.iterdir()):  # iterdir 列出直接子项；sorted 保证顺序稳定
    print(p.name, p.stat().st_size, "字节")  # stat() 取元信息：大小等
# 递归匹配用 glob：workdir.glob("**/*.json") 找所有层级的 json 文件

print("演示完成，可手动删除 demo_output 目录")  # 提示清理
```

**要点**：
- 路径操作一律用 `pathlib.Path`，不要手拼 `"dir\\file"` 字符串（Windows/Linux 分隔符不同）。
- 文件打开一律用 `with`，永远显式 `encoding="utf-8"`（3.15 起默认就是 UTF-8，但显式写兼容旧版）。
- 模式速记：`r` 读 / `w` 覆盖写 / `a` 追加 / `x` 新建（已存在报错）；加 `b` 为二进制（`rb`/`wb`）。

---
## 第 3 章 进阶特性

> 官方依据：https://docs.python.org/3/tutorial/classes.html （教程第 9 章）及对应标准库文档
> 本章示例同样逐行注释、完整可运行（3.9 节除外，需 3.15+）。

### 3.1 面向对象

> 官方依据：https://docs.python.org/3/tutorial/classes.html 、https://docs.python.org/3/reference/datamodel.html （特殊方法）

```python
# 示例：面向对象（可直接运行）
class Animal:                        # class 声明类（对照 class Animal {}）
    """动物基类。"""                  # 类的 docstring
    kingdom = "动物界"                # 类属性：所有实例共享（对照 static 字段）

    def __init__(self, name, age):   # 构造器：创建实例时自动调用（对照 constructor）
        self.name = name             # self 是实例本身（必须显式写，对照 this 但不隐式）
        self.age = age               # 实例属性：每个实例独立
        self._energy = 100           # 单下划线前缀=约定"内部使用"（无强制私有，靠自觉）

    def speak(self):                 # 实例方法：第一个参数必须是 self
        return f"{self.name}发出声音"  # 通过 self 访问实例属性

    def __str__(self):               # 特殊方法（dunder）：定义 str()/print() 的显示
        return f"Animal({self.name}, {self.age}岁)"  # 对照 toString()

    def __repr__(self):              # 定义"开发者视角"的表示（REPL 直接回显用它）
        return f"Animal(name={self.name!r}, age={self.age!r})"  # !r 用 repr 格式化

class Dog(Animal):                   # 继承：括号里写父类（对照 extends）
    def __init__(self, name, age, breed):  # 子类构造器
        super().__init__(name, age)  # super() 调父类构造器（对照 super(...)）
        self.breed = breed           # 子类新增属性

    def speak(self):                 # 重写父类方法（无需 override 关键字）
        return f"{self.name}: 汪汪!"  # 子类版本

    @property                        # property 装饰器：把方法伪装成只读属性
    def energy(self):                # 访问 d.energy 时自动调用本方法（对照 get energy()）
        return self._energy          # 返回内部字段

    @classmethod                     # 类方法：第一个参数是类本身 cls（对照 static 工厂方法）
    def puppy(cls, name):            # 常用做"替代构造器"
        return cls(name, 0, "未知")   # 用 cls 创建实例，子类调用时 cls 是子类

    @staticmethod                    # 静态方法：不接收 self/cls，只是挂在类命名空间下的函数
    def is_puppy(age):               # 与类相关但不需要实例状态的工具函数
        return age < 1               # 判断是否幼犬

d = Dog("旺财", 3, "柴犬")            # 创建实例：不需要 new 关键字！
print(d)                             # Animal(旺财, 3岁)：print 走 __str__
print(d.speak())                     # 旺财: 汪汪!：子类重写生效
print(d.energy)                      # 100：像属性一样访问，实际执行了方法
print(Dog.puppy("豆豆"))              # Animal(豆豆, 0岁)：类方法工厂
print(Dog.is_puppy(0))               # True：静态方法
print(isinstance(d, Animal))         # True：继承链判断（对照 instanceof）
print(d.kingdom)                     # 动物界：实例能读到类属性

# --- 鸭子类型：Python 不要求显式 implements，"有这个方法就能用" ---
def make_it_speak(animal):           # 不检查类型，直接调用
    print(animal.speak())            # 任何有 speak() 的对象都行（对照 TS 的结构化类型）
make_it_speak(d)                     # 旺财: 汪汪!
```

### 3.2 dataclass：现代数据类（重点，实战项目用它）

> 官方依据：https://docs.python.org/3/library/dataclasses.html

手写 `__init__`/`__repr__`/`__eq__` 太啰嗦。`@dataclass` 根据字段声明自动生成它们——**对照 TS 里定义 interface + 手写构造器的活，一个装饰器全包了**。

```python
# 示例：dataclass（可直接运行）
from dataclasses import dataclass, field, asdict  # 装饰器、字段配置、转字典工具
from datetime import datetime                    # 时间类型

@dataclass                             # 自动生成 __init__/__repr__/__eq__
class Task:                            # 待办任务数据类
    title: str                         # 字段声明：名字: 类型（类型提示兼作字段定义）
    done: bool = False                 # 带默认值的字段
    created_at: datetime = field(default_factory=datetime.now)  # 可变默认值必须用 factory！
    tags: list[str] = field(default_factory=list)  # 每个实例得到独立的新列表（避免 2.8 节的坑）

    def mark_done(self):               # dataclass 里照常写业务方法
        self.done = True               # 修改状态

t1 = Task("学习 Python")                # 自动生成的构造器：按字段顺序接收参数
t2 = Task("学习 Python")                # 再造一个同标题任务
print(t1)                              # Task(title='学习 Python', done=False, ...)：自动 __repr__
print(t1 == t2)                        # False：created_at 不同（自动 __eq__ 逐字段比较）
t1.mark_done()                         # 调用业务方法
print(t1.done)                         # True
print(asdict(t1))                      # 转成字典（序列化 JSON 前的常用一步）

@dataclass(frozen=True, slots=True)    # frozen=不可变（赋值报错）；slots=省内存加速属性访问
class Point:                           # 值对象：坐标
    x: float                           # 横坐标
    y: float                           # 纵坐标

p = Point(1.0, 2.0)                    # 创建
print(p)                               # Point(x=1.0, y=2.0)
# p.x = 9                              # 取消注释会抛 FrozenInstanceError：不可变保护
print(hash(p))                         # frozen dataclass 可哈希，能当字典键/集合元素
```

### 3.3 类型提示（Type Hints）

> 官方依据：https://docs.python.org/3/library/typing.html 、https://docs.python.org/3/howto/annotations.html
> 你有 TS 基础，这节会很快。核心差异：**Python 类型提示运行时不强制**（解释器不检查），靠 mypy/pyright/Pylance 静态检查，对照 TS 编译期检查。

```python
# 示例：类型提示（可直接运行；提示本身不影响运行）
from typing import TypedDict, Protocol  # 高级类型工具

# --- 基础标注：变量、参数、返回值 ---
count: int = 0                         # 变量标注（对照 let count: number = 0）
names: list[str] = ["a", "b"]          # 泛型直接用内置类型（3.9+，不再需要 typing.List）
scores: dict[str, int] = {"math": 90}  # 字典泛型：键类型、值类型
pair: tuple[int, str] = (1, "x")       # 定长元组：逐位标注

def find_user(user_id: int) -> dict[str, str] | None:  # | None 表示可能返回空（3.10+，对照 TS 的 | null）
    """按 ID 查用户，查不到返回 None。"""  # docstring
    if user_id == 1:                   # 模拟数据库
        return {"name": "小明"}         # 命中返回字典
    return None                        # 未命中返回 None

result = find_user(1)                  # 调用
if result is not None:                 # 判空后，类型检查器能推断出这里 result 一定是 dict
    print(result["name"])              # 小明（对照 TS 的 narrowing）

# --- TypedDict：给"固定结构的字典"定类型（对照 TS interface） ---
class UserDict(TypedDict):             # 声明字典形状
    name: str                          # 必须有 name 键，值为 str
    age: int                           # 必须有 age 键，值为 int

u: UserDict = {"name": "小红", "age": 25}  # 按形状构造（运行时就是普通 dict）
print(u["name"])                       # 小红

# --- Protocol：结构化接口（对照 TS 的鸭子类型接口，无需显式继承） ---
class Closable(Protocol):              # 定义"有关闭能力"的协议
    def close(self) -> None: ...       # ... 是合法的空函数体（协议只声明不实现）

class FileLike:                        # 不继承 Closable，但恰好有 close 方法
    def close(self) -> None:           # 实现协议要求的方法
        print("已关闭")                 # 具体行为

def shutdown(res: Closable) -> None:   # 参数类型是协议
    res.close()                        # 任何满足协议的对象都能传

shutdown(FileLike())                   # 已关闭：结构化匹配成功

# --- 3.12+ 泛型新语法（PEP 695，对照 TS 泛型函数） ---
def first[T](items: list[T]) -> T | None:  # [T] 声明类型参数，无需 TypeVar 样板代码
    """返回列表首元素，空列表返回 None。"""  # docstring
    return items[0] if items else None     # 条件表达式（对照三元 a ? b : c）

print(first([10, 20]))                 # 10：T 被推断为 int
print(first([]))                       # None

# --- 3.14+ 注解延迟求值（PEP 649）：前向引用不再需要引号 ---
class Node:                            # 树节点
    def add_child(self, child: "Node") -> None:  # 3.13 及以前引用自身要加引号；3.14+ 可直接写 Node
        self.children: list[Node] = getattr(self, "children", [])  # 惰性初始化子节点列表
        self.children.append(child)    # 添加子节点

root = Node()                          # 根节点
root.add_child(Node())                 # 挂一个子节点
print(len(root.children))              # 1
```

**工具链**：`mypy`（社区标准静态检查器）或 `pyright`（微软出品，VS Code Pylance 的内核）。第 4 章讲怎么接入项目。

### 3.4 迭代器与生成器

> 官方依据：https://docs.python.org/3/tutorial/classes.html#iterators 、https://docs.python.org/3/glossary.html#term-generator

```python
# 示例：迭代器与生成器（可直接运行）
# --- 迭代器协议：__iter__ + __next__（对照 JS 的 Symbol.iterator + next()） ---
nums = [1, 2, 3]                       # 列表是"可迭代对象"
it = iter(nums)                        # iter() 拿到迭代器（对照 arr[Symbol.iterator]()）
print(next(it))                        # 1：next() 取下一个（对照 it.next().value）
print(next(it))                        # 2
print(next(it))                        # 3
print(next(it, "没了"))                 # 没了：耗尽后返回默认值（不传默认值则抛 StopIteration）

# --- 生成器函数：含 yield 的函数，调用时不执行，返回生成器 ---
def countdown(n):                      # 定义生成器函数
    while n > 0:                       # 循环
        yield n                        # yield：暂停并吐出一个值，下次 next 从这里继续
        n -= 1                         # 恢复后执行递减

for value in countdown(3):             # for 自动驱动生成器
    print(value, end=" ")              # 3 2 1
print()                                # 换行

# --- 生成器的价值：惰性求值，处理无限/超大数据流不爆内存 ---
def read_chunks(size):                 # 模拟分块读取大文件
    for i in range(0, 100, size):      # 每次产出一块的起始位置
        yield f"chunk@{i}"             # 实际场景这里返回文件的一块字节

for chunk in read_chunks(30):          # 逐块消费，内存里永远只有一块
    print(chunk)                       # chunk@0 / chunk@30 / chunk@60 / chunk@90

# --- yield from：委托给子生成器（扁平化嵌套迭代） ---
def chain_two(a, b):                   # 把两个可迭代对象接起来
    yield from a                       # 逐个吐出 a 的元素
    yield from b                       # 再逐个吐出 b 的元素

print(list(chain_two([1, 2], [3])))    # [1, 2, 3]

# --- 生成器表达式：推导式的惰性版（2.7 节见过） ---
squares = (x * x for x in range(1_000_000))  # 不立即计算，不占百万元素内存
print(sum(squares))                    # 边生成边累加：333332833333500000
```

### 3.5 装饰器

> 官方依据：https://docs.python.org/3/glossary.html#term-decorator 、https://docs.python.org/3/library/functools.html#functools.wraps

装饰器 = 接收函数、返回增强版函数的高阶函数。`@xxx` 是语法糖。**对照 TS 装饰器/高阶函数包装，或 Koa 中间件的洋葱模型**。

```python
# 示例：装饰器（可直接运行）
import time                            # 计时用
from functools import wraps            # wraps：保留被装饰函数的元信息（名字/docstring）

def timeit(func):                      # 装饰器本体：接收原函数
    @wraps(func)                       # 把 func 的 __name__/__doc__ 复制到包装函数上
    def wrapper(*args, **kwargs):      # 包装函数：接收任意参数
        start = time.perf_counter()    # 记录开始时间（高精度计时器）
        result = func(*args, **kwargs) # 调用原函数（*args/**kwargs 原样转发）
        cost = time.perf_counter() - start  # 计算耗时
        print(f"[timeit] {func.__name__} 耗时 {cost:.6f}s")  # 打印耗时
        return result                  # 返回原函数结果
    return wrapper                     # 返回包装函数替换原函数

@timeit                                # 语法糖：等价 slow_sum = timeit(slow_sum)
def slow_sum(n):                       # 被装饰的函数
    """累加 0..n-1。"""                 # docstring
    return sum(range(n))               # 求和

print(slow_sum(100_000))               # 先打印耗时，再打印 4999950000
print(slow_sum.__name__)               # slow_sum：@wraps 保住了原名（否则是 wrapper）

# --- 带参数的装饰器：再套一层 ---
def repeat(times):                     # 外层：接收装饰器参数
    def decorator(func):               # 中层：真正的装饰器
        @wraps(func)                   # 保留元信息
        def wrapper(*args, **kwargs):  # 内层：包装逻辑
            for _ in range(times):     # 重复 times 次（_ 表示不关心的循环变量）
                result = func(*args, **kwargs)  # 每次调用原函数
            return result              # 返回最后一次结果
        return wrapper                 # 返回包装函数
    return decorator                   # 返回装饰器

@repeat(times=3)                       # 等价 hello = repeat(times=3)(hello)
def hello():                           # 被装饰函数
    print("hello!")                    # 打印问候

hello()                                # 连打三遍 hello!
```

### 3.6 上下文管理器

> 官方依据：https://docs.python.org/3/reference/datamodel.html#context-managers 、https://docs.python.org/3/library/contextlib.html

`with` 背后的协议：进入时 `__enter__`，退出时 `__exit__`（无论是否异常）。用于**成对资源管理**：文件、锁、数据库连接、临时目录。

```python
# 示例：上下文管理器（可直接运行）
from contextlib import contextmanager  # 用生成器快速写上下文管理器
import time                            # 计时

# --- 方式一：类实现协议 ---
class Timer:                           # 计时上下文
    def __enter__(self):               # with 块开始时调用
        self.start = time.perf_counter()  # 记录起点
        return self                    # 返回值绑定到 as 后的变量

    def __exit__(self, exc_type, exc_val, tb):  # with 块结束时调用（含异常信息）
        self.elapsed = time.perf_counter() - self.start  # 计算耗时
        print(f"块内耗时 {self.elapsed:.6f}s")  # 打印
        return False                   # False=不吞异常（True 会压制异常，慎用）

with Timer() as t:                     # 进入计时
    sum(range(100_000))                # 被测代码
print(f"外部也能读: {t.elapsed:.6f}s")   # as 绑定的对象在块外仍可用

# --- 方式二：@contextmanager + 生成器（更简洁，推荐） ---
@contextmanager                        # 把生成器函数变成上下文管理器
def tag(name):                         # yield 前=进入逻辑，yield 后=退出逻辑
    print(f"<{name}>", end="")         # 进入：打开始标签
    try:                               # 保护 yield，确保异常时也能收尾
        yield                          # 暂停，执行 with 块体
    finally:                           # 无论块内是否异常
        print(f"</{name}>")            # 退出：打结束标签

with tag("b"):                         # 使用
    print("粗体", end="")               # 块体输出 → <b>粗体</b>
```

### 3.7 函数式工具

> 官方依据：https://docs.python.org/3/library/functools.html 、https://docs.python.org/3/library/itertools.html

```python
# 示例：函数式工具（可直接运行）
from functools import partial, lru_cache, reduce  # 偏函数、缓存、归约
import itertools                       # 迭代器工具箱

# --- map/filter：能用推导式就用推导式，但要知道它们 ---
nums = [1, 2, 3, 4]                    # 数据
print(list(map(lambda x: x * 2, nums)))      # [2, 4, 6, 8]：map 返回迭代器需 list 展开
print(list(filter(lambda x: x % 2 == 0, nums)))  # [2, 4]：过滤

# --- sorted 的 key：任意复杂排序规则 ---
words = ["banana", "apple", "cherry"]  # 单词
print(sorted(words, key=len))          # ['apple', 'banana', 'cherry']：按长度排
print(max(words, key=len))             # banana：max 也支持 key

# --- partial：固定部分参数（对照 bind / 柯里化） ---
def power(base, exp):                  # 幂函数
    return base ** exp                 # 计算
square = partial(power, exp=2)         # 固定 exp=2，得到平方函数
print(square(9))                       # 81

# --- lru_cache：自动记忆化（递归提速神器） ---
@lru_cache(maxsize=None)               # 缓存所有调用结果（相同参数直接返回缓存）
def fib(n):                            # 斐波那契
    return n if n < 2 else fib(n - 1) + fib(n - 2)  # 递归定义
print(fib(100))                        # 354224848179261915075：无缓存会算到天荒地老

# --- reduce：归约（JS 的 reduce） ---
print(reduce(lambda acc, x: acc + x, nums, 0))  # 10：累加（简单求和直接用 sum）

# --- itertools 精选 ---
print(list(itertools.chain([1, 2], [3])))       # [1, 2, 3]：拼接迭代器
print(list(itertools.islice(itertools.count(), 5)))  # [0,1,2,3,4]：从无限计数器取前 5 个
print(list(itertools.combinations([1, 2, 3], 2)))    # [(1,2),(1,3),(2,3)]：组合
groups = itertools.groupby(sorted(["a", "bb", "cc", "d"]), key=len)  # 按长度分组（须先排序）
print({k: list(g) for k, g in groups})          # {1: ['a', 'd'], 2: ['bb', 'cc']}
```

### 3.8 并发：线程、进程、asyncio

> 官方依据：https://docs.python.org/3/library/concurrent.futures.html 、https://docs.python.org/3/library/asyncio.html 、https://docs.python.org/3/glossary.html#term-GIL

**先理解 GIL**：标准 CPython 有一把全局解释器锁（GIL），同一时刻只有一个线程执行 Python 字节码。结论：
- **IO 密集**（网络/文件）→ 线程或 asyncio 有效（等待 IO 时会释放 GIL）。
- **CPU 密集**（计算）→ 用多进程（每个进程独立 GIL），或 3.13+ 的自由线程构建（见下）。
- 对照 Node：Node 单线程事件循环 ≈ Python 的 asyncio 模式；Python 额外给你真线程和多进程选项。

```python
# 示例：concurrent.futures 线程池/进程池（可直接运行）
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
import time                            # 模拟耗时

def fetch(name):                       # 模拟 IO 任务（如 HTTP 请求）
    time.sleep(0.1)                    # sleep 模拟网络等待（会释放 GIL）
    return f"{name} 完成"              # 返回结果

def heavy(n):                          # CPU 密集任务
    return sum(i * i for i in range(n))  # 大量计算

if __name__ == "__main__":             # 多进程在 Windows 必须有此守卫（子进程会重新 import 本模块）
    # --- 线程池：IO 密集首选，API 和 JS Promise.all 神似 ---
    with ThreadPoolExecutor(max_workers=4) as pool:  # 4 个工作线程，with 保证收尾
        futures = [pool.submit(fetch, f"任务{i}") for i in range(4)]  # submit≈发起异步任务
        for fut in as_completed(futures):            # 谁先完成先处理谁
            print(fut.result())                      # result() 取结果（≈await）

    # --- map 风格：按提交顺序返回结果 ---
    with ThreadPoolExecutor(max_workers=4) as pool:  # 新池
        results = list(pool.map(fetch, ["A", "B", "C"]))  # map≈Promise.all（保序）
        print(results)                 # ['A 完成', 'B 完成', 'C 完成']

    # --- 进程池：CPU 密集，绕过 GIL 真并行 ---
    with ProcessPoolExecutor() as pool:              # 默认按 CPU 核数开进程
        print(list(pool.map(heavy, [100_000] * 4)))  # 4 个计算任务并行跑
```

```python
# 示例：asyncio 异步（可直接运行；对照 JS async/await，你会很熟悉）
import asyncio                         # 异步标准库
import time                            # 计时

async def fetch(name, delay):          # async def 定义协程函数（对照 async function）
    await asyncio.sleep(delay)         # await 非阻塞等待（对照 await new Promise(setTimeout)）
    return f"{name} 完成"              # 返回结果

async def main():                      # 主协程
    start = time.perf_counter()        # 计时起点
    # gather 并发跑多个协程（对照 Promise.all）
    results = await asyncio.gather(    # 并发等待全部完成
        fetch("A", 0.1),               # 协程 A
        fetch("B", 0.1),               # 协程 B
        fetch("C", 0.1),               # 协程 C
    )                                  # 总耗时≈0.1s 而非 0.3s
    print(results)                     # ['A 完成', 'B 完成', 'C 完成']

    # TaskGroup（3.11+）：结构化并发，任一失败自动取消其余并抛 ExceptionGroup
    async with asyncio.TaskGroup() as tg:      # 创建任务组
        t1 = tg.create_task(fetch("D", 0.05))  # create_task≈立即调度执行
        t2 = tg.create_task(fetch("E", 0.05))  # 第二个任务
    print(t1.result(), t2.result())    # D 完成 E 完成（退出 async with 时已全部完成）
    print(f"总耗时 {time.perf_counter() - start:.2f}s")  # 约 0.15s

asyncio.run(main())                    # 启动事件循环跑主协程（对照顶层 await 的入口）
# 注意：asyncio.run 不能在已有事件循环里调用（Jupyter 里直接 await main()）
```

**自由线程（Free-Threading）**：3.13 起提供实验性的无 GIL 构建（`python3.13t`），3.14 转为官方支持，3.15 的 macOS 安装包默认附带、Windows 官方包启用尾调用解释器提速。无 GIL 构建里多线程可真正并行执行 CPU 任务，但第三方 C 扩展需适配（3.15 的 PEP 803 为此提供了稳定 ABI）。新手先用「线程池做 IO + 进程池做计算」的经典组合即可。官方说明：https://docs.python.org/3/howto/free-threading-python.html

### 3.9 Python 3.15 专属新特性

> 官方依据：https://docs.python.org/3/whatsnew/3.15.html （以下代码对照官方文档编写）
> **⚠ 本节代码需要 Python 3.15+ 解释器**。编写机为 3.13.2，本节未在本机运行验证；其余各章均已验证。

**① 懒导入 lazy import（PEP 810）——加快启动速度**

```python
# 需要 Python 3.15+（本块未在本机验证，语法来自官方 What's New）
lazy import json                       # lazy 软关键字：声明时不加载，创建轻量代理
lazy from pathlib import Path         # from 形式同样支持

print("启动完成")                      # 此时 json/pathlib 尚未真正加载（省启动时间）
data = json.loads('{"key": "value"}')  # 首次使用 json 时才真正导入
p = Path(".")                          # 首次使用 Path 时才真正导入
print(data, p)                         # 正常使用，行为与普通导入一致
# 限制：只能写在模块顶层；不能用于函数内/类内/try 块；不支持 * 导入
# 全局开关：python -X lazy_imports=all xxx.py 或环境变量 PYTHON_LAZY_IMPORTS=all
```

**② frozendict 不可变字典（PEP 814）**

```python
# 需要 Python 3.15+（本块未在本机验证，语法来自官方 What's New）
config = frozendict(host="localhost", port=8080)  # 新内置类型：创建后不可修改
print(config["host"])                  # localhost：读取和普通 dict 一样
# config["port"] = 9090                # 取消注释抛 TypeError：禁止修改
print(hash(config))                    # 键值都可哈希时，frozendict 本身可哈希（能当字典键）
print(config == frozendict(port=8080, host="localhost"))  # True：比较与顺序无关
# 注意：frozendict 不是 dict 的子类！isinstance 检查要写 (dict, frozendict)
# 或统一用 collections.abc.Mapping
```

**③ sentinel 哨兵值（PEP 661）**

```python
# 需要 Python 3.15+（本块未在本机验证，语法来自官方 What's New）
MISSING = sentinel("MISSING")          # 新内置工厂：创建全局唯一的哨兵对象
def get(key, default=MISSING):         # 用哨兵区分"没传默认值"和"默认值就是 None"
    if default is MISSING:             # 身份比较：只有这个哨兵本身才相等
        raise KeyError(key)            # 没传默认值→抛错
    return default                     # 传了→原样返回
print(get("x", None))                  # None：合法默认值，不会误判为"没传"
```

**④ 推导式内解包（PEP 798）**

```python
# 需要 Python 3.15+（本块未在本机验证，语法来自官方 What's New）
lists = [[1, 2], [3, 4], [5]]          # 嵌套列表
flat = [*L for L in lists]             # * 解包：一行扁平化（旧版要双重 for 或 itertools.chain）
print(flat)                            # [1, 2, 3, 4, 5]
dicts = [{"a": 1}, {"b": 2}, {"a": 3}] # 多个字典
merged = {**d for d in dicts}          # ** 解包：一行合并（后者覆盖前者）
print(merged)                          # {'a': 3, 'b': 2}
```

**⑤ 官方性能剖析器 Tachyon（PEP 799）——生产环境排查神器**

```powershell
# 需要 Python 3.15+。新增 profiling 包：profiling.tracing（原 cProfile）+ profiling.sampling（Tachyon）
# 附加到正在运行的进程采样（零侵入，不用改代码/重启，对照 Node 的 --inspect 但更轻）
python -m profiling.sampling attach 12345 --flamegraph out.html

# 直接运行并剖析脚本，输出火焰图 HTML
python -m profiling.sampling run my_script.py --flamegraph out.html

# 实时 TUI 监控（类似 top）
python -m profiling.sampling attach 12345 --live
```

**⑥ 其他值得知道的 3.15 变化**

| 变化 | 说明 | 依据 |
|---|---|---|
| UTF-8 成为默认编码 | `open()` 不写 encoding 也用 UTF-8（Windows 不再是 GBK！）。旧行为可用 `PYTHONUTF8=0` 恢复 | PEP 686 |
| 更聪明的报错 | `[].push(4)` 会提示 "Did you mean '.append'?"——直接识别 JS/Java 习惯写法 | What's New「Improved error messages」 |
| `math.integer` 新模块 | 整数专用数学工具（如整数开方、组合数） | What's New「New modules」 |
| 彩色 CLI | `python --help`、argparse、unittest 等输出带颜色 | What's New「More color」 |
| typing 增强 | TypedDict 支持额外键类型（PEP 728）、TypeForm（PEP 747） | What's New「New typing features」 |

---
## 第 4 章 工程化

> 官方依据：https://docs.astral.sh/uv/ （uv 工具链主线）、https://packaging.python.org/ （PyPA 打包用户指南）、https://docs.python.org/3/library/logging.html 、https://docs.python.org/3/library/unittest.html
> 目标：从「能跑的脚本」升级到「可维护、可协作、可发布的项目」。全程对照你熟悉的 Node 工程体系，工具链以第 1 章的 uv 为主线。

### 4.1 项目结构：src 布局

社区主流是 **src 布局**：源码放 `src/包名/` 下，测试、配置在外层。好处：强制你「安装后再测试」，避免误 import 到未安装的源码目录（Node 没有这个问题，因为 require 解析规则不同）。

```text
my-project/
├── pyproject.toml          # 项目唯一配置入口（≈ package.json + 部分工具配置）
├── uv.lock                 # 依赖锁文件（≈ pnpm-lock.yaml；uv 自动生成，要提交）
├── README.md               # 项目说明
├── .gitignore              # 忽略 .venv/ __pycache__/ dist/ 等
├── .venv/                  # 虚拟环境（不提交）
├── src/
│   └── mypkg/              # 你的包（import mypkg 就是它）
│       ├── __init__.py     # 包标记文件，可为空；也常放版本号/导出
│       ├── __main__.py     # python -m mypkg 的入口（可选）
│       ├── core.py         # 业务模块
│       └── cli.py          # 命令行入口模块
└── tests/                  # 测试目录（与 src 平级）
    ├── __init__.py         # 可为空
    └── test_core.py        # 测试文件以 test_ 开头
```

`.gitignore` 最小集：

```gitignore
.venv/            # 虚拟环境（≈ node_modules）
__pycache__/      # 字节码缓存
*.pyc             # 散落的字节码
dist/             # 构建产物
*.egg-info/       # 安装元数据
.pytest_cache/    # pytest 缓存
.ruff_cache/      # ruff 缓存
```

### 4.2 pyproject.toml：项目的 package.json

> 官方依据：https://packaging.python.org/en/latest/guides/writing-pyproject-toml/

TOML 语法速记：`key = "value"`，`[表名]` 分节，`#` 注释。一个真实可用的完整示例：

```toml
# pyproject.toml —— 项目元数据 + 构建 + 工具配置，一个文件全包
[build-system]                          # 构建系统声明（告诉安装器用什么后端打包）
requires = ["uv_build>=0.14,<0.15"]     # uv init 默认用 uv 自家构建后端（零配置，最快）
build-backend = "uv_build"              # 构建后端入口；也可换 hatchling（requires=["hatchling"], backend="hatchling.build"）

[project]                               # 项目核心元数据（≈ package.json 主体）
name = "mypkg"                          # 包名（发布到 PyPI 的名字）
version = "0.1.0"                       # 版本号（语义化版本）
description = "示例项目"                 # 一句话描述
readme = "README.md"                    # 长描述来源文件
requires-python = ">=3.13"              # Python 版本约束（≈ engines.node）
dependencies = [                        # 运行时依赖（≈ dependencies）
    "requests>=2.32",                   # 版本约束写法：>= / == / ~=（兼容版本）
]

[dependency-groups]                     # 依赖组（PEP 735；uv add --dev 写入这里，≈ devDependencies）
dev = [                                 # dev 组：开发工具，不随包发布
    "pytest>=8.0",                      # 测试框架
    "ruff>=0.8",                        # lint + 格式化
    "mypy>=1.13",                       # 静态类型检查
]
# 降级 pip 路线时改用 [project.optional-dependencies] 的 dev 组（extras），
# 安装写法：python -m pip install -e ".[dev]"（见 4.3 节）

[project.scripts]                       # 命令行入口（≈ package.json 的 bin 字段！）
mypkg = "mypkg.cli:main"                # 安装后终端多了 mypkg 命令 → 调 mypkg/cli.py 的 main 函数

[tool.ruff]                             # [tool.xxx] 是各工具的配置区（≈ .eslintrc 并入 package.json）
line-length = 100                       # 行宽上限
target-version = "py313"                # 目标 Python 版本（决定可用的语法检查规则）

[tool.ruff.lint]                        # ruff 的 lint 规则配置
select = ["E", "F", "I", "UP", "B"]     # 启用的规则族：E风格/F错误/I导入排序/UP升级写法/B坑检测

[tool.pytest.ini_options]               # pytest 配置
testpaths = ["tests"]                   # 测试目录
addopts = "-q"                          # 默认参数：简洁输出

[tool.mypy]                             # mypy 配置
python_version = "3.13"                 # 按哪个版本的语义检查
strict = true                           # 严格模式（推荐新项目直接开）
```

### 4.3 依赖管理：uv 主线

**日常四件套**（1.5 节已入门，这里补全工程场景）—— 对照 pnpm：

```powershell
uv init my-project          # 生成 pyproject.toml 等骨架（≈ pnpm init）
cd my-project
uv add requests             # 加依赖：自动写 pyproject.toml + 更新 uv.lock + 装进 .venv
uv add --dev pytest ruff    # 加开发依赖（写入 [dependency-groups] dev）
uv sync                     # 按锁文件精确还原环境（≈ pnpm install --frozen-lockfile）
uv run python -m mypkg      # 在项目环境运行（自动先 sync，≈ pnpm exec）
uv run pytest               # 跑项目内安装的 pytest
uv lock --upgrade           # 升级锁文件中的依赖版本
uv tree                     # 依赖树：排查间接依赖来源（≈ pnpm why）
uv python install 3.15      # 连 Python 解释器本身都能管（≈ nvm install；下载走 GitHub，受限时用系统 Python）
```

**降级路线：pip + venv**（标准库自带，内网装不了 uv 时兜底；原理见 1.7 节）：

```powershell
python -m venv .venv                    # 建环境
.venv\Scripts\Activate.ps1              # 激活
python -m pip install -e ".[dev]"       # 可编辑安装本项目+dev extras（-e ≈ npm link 的效果）
python -m pip freeze > requirements.txt # 导出精确版本快照（简易锁文件）
python -m pip install -r requirements.txt  # 还原
```

**锁文件心智**：`pyproject.toml` 声明「范围」（requests>=2.32），锁文件记录「精确结果」（requests==2.32.3 + 全部间接依赖 + 哈希）。提交锁文件进 Git，CI 用 sync 还原——和 pnpm 完全一致。pip 原生没有锁文件机制，`requirements.txt` 是简易替代（uv 路线则自动有 `uv.lock`）。

> **内网提示**：uv/pip 都支持镜像。uv 设环境变量 `UV_DEFAULT_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple`（或企业内部源）。本章工具（pytest/ruff/mypy）需要装包；若内网装不了，4.6 节的 unittest 方案零依赖可跑，实战项目（第 5 章）也完全零第三方依赖。

### 4.4 代码质量：Ruff（lint + 格式化二合一）

> 官方依据：https://docs.astral.sh/ruff/ （Ruff 官方文档，Astral 出品）
> 对照：Ruff ≈ ESLint + Prettier 合体，Rust 实现，快 10~100 倍。

```powershell
uv add --dev ruff           # 安装（或 pip install ruff）
uv run ruff check .         # lint 检查（≈ eslint .）
uv run ruff check --fix .   # 自动修复可修复项（≈ eslint --fix）
uv run ruff format .        # 格式化（≈ prettier --write）
uv run ruff format --check .  # 只检查不修改（CI 用，≈ prettier --check）
```

规则配置写在 `pyproject.toml` 的 `[tool.ruff]`（4.2 节已示例）。VS Code 装 Ruff 扩展后保存即格式化（1.6 节已配置）。

### 4.5 静态类型检查：mypy / pyright

> 官方依据：https://mypy.readthedocs.io/ 、https://microsoft.github.io/pyright/

```powershell
uv add --dev mypy           # 安装 mypy
uv run mypy src             # 检查 src 目录的类型标注（≈ tsc --noEmit）
```

- mypy：社区标准，配置在 `[tool.mypy]`。
- pyright：微软出品，VS Code Pylance 已内置其检查能力（`python.analysis.typeCheckingMode` 设为 `basic`/`strict` 即生效，无需额外安装）。
- 心智：**类型提示是给人和工具看的，运行时不强制**。想要运行时校验（如接口入参），用第三方库 pydantic（第 5 章项目为保持零依赖用手写校验演示）。

### 4.6 测试：pytest（主流）与 unittest（零依赖）

> 官方依据：https://docs.pytest.org/ （pytest）、https://docs.python.org/3/library/unittest.html （unittest）

**pytest 风格**（需 `uv add --dev pytest`；对照 Jest，但更简洁——断言就是普通 `assert`）：

```python
# 文件：tests/test_demo_pytest.py（pytest 风格示例；需安装 pytest 后运行 uv run pytest）
import pytest                          # 导入 pytest（用其参数化/夹具功能）

def add(a, b):                         # 被测函数
    return a + b                       # 求和

def test_add_basic():                  # 测试函数：test_ 开头即被自动发现（无需 describe/it）
    assert add(1, 2) == 3              # 裸 assert 即断言，失败时 pytest 自动展开两边值

@pytest.mark.parametrize("a,b,expected", [  # 参数化：一个用例跑多组数据（≈ it.each）
    (0, 0, 0),                         # 数据组 1
    (-1, 1, 0),                        # 数据组 2
    (10, 20, 30),                      # 数据组 3
])
def test_add_cases(a, b, expected):    # 参数自动注入
    assert add(a, b) == expected       # 逐组断言

@pytest.fixture                        # 夹具：可复用的准备/清理逻辑（≈ beforeEach + 依赖注入）
def sample_list():                     # 夹具函数名即注入参数名
    data = [1, 2, 3]                   # 准备
    yield data                         # yield 前=setup，后=teardown
    data.clear()                       # 清理

def test_sum(sample_list):             # 声明同名参数即自动注入夹具
    assert sum(sample_list) == 6       # 断言
```

**unittest 风格**（标准库自带，零安装，内网可跑；对照 Jest 的类组织方式）：

```python
# 示例：unittest 测试（可直接运行：python test_demo_unittest.py）
import unittest                        # 标准库测试框架

def add(a, b):                         # 被测函数
    return a + b                       # 求和

class TestAdd(unittest.TestCase):      # 测试类：继承 TestCase
    def setUp(self):                   # 每个测试方法前执行（≈ beforeEach）
        self.base = 10                 # 准备公共数据

    def test_positive(self):           # 测试方法：test_ 开头
        self.assertEqual(add(self.base, 5), 15)  # 断言相等（失败信息自动生成）

    def test_negative(self):           # 另一个用例
        self.assertEqual(add(-1, -2), -3)        # 负数相加

    def test_raises(self):             # 断言"会抛异常"
        with self.assertRaises(TypeError):       # 上下文内必须抛出指定异常
            add("a", 1)                # 字符串+整数 → TypeError

if __name__ == "__main__":             # 直接运行本文件时
    unittest.main()                    # 启动测试运行器（发现并执行所有 test_ 方法）
```

运行方式：`python test_demo_unittest.py` 或 `python -m unittest discover -s tests`（自动发现 tests 目录下所有 test_*.py）。第 5 章实战项目用 unittest，保证零依赖可验证。

### 4.7 日志：logging（别再 print 调试了）

> 官方依据：https://docs.python.org/3/library/logging.html 、https://docs.python.org/3/howto/logging.html
> 对照：logging ≈ winston/pino。核心概念：Logger（记录器）→ Handler（输出目的地）→ Formatter（格式）。

```python
# 示例：logging 标准用法（可直接运行）
import logging                         # 标准库日志模块
from pathlib import Path               # 路径处理

# --- 一次性配置（通常在程序入口做） ---
log_dir = Path("demo_logs")            # 日志目录
log_dir.mkdir(exist_ok=True)           # 确保存在
logging.basicConfig(                   # 根记录器基础配置
    level=logging.INFO,                # 全局级别：DEBUG<INFO<WARNING<ERROR<CRITICAL
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",  # 时间 级别 记录器名: 消息
    handlers=[                         # 输出目的地列表（可同时多个）
        logging.StreamHandler(),       # 输出到终端（stderr）
        logging.FileHandler(log_dir / "app.log", encoding="utf-8"),  # 同时写文件
    ],
)

# --- 每个模块用自己的记录器（名字惯例用 __name__，形成层级） ---
logger = logging.getLogger(__name__)   # 本模块记录器（__main__ 或模块名）

logger.debug("调试细节")                # 低于 INFO，被过滤不输出
logger.info("服务启动")                 # 输出：... INFO ...: 服务启动
logger.warning("磁盘空间不足")          # 输出警告
try:                                   # 模拟异常场景
    1 / 0                              # 制造 ZeroDivisionError
except ZeroDivisionError:              # 捕获
    logger.exception("计算失败")        # exception=ERROR 级别+自动附带完整堆栈（排查必备）

print(f"日志已写入 {log_dir / 'app.log'}")  # 提示查看文件
```

**要点**：库代码里只 `getLogger(__name__)` 记日志、**不要**调 `basicConfig`（配置权留给应用入口）；参数化写法 `logger.info("用户 %s 登录", name)` 比 f-string 好（级别不够时不做格式化，省开销）。

### 4.8 配置管理：tomllib + 环境变量

> 官方依据：https://docs.python.org/3/library/tomllib.html （3.11+ 内置 TOML 解析）、https://docs.python.org/3/library/os.html#os.environ

```python
# 示例：配置加载（可直接运行；会创建 demo_config.toml）
import os                              # 环境变量
import tomllib                         # 标准库 TOML 解析器（只读，3.11+）
from pathlib import Path               # 路径

# --- 准备一个配置文件 ---
cfg_path = Path("demo_config.toml")    # 配置文件路径
cfg_path.write_text(                   # 写入示例配置
    '[server]\nhost = "127.0.0.1"\nport = 8080\n',  # TOML 内容
    encoding="utf-8",                  # 显式编码
)

# --- 读取：tomllib 要求二进制模式打开 ---
with open(cfg_path, "rb") as f:        # rb 二进制读（tomllib.load 的硬性要求）
    config = tomllib.load(f)           # 解析成嵌套字典
print(config["server"]["port"])        # 8080

# --- 环境变量覆盖（十二要素应用惯例：环境变量 > 配置文件 > 默认值） ---
port = int(os.environ.get("APP_PORT", config["server"]["port"]))  # 有环境变量用环境变量
print(f"最终端口: {port}")              # 未设 APP_PORT 时输出 8080

# --- 敏感信息（密钥/令牌）只走环境变量，绝不写进配置文件提交 Git ---
# token = os.environ["API_TOKEN"]      # 缺失直接 KeyError，快速失败优于静默出错
```

### 4.9 打包与发布

> 官方依据：https://packaging.python.org/en/latest/tutorials/packaging-projects/

**命令行入口原理**：`[project.scripts]` 里 `mypkg = "mypkg.cli:main"` 表示——安装时生成一个 `mypkg.exe`（Windows）/`mypkg` 脚本放进环境的 Scripts/bin 目录，执行它等价于 `from mypkg.cli import main; main()`。这就是 Python 版的 `npm link`/`bin`。

```powershell
# --- 本地开发安装（可编辑模式：改源码立即生效，≈ npm link） ---
uv pip install -e .          # uv 路线（或 pip install -e .）
mypkg --help                 # 安装后直接有了 mypkg 命令

# --- 构建分发包（≈ npm pack） ---
uv build                     # 产出 dist/*.whl（wheel 二进制包）和 dist/*.tar.gz（源码包）
# 传统路线：python -m pip install build 后 python -m build

# --- 发布到 PyPI（≈ npm publish；需要 PyPI 账号和 API token） ---
uv publish                   # 上传 dist/ 下的包（token 走环境变量 UV_PUBLISH_TOKEN）
# 传统路线：python -m pip install twine 后 python -m twine upload dist/*
```

**零依赖替代：zipapp**（标准库，把整个应用打成单文件 `.pyz`，内网分发神器）：

```powershell
# 假设 src/mypkg 里有 __main__.py 入口（第 5 章项目就有）
python -m zipapp src -m "mypkg.__main__:main" -o mypkg.pyz -p "/usr/bin/env python3"
# 参数：src=源目录  -m=入口函数  -o=输出文件  -p=写入 shebang（Linux 直接执行用）
python mypkg.pyz             # 任何有 Python 的机器单文件运行，无需安装
```

### 4.10 工程化检查清单

- [ ] src 布局 + `pyproject.toml` 单一配置入口
- [ ] 依赖有锁文件（uv.lock，降级路线 requirements.txt）并提交 Git
- [ ] ruff check + format 通过（CI 里跑 `--check`）
- [ ] mypy/pyright 类型检查通过
- [ ] 测试可一键运行（pytest 或 unittest discover）
- [ ] 日志用 logging，入口统一配置
- [ ] 配置走 toml + 环境变量，密钥不进 Git
- [ ] `[project.scripts]` 提供命令行入口

---
## 第 5 章 实战项目：taskman 待办事项命令行工具

> 综合运用前四章全部知识：dataclass、类型提示、pathlib、JSON 存储、异常、argparse、logging、unittest、pyproject 打包。
> **零第三方运行时依赖**（只用标准库），内网环境不装任何包也能完整运行。测试用 unittest（4.6 节）。

### 5.1 需求与设计

**功能**：

```text
taskman add "学习 Python" --tag 学习      # 新增待办（可打标签）
taskman list                             # 列出未完成待办
taskman list --status all --tag 学习      # 按状态/标签过滤
taskman done 1                           # 标记 1 号完成
taskman rm 1                             # 删除 1 号
taskman stats                            # 统计：总数/完成/未完成/各标签数量
```

**架构**（分层：界面 → 业务 → 存储 → 模型，对照你熟悉的 Controller/Service/DAO）：

```text
┌─────────────────────────────────────────────┐
│ cli.py        界面层：argparse 解析命令      │
│               只负责"翻译"参数和打印结果      │
├─────────────────────────────────────────────┤
│ service.py    业务层：增删改查/过滤/统计      │
│               不关心数据存哪、命令行长啥样    │
├─────────────────────────────────────────────┤
│ storage.py    存储层：JSON 文件读写、原子保存 │
│               换数据库只改这一层              │
├─────────────────────────────────────────────┤
│ models.py     模型层：Task 数据类 + 序列化    │
└─────────────────────────────────────────────┘
数据文件：~/.taskman/tasks.json（可用 --file 覆盖）
```

**目录结构**：

```text
taskman/
├── pyproject.toml
├── src/
│   └── taskman/
│       ├── __init__.py
│       ├── __main__.py
│       ├── models.py
│       ├── storage.py
│       ├── service.py
│       └── cli.py
└── tests/
    ├── __init__.py
    └── test_taskman.py
```

### 5.2 模型层 models.py

```python
# 文件：src/taskman/models.py
"""任务数据模型：定义 Task 的结构与序列化。"""   # 模块 docstring
from dataclasses import dataclass, field, asdict  # dataclass 三件套（3.2 节）
from datetime import datetime                    # 生成创建时间


@dataclass                                       # 自动生成 __init__/__repr__/__eq__
class Task:                                      # 一条待办任务
    """待办任务实体。"""                          # 类 docstring
    id: int                                      # 任务编号（自增，唯一）
    title: str                                   # 任务标题
    done: bool = False                           # 是否完成，默认未完成
    created_at: str = field(                     # 创建时间存 ISO 字符串（JSON 友好）
        default_factory=lambda: datetime.now().isoformat(timespec="seconds")  # 默认=当前时间
    )                                            # field 结束
    tags: list[str] = field(default_factory=list)  # 标签列表；factory 保证每实例独立（2.8 节的坑）

    def to_dict(self) -> dict:                   # 序列化为字典（供 JSON 存储）
        """转成可 JSON 化的字典。"""               # docstring
        return asdict(self)                      # asdict 递归转换所有字段

    @classmethod                                 # 类方法：替代构造器（3.1 节）
    def from_dict(cls, data: dict) -> "Task":    # 从字典反序列化；"Task" 引号兼容 3.13 前向引用
        """从字典还原任务，缺省字段用默认值。"""   # docstring
        return cls(                              # 调用自动生成的构造器
            id=data["id"],                       # id 必须存在（缺失抛 KeyError，快速失败）
            title=data["title"],                 # title 必须存在
            done=data.get("done", False),        # 可选字段用 get 兜底
            created_at=data.get("created_at", ""),  # 旧数据可能没有时间字段
            tags=data.get("tags", []),           # 旧数据可能没有标签
        )                                        # 构造结束
```

### 5.3 存储层 storage.py

```python
# 文件：src/taskman/storage.py
"""JSON 文件存储：负责把任务列表持久化到磁盘。"""  # 模块 docstring
import json                                      # JSON 序列化
import os                                        # os.replace 原子替换
from pathlib import Path                         # 路径操作（2.11 节）

from .models import Task                         # 相对导入：同包内的 models 模块

DEFAULT_PATH = Path.home() / ".taskman" / "tasks.json"  # 默认数据文件：用户主目录下


class JsonStorage:                               # 存储类：业务层只依赖它的 load/save
    """把任务存成一个 JSON 文件。"""               # docstring

    def __init__(self, path: Path | None = None):  # 可传入自定义路径（测试/多套数据用）
        self.path = Path(path) if path is not None else DEFAULT_PATH  # 未指定用默认路径

    def load(self) -> tuple[int, list[Task]]:    # 返回 (下一个可用ID, 任务列表)
        """读取数据文件；文件不存在视为空库。"""   # docstring
        if not self.path.exists():               # 首次运行没有文件
            return 1, []                         # 从 1 号开始，空列表
        raw = json.loads(self.path.read_text(encoding="utf-8"))  # 读文件并解析 JSON
        tasks = [Task.from_dict(d) for d in raw.get("tasks", [])]  # 逐条还原为 Task
        return raw.get("next_id", 1), tasks      # 返回自增游标和任务列表

    def save(self, next_id: int, tasks: list[Task]) -> None:  # 保存全部状态
        """原子写入：先写临时文件再替换，避免写一半断电损坏数据。"""  # docstring
        self.path.parent.mkdir(parents=True, exist_ok=True)  # 确保父目录存在
        payload = {                              # 组装存储结构
            "next_id": next_id,                  # 自增游标（删除不复用 ID）
            "tasks": [t.to_dict() for t in tasks],  # 全部任务序列化
        }                                        # 结构结束
        text = json.dumps(payload, ensure_ascii=False, indent=2)  # 美化+保留中文
        tmp = self.path.with_suffix(".json.tmp")  # 同目录临时文件（保证同盘才能原子替换）
        tmp.write_text(text, encoding="utf-8")   # 先完整写入临时文件
        os.replace(tmp, self.path)               # 原子替换目标文件（操作系统保证不成半截）
```

### 5.4 业务层 service.py

```python
# 文件：src/taskman/service.py
"""业务逻辑：增删改查、过滤、统计。不碰命令行也不碰文件细节。"""  # 模块 docstring
from collections import Counter                  # 计数器：统计标签用

from .models import Task                         # 任务模型
from .storage import JsonStorage                 # 存储接口


class TaskNotFoundError(Exception):              # 自定义异常（2.10 节）：ID 不存在
    """按 ID 找不到任务时抛出。"""                # docstring


class TaskService:                               # 业务服务类
    """待办业务逻辑。构造时加载数据，每次变更后立即落盘。"""  # docstring

    def __init__(self, storage: JsonStorage):    # 依赖注入存储对象（方便测试换临时文件）
        self.storage = storage                   # 保存存储引用
        self.next_id, self.tasks = storage.load()  # 启动即加载全部数据到内存

    def _save(self) -> None:                     # 内部方法：统一落盘入口
        self.storage.save(self.next_id, self.tasks)  # 委托存储层保存

    def _get(self, task_id: int) -> Task:        # 内部方法：按 ID 找任务
        for task in self.tasks:                  # 遍历内存列表（数据量小，无需索引）
            if task.id == task_id:               # 命中
                return task                      # 返回任务对象
        raise TaskNotFoundError(f"任务 #{task_id} 不存在")  # 找不到抛业务异常

    def add(self, title: str, tags: list[str] | None = None) -> Task:  # 新增任务
        """新增待办；标题不能为空。"""             # docstring
        title = title.strip()                    # 去两端空白
        if not title:                            # 空标题校验（边界校验放业务层）
            raise ValueError("任务标题不能为空")   # 抛标准异常，界面层负责展示
        task = Task(id=self.next_id, title=title, tags=tags or [])  # 创建任务，分配 ID
        self.next_id += 1                        # 游标自增（删除不复用，避免歧义）
        self.tasks.append(task)                  # 加入内存列表
        self._save()                             # 立即持久化
        return task                              # 返回新任务（界面层打印确认）

    def list_tasks(                              # 查询任务
        self,                                    # self
        status: str = "pending",                 # 状态过滤：pending/done/all
        tag: str | None = None,                  # 标签过滤：None 表示不限
    ) -> list[Task]:                             # 返回任务列表
        """按状态和标签过滤。"""                  # docstring
        result = []                              # 结果收集器
        for task in self.tasks:                  # 遍历全部任务
            if status == "pending" and task.done:  # 只看待完成但已完成→跳过
                continue                         # 跳过本条
            if status == "done" and not task.done:  # 只看已完成但未完成→跳过
                continue                         # 跳过本条
            if tag is not None and tag not in task.tags:  # 指定标签但不含→跳过
                continue                         # 跳过本条
            result.append(task)                  # 通过全部过滤，收集
        return result                            # 返回结果

    def mark_done(self, task_id: int) -> Task:   # 标记完成
        """把任务置为已完成。"""                  # docstring
        task = self._get(task_id)                # 找到任务（不存在会抛异常）
        task.done = True                         # 修改状态
        self._save()                             # 落盘
        return task                              # 返回供界面展示

    def remove(self, task_id: int) -> Task:      # 删除任务
        """删除任务并返回被删对象。"""             # docstring
        task = self._get(task_id)                # 找到任务
        self.tasks.remove(task)                  # 从列表移除（dataclass 的 __eq__ 按值比较）
        self._save()                             # 落盘
        return task                              # 返回被删任务

    def stats(self) -> dict:                     # 统计信息
        """总数/已完成/未完成/各标签计数。"""      # docstring
        tag_counter = Counter()                  # 标签计数器
        for task in self.tasks:                  # 遍历任务
            tag_counter.update(task.tags)        # 每个标签计一次
        done = sum(1 for t in self.tasks if t.done)  # 生成器表达式数已完成（3.4 节）
        return {                                 # 返回统计字典
            "total": len(self.tasks),            # 总数
            "done": done,                        # 已完成
            "pending": len(self.tasks) - done,   # 未完成
            "tags": dict(tag_counter),           # 标签→数量
        }                                        # 字典结束
```

### 5.5 界面层 cli.py

```python
# 文件：src/taskman/cli.py
"""命令行界面：argparse 解析子命令，调用业务层，格式化输出。"""  # 模块 docstring
import argparse                                  # 标准库命令行解析（3.15 起帮助带彩色）
import logging                                   # 日志（4.7 节）
import sys                                       # 退出码/标准流
from pathlib import Path                         # --file 参数转路径

from .service import TaskService, TaskNotFoundError  # 业务层与业务异常
from .storage import JsonStorage                 # 存储层

logger = logging.getLogger(__name__)               # 模块级记录器（库惯例，不在此配置）


def build_parser() -> argparse.ArgumentParser:     # 构建参数解析器（独立函数便于测试）
    """定义全部命令与参数。"""                     # docstring
    parser = argparse.ArgumentParser(              # 顶层解析器
        prog="taskman",                            # 帮助里显示的程序名
        description="待办事项命令行工具（Python 学习实战项目）",  # 程序描述
    )                                              # 顶层结束
    parser.add_argument(                           # 全局选项：数据文件位置
        "--file",                                  # 选项名
        type=Path,                                 # 自动转成 Path 对象
        default=None,                              # 默认 None→用存储层默认路径
        help="数据文件路径（默认 ~/.taskman/tasks.json）",  # 帮助文本
    )                                              # 选项结束
    parser.add_argument(                           # 全局选项：调试日志
        "-v", "--verbose",                         # 短/长两种写法
        action="store_true",                       # 出现即为 True（开关型）
        help="输出调试日志",                        # 帮助文本
    )                                              # 选项结束
    sub = parser.add_subparsers(dest="command", required=True)  # 子命令容器（必填）

    p_add = sub.add_parser("add", help="新增待办")  # add 子命令
    p_add.add_argument("title", help="任务标题")    # 位置参数：标题
    p_add.add_argument(                            # 可重复的标签选项
        "--tag",                                   # 选项名
        action="append",                           # 每次出现追加进列表（--tag a --tag b）
        default=[],                                # 默认空列表
        help="标签，可多次指定",                    # 帮助文本
    )                                              # 选项结束

    p_list = sub.add_parser("list", help="列出待办")  # list 子命令
    p_list.add_argument(                           # 状态过滤
        "--status",                                # 选项名
        choices=["pending", "done", "all"],        # 限定取值（非法值自动报错）
        default="pending",                         # 默认只看待完成
        help="按状态过滤（默认 pending）",           # 帮助文本
    )                                              # 选项结束
    p_list.add_argument("--tag", default=None, help="按标签过滤")  # 标签过滤

    p_done = sub.add_parser("done", help="标记完成")  # done 子命令
    p_done.add_argument("task_id", type=int, help="任务编号")  # 位置参数转 int

    p_rm = sub.add_parser("rm", help="删除待办")    # rm 子命令
    p_rm.add_argument("task_id", type=int, help="任务编号")  # 同上

    sub.add_parser("stats", help="统计信息")        # stats 子命令（无额外参数）
    return parser                                  # 返回构建好的解析器


def print_tasks(tasks: list) -> None:              # 格式化打印任务列表
    """一行一条：[完成标记] #ID 标题 (标签)。"""    # docstring
    if not tasks:                                  # 空列表
        print("（没有符合条件的任务）")              # 友好提示
        return                                     # 提前返回
    for t in tasks:                                # 逐条打印
        mark = "x" if t.done else " "              # 完成标记
        tags = f"  [{', '.join(t.tags)}]" if t.tags else ""  # 有标签才显示
        print(f"[{mark}] #{t.id} {t.title}{tags}")  # 组装输出行


def main(argv: list[str] | None = None) -> int:    # 入口函数；argv 可注入（测试用）
    """程序主入口：返回退出码（0 成功，非 0 失败）。"""  # docstring
    args = build_parser().parse_args(argv)         # 解析命令行（None=读 sys.argv）
    logging.basicConfig(                           # 入口统一配置日志（4.7 节原则）
        level=logging.DEBUG if args.verbose else logging.WARNING,  # -v 开调试
        format="%(levelname)s %(name)s: %(message)s",  # 简洁格式
    )                                              # 配置结束
    service = TaskService(JsonStorage(args.file))  # 组装依赖：存储→业务
    logger.debug("数据文件: %s", service.storage.path)  # 调试日志：数据位置
    try:                                           # 业务异常统一在此转成友好输出
        match args.command:                        # 按子命令分发（2.5 节 match）
            case "add":                            # 新增
                task = service.add(args.title, args.tag)  # 调业务层
                print(f"已添加 #{task.id}: {task.title}")  # 确认输出
            case "list":                           # 列表
                print_tasks(service.list_tasks(args.status, args.tag))  # 过滤+打印
            case "done":                           # 标记完成
                task = service.mark_done(args.task_id)  # 调业务层
                print(f"已完成 #{task.id}: {task.title}")  # 确认输出
            case "rm":                             # 删除
                task = service.remove(args.task_id)  # 调业务层
                print(f"已删除 #{task.id}: {task.title}")  # 确认输出
            case "stats":                          # 统计
                s = service.stats()                # 取统计字典
                print(f"总数 {s['total']} | 已完成 {s['done']} | 未完成 {s['pending']}")  # 概览
                for tag, count in sorted(s["tags"].items()):  # 标签按字母序
                    print(f"  标签 {tag}: {count}")  # 逐标签输出
    except TaskNotFoundError as e:                 # 业务异常：ID 不存在
        print(f"错误: {e}", file=sys.stderr)       # 错误走 stderr（惯例）
        return 1                                   # 退出码 1
    except ValueError as e:                        # 参数校验异常：空标题等
        print(f"错误: {e}", file=sys.stderr)       # 错误走 stderr
        return 1                                   # 退出码 1
    return 0                                       # 成功退出码 0
```

### 5.6 包入口文件

```python
# 文件：src/taskman/__init__.py
"""taskman：待办事项命令行工具（Python 学习手册实战项目）。"""  # 包 docstring
__version__ = "1.0.0"                              # 版本号常量（惯例放这里）
```

```python
# 文件：src/taskman/__main__.py
"""支持 python -m taskman 方式运行。"""            # 模块 docstring
from taskman.cli import main                       # 绝对导入入口函数

if __name__ == "__main__":                         # 仅作为脚本/模块运行时执行
    raise SystemExit(main())                       # 用 main 的返回值作为进程退出码
```

```python
# 文件：tests/__init__.py
"""测试包标记文件（空文件即可）。"""                # 占位 docstring
```

### 5.7 项目配置 pyproject.toml

```toml
# 文件：taskman/pyproject.toml
[build-system]                          # 构建系统
requires = ["hatchling"]                # 用 hatchling 后端
build-backend = "hatchling.build"       # 后端入口

[project]                               # 项目元数据
name = "taskman"                        # 包名
version = "1.0.0"                       # 版本（与 __init__.py 保持一致）
description = "待办事项命令行工具（Python 学习实战项目）"  # 描述
requires-python = ">=3.13"              # 最低 Python 版本
dependencies = []                       # 运行时零第三方依赖！

[project.scripts]                       # 命令行入口（4.9 节）
taskman = "taskman.cli:main"            # 安装后获得 taskman 命令

[tool.hatch.build.targets.wheel]        # hatchling 的 src 布局配置
packages = ["src/taskman"]              # 指明包在 src 下
```

### 5.8 测试 tests/test_taskman.py

```python
# 文件：tests/test_taskman.py
"""taskman 单元测试：用临时目录隔离数据，覆盖业务层与存储层。"""  # 模块 docstring
import os                              # 复制系统环境变量给子进程
import subprocess                      # 子进程：做一条 CLI 冒烟测试
import sys                             # 取解释器路径/改模块搜索路径
import tempfile                        # 临时目录（测试完自动清理）
import unittest                        # 标准库测试框架（4.6 节）
from pathlib import Path               # 路径计算

SRC = Path(__file__).resolve().parents[1] / "src"  # 定位 src 目录（tests 的上一级/src）
sys.path.insert(0, str(SRC))           # 把 src 加入搜索路径，免安装即可 import taskman

from taskman.models import Task        # 被测：模型
from taskman.service import TaskService, TaskNotFoundError  # 被测：业务层
from taskman.storage import JsonStorage  # 被测：存储层


class TaskServiceTest(unittest.TestCase):  # 业务层测试类
    def setUp(self):                   # 每个用例前执行：全新临时环境
        self._tmp = tempfile.TemporaryDirectory()  # 创建临时目录对象
        self.addCleanup(self._tmp.cleanup)  # 注册清理：用例结束自动删临时目录
        self.path = Path(self._tmp.name) / "tasks.json"  # 临时数据文件路径
        self.svc = TaskService(JsonStorage(self.path))  # 全新空库的业务实例

    def test_add_assigns_increment_id(self):  # 用例：ID 自增
        t1 = self.svc.add("任务一")     # 加第一条
        t2 = self.svc.add("任务二")     # 加第二条
        self.assertEqual((t1.id, t2.id), (1, 2))  # ID 应为 1、2

    def test_add_rejects_empty_title(self):  # 用例：空标题校验
        with self.assertRaises(ValueError):  # 必须抛 ValueError
            self.svc.add("   ")        # 全空白标题

    def test_persistence_roundtrip(self):  # 用例：落盘后重新加载数据一致
        self.svc.add("持久化", tags=["a"])  # 写入带标签任务
        self.svc.mark_done(1)          # 标记完成
        reloaded = TaskService(JsonStorage(self.path))  # 模拟重启：新实例读同一文件
        task = reloaded.list_tasks(status="all")[0]  # 取回唯一任务
        self.assertEqual(task.title, "持久化")  # 标题一致
        self.assertTrue(task.done)     # 完成状态一致
        self.assertEqual(task.tags, ["a"])  # 标签一致
        self.assertEqual(reloaded.add("新").id, 2)  # 自增游标也恢复了

    def test_done_and_remove(self):    # 用例：完成与删除
        self.svc.add("待删")            # 加一条
        self.assertTrue(self.svc.mark_done(1).done)  # 标记后 done=True
        removed = self.svc.remove(1)   # 删除
        self.assertEqual(removed.title, "待删")  # 返回被删对象
        self.assertEqual(self.svc.list_tasks(status="all"), [])  # 库已空

    def test_missing_id_raises(self):  # 用例：不存在的 ID
        with self.assertRaises(TaskNotFoundError):  # 必须抛业务异常
            self.svc.mark_done(999)    # 999 不存在

    def test_filters_and_stats(self):  # 用例：过滤与统计
        self.svc.add("学Python", tags=["学习"])  # 任务1：学习标签
        self.svc.add("买菜", tags=["生活"])      # 任务2：生活标签
        self.svc.mark_done(2)          # 完成买菜
        pending = self.svc.list_tasks()  # 默认只看待完成
        self.assertEqual([t.title for t in pending], ["学Python"])  # 只剩任务1
        tagged = self.svc.list_tasks(status="all", tag="生活")  # 全状态+标签过滤
        self.assertEqual([t.id for t in tagged], [2])  # 命中任务2
        s = self.svc.stats()           # 统计
        self.assertEqual((s["total"], s["done"], s["pending"]), (2, 1, 1))  # 数量正确
        self.assertEqual(s["tags"], {"学习": 1, "生活": 1})  # 标签计数正确


class CliSmokeTest(unittest.TestCase):  # CLI 冒烟测试：真实子进程跑一遍
    def test_module_invocation(self):  # 用例：python -m taskman 可用
        with tempfile.TemporaryDirectory() as tmp:  # 临时数据目录
            data_file = str(Path(tmp) / "tasks.json")  # 临时数据文件
            # 继承完整系统环境（Windows 缺 SystemRoot 等会出怪问题），追加搜索路径，
            # 并强制子进程用 UTF-8 输出（否则 Windows 管道默认 GBK，下面按 utf-8 解码会炸）
            env = dict(os.environ, PYTHONPATH=str(SRC), PYTHONIOENCODING="utf-8")
            base = [sys.executable, "-m", "taskman", "--file", data_file]  # 公共命令前缀
            r1 = subprocess.run(base + ["add", "冒烟任务"], capture_output=True,  # 跑 add
                                text=True, env=env, encoding="utf-8")  # 文本输出
            self.assertEqual(r1.returncode, 0)  # 退出码 0
            self.assertIn("已添加 #1", r1.stdout)  # 输出含确认信息
            r2 = subprocess.run(base + ["list"], capture_output=True,  # 跑 list
                                text=True, env=env, encoding="utf-8")  # 文本输出
            self.assertIn("冒烟任务", r2.stdout)  # 列表里能看到新任务


if __name__ == "__main__":             # 直接运行本文件时
    unittest.main(verbosity=2)         # 跑全部用例，详细输出
```

### 5.9 运行与验证

**方式一：免安装直接跑**（把 src 加入模块搜索路径）：

```powershell
cd taskman                              # 进入项目根目录
$env:PYTHONPATH = "src"                 # PowerShell：临时设置搜索路径
python -m taskman add "学习 Python 3.15" --tag 学习   # 新增
python -m taskman add "写周报" --tag 工作             # 再加一条
python -m taskman list                  # 查看未完成
python -m taskman done 1                # 完成 1 号
python -m taskman list --status all     # 查看全部
python -m taskman stats                 # 统计
python -m taskman rm 2                  # 删除 2 号
python -m unittest discover -s tests -v # 跑全部测试
```

**方式二：安装成正式命令**（体验 `[project.scripts]` 入口；uv 主线）：

```powershell
uv sync                                 # uv 自动建 .venv 并按 pyproject 安装本项目（含 taskman 入口命令）
uv run taskman --help                   # 在项目环境里运行入口命令（不用激活环境）
uv run taskman add "体验入口命令"        # 数据存 ~/.taskman/tasks.json
# 降级路线（uv 不可用时）：python -m venv .venv → 激活 → python -m pip install -e .
# 注意：安装需要构建后端 hatchling（走镜像下载）；内网受限时用方式一，零下载
```

**实际运行输出**（编写机 Python 3.13.2 实测）：

```text
> python -m taskman add "学习 Python 3.15" --tag 学习
已添加 #1: 学习 Python 3.15
> python -m taskman add "写周报" --tag 工作
已添加 #2: 写周报
> python -m taskman list
[ ] #1 学习 Python 3.15  [学习]
[ ] #2 写周报  [工作]
> python -m taskman done 1
已完成 #1: 学习 Python 3.15
> python -m taskman stats
总数 2 | 已完成 1 | 未完成 1
  标签 学习: 1
  标签 工作: 1
> python -m unittest discover -s tests -v
test_module_invocation (test_taskman.CliSmokeTest.test_module_invocation) ... ok
test_add_assigns_increment_id (test_taskman.TaskServiceTest.test_add_assigns_increment_id) ... ok
test_add_rejects_empty_title (test_taskman.TaskServiceTest.test_add_rejects_empty_title) ... ok
test_done_and_remove (test_taskman.TaskServiceTest.test_done_and_remove) ... ok
test_filters_and_stats (test_taskman.TaskServiceTest.test_filters_and_stats) ... ok
test_missing_id_raises (test_taskman.TaskServiceTest.test_missing_id_raises) ... ok
test_persistence_roundtrip (test_taskman.TaskServiceTest.test_persistence_roundtrip) ... ok
----------------------------------------------------------------------
Ran 7 tests in 0.546s
OK
```

> **随附项目**：本手册交付时附带已组装好的 `taskman/` 项目目录（与上文代码完全一致，已通过上述全部验证），可直接进入目录按「方式一」运行，无需手抄代码。

### 5.10 这个项目练到了什么（对照检查）

| 知识点 | 在项目中的位置 |
|---|---|
| dataclass / field / asdict（3.2） | models.py 的 Task |
| 类型提示 / 前向引用（3.3） | 全部函数签名 |
| pathlib / JSON / 原子写（2.11） | storage.py |
| 自定义异常 / 异常分层（2.10） | service.py 抛、cli.py 捕获 |
| match 分发（2.5） | cli.py 命令路由 |
| argparse 子命令（4.8 思想） | cli.py build_parser |
| logging 入口配置（4.7） | cli.py main |
| unittest / 临时目录 / 冒烟测试（4.6） | tests/ |
| src 布局 / pyproject / 入口命令（4.1/4.2/4.9） | 项目骨架 |

**进阶练习**（由易到难）：
1. 给 `list` 加 `--sort created/ id` 排序选项（练 sorted 的 key）。
2. 给任务加 `due` 截止日期字段，`list` 高亮逾期任务（练 datetime 比较）。
3. 把存储层换成 SQLite（标准库 `sqlite3`），业务层一行不改（体会分层价值）。
4. 用 pytest 重写测试并加参数化（4.6 节）。
5. 加 `export --format csv` 命令（练 csv 模块）。
6. 用 zipapp 打成单文件 `taskman.pyz` 分发给同事（4.9 节）。

---
## 第 6 章 附录

### 6.1 学习路线建议（按序打勾）

```text
第 1 周  环境 + 基础语法
  □ 装好 uv + Python（外网 uv python install 3.15；内网用系统 3.13，见第 1 章）
  □ 跑通第 2 章全部示例，每个都改改参数观察输出
  □ 官方教程 3~5 章对照阅读：docs.python.org/3/tutorial/introduction.html
第 2 周  进阶特性
  □ 跑通第 3 章示例（3.9 节需 3.15）
  □ 重点吃透：dataclass、生成器、装饰器、with
  □ 官方教程 9 章（类）+ itertools/functools 文档浏览一遍
第 3 周  工程化 + 实战
  □ 亲手从零敲出第 5 章 taskman（不要复制粘贴！）
  □ 跑通全部测试，完成 5.10 的练习 1~3
  □ 给自己的小工具写 pyproject + 测试 + 日志
第 4 周起  按需深入
  □ Web 方向：FastAPI 官方教程（fastapi.tiangolo.com，你有 Koa 基础会很快）
  □ 数据方向：pandas 官方 10 分钟入门
  □ 自动化方向：pathlib + subprocess + schedule 组合
  □ 持续跟进：每年 10 月看一次 What's New
```

### 6.2 官方文档速查索引

| 主题 | 链接 |
|---|---|
| 教程总入口 | https://docs.python.org/3/tutorial/ |
| 内置函数（print/len/sorted…） | https://docs.python.org/3/library/functions.html |
| 内置类型（str/list/dict/set…） | https://docs.python.org/3/library/stdtypes.html |
| 标准库总索引 | https://docs.python.org/3/library/ |
| pathlib | https://docs.python.org/3/library/pathlib.html |
| dataclasses | https://docs.python.org/3/library/dataclasses.html |
| typing | https://docs.python.org/3/library/typing.html |
| asyncio | https://docs.python.org/3/library/asyncio.html |
| concurrent.futures | https://docs.python.org/3/library/concurrent.futures.html |
| logging | https://docs.python.org/3/library/logging.html |
| argparse | https://docs.python.org/3/library/argparse.html |
| unittest | https://docs.python.org/3/library/unittest.html |
| tomllib | https://docs.python.org/3/library/tomllib.html |
| venv | https://docs.python.org/3/library/venv.html |
| 3.15 新特性 | https://docs.python.org/3/whatsnew/3.15.html |
| 打包指南 | https://packaging.python.org/ |
| PEP 8 代码风格 | https://peps.python.org/pep-0008/ |
| PEP 索引 | https://peps.python.org/ |
| uv | https://docs.astral.sh/uv/ |
| ruff | https://docs.astral.sh/ruff/ |
| pytest | https://docs.pytest.org/ |

### 6.3 Node ↔ Python 对照总表

| 概念 | Node/JS | Python |
|---|---|---|
| 运行时 | node | python（CPython） |
| 版本管理 | nvm | uv python（推荐）/ py install manager |
| 包管理 | npm / pnpm | uv（推荐）/ pip |
| 项目配置 | package.json | pyproject.toml |
| 锁文件 | package-lock / pnpm-lock | uv.lock（pip 用 requirements.txt 快照） |
| 依赖隔离 | node_modules 天然隔离 | venv 虚拟环境（uv 自动创建管理） |
| 运行脚本 | node x.js | python x.py |
| 跑工具 | npx xxx | uv run xxx / python -m xxx |
| 入口命令 | bin 字段 | [project.scripts] |
| 本地链接 | npm link | uv pip install -e . / pip install -e . |
| 发布 | npm publish | uv publish / twine upload |
| lint/格式化 | ESLint + Prettier | Ruff（二合一） |
| 类型 | TypeScript（编译期强制） | 类型提示 + mypy/pyright（静态检查，运行时不强制） |
| 测试 | Jest / vitest | pytest / unittest |
| 日志 | winston / pino | logging |
| 异步 | 天生事件循环 | 默认同步；asyncio 可选 |
| 并行 | worker_threads | threading（IO）/ multiprocessing（CPU） |
| 空值 | null / undefined | None（只有一个） |
| 相等 | ===（避免隐式转换） | ==（本就无隐式转换）；is 比身份 |
| 模板字符串 | `` `${x}` `` | f"{x}" |
| 解构 | const [a,b] = arr | a, b = arr |
| 剩余参数 | ...rest | *args / **kwargs |
| 数组方法链 | map/filter/reduce | 推导式（首选）/ map/filter/functools.reduce |
| 对象 | Object / Map | dict |
| 集合 | Set | set |
| 不可变数组 | Object.freeze | tuple / frozendict（3.15+） |
| 类字段 | constructor + this | __init__ + self |
| toString | toString() | __str__ / __repr__ |
| getter | get x() | @property |
| 模块导出 | export / module.exports | 模块顶层名字即导出，import 引入 |
| 主模块判断 | require.main === module | if __name__ == "__main__" |
| JSON | JSON.parse/stringify | json.loads/dumps（文件用 load/dump） |
| 路径 | path.join | pathlib 的 / 运算符 |
| 环境变量 | process.env.X | os.environ["X"] |
| 退出码 | process.exit(n) | sys.exit(n) / raise SystemExit(n) |

### 6.4 常见错误与排查

| 报错/现象 | 原因 | 解决 |
|---|---|---|
| `IndentationError` / `TabError` | 缩进不一致或混用 Tab/空格 | 统一 4 空格；编辑器开"显示空白字符" |
| `ModuleNotFoundError: No module named 'xxx'` | 包没装 / 装错了环境 | uv 项目：`uv add xxx` 后用 `uv run` 执行；降级路线：确认已激活 venv 再 `python -m pip install xxx`；自己的包检查是否 `uv sync` / `pip install -e .` |
| `SyntaxError: invalid syntax` 指向正常代码 | 上一行少了括号/冒号，或用了高于当前版本的语法 | 检查上一行；`python --version` 对照特性最低版本 |
| `KeyError: 'x'` | dict 取不存在的键 | 用 `d.get("x", 默认值)` |
| `TypeError: 'tuple' object does not support item assignment` | 改了不可变对象 | 换 list，或重新构造 |
| 默认参数越用越脏 | 可变默认参数坑（2.8 节） | 默认值用 None + 函数内新建 |
| Windows 下中文文件乱码 | 旧版 Python 默认 GBK | open 显式 `encoding="utf-8"`（3.15 起默认 UTF-8） |
| `pip install` / `uv add` 超时 | 内网/公网受限 | 配镜像（1.5/1.7 节）或企业内部源；uv 用 `UV_DEFAULT_INDEX` |
| multiprocessing 无限递归启动 | Windows 缺 `if __name__ == "__main__"` 守卫 | 主逻辑必须放守卫内（3.8 节） |
| subprocess 读子进程输出 `UnicodeDecodeError` | Windows 管道默认 GBK，父进程按 UTF-8 解码 | 子进程 env 设 `PYTHONIOENCODING=utf-8`（5.8 节测试用法） |
| PowerShell 激活 venv 报"禁止运行脚本" | 执行策略限制 | `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| `python` 打开应用商店 | Windows 应用执行别名占位 | 关闭别名或改用 `py`（1.2 节） |

### 6.5 升级到 Python 3.15 的检查清单

1. `uv python install 3.15`（内网降级：`py install 3.15` 或独立安装包），`uv run python --version` 验证。
2. 项目 `pyproject.toml` 的 `requires-python` 与 ruff/mypy 的 target 版本同步更新；`uv python pin 3.15`。
3. 重建虚拟环境：删 `.venv` → `uv sync`（降级路线：`py -3.15 -m venv .venv` → 重装依赖）。
4. 跑全量测试；关注 DeprecationWarning（`python -W default` 可显示）。
5. 检查文件 I/O：3.15 默认 UTF-8（PEP 686），若旧代码依赖 Windows GBK 默认行为需显式 `encoding="locale"`。
6. 第三方 C 扩展（numpy 等）确认已发布 cp315 wheel 再升级生产环境。
7. 阅读官方迁移说明：https://docs.python.org/3/whatsnew/3.15.html#porting-to-python-3-15

---

**手册完。** 建议把本手册放进项目仓库随查随用；遇到任何 API 细节，第一反应查 6.2 的官方文档，而不是搜索引擎里的过时博客。
