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
