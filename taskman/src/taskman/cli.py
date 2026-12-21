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
