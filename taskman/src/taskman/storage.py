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
