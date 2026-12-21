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
