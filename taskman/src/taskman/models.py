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
