# 文件：src/taskman/__main__.py
"""支持 python -m taskman 方式运行。"""            # 模块 docstring
from taskman.cli import main                       # 绝对导入入口函数

if __name__ == "__main__":                         # 仅作为脚本/模块运行时执行
    raise SystemExit(main())                       # 用 main 的返回值作为进程退出码
