from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TaskStorage:
    tasks: dict[int, dict] = field(default_factory=dict)
    next_id: int = 1

    def create(self, payload: dict, owner_id: int) -> dict:
        task = {"id": self.next_id, **payload, "owner_id": owner_id}
        self.tasks[self.next_id] = task
        self.next_id += 1
        return task

    def get(self, task_id: int) -> dict | None:
        return self.tasks.get(task_id)

    def list_for_user(
        self,
        owner_id: int,
        status: str | None = None,
        min_priority: int | None = None,
    ) -> list[dict]:
        result = [task for task in self.tasks.values() if task["owner_id"] == owner_id]
        if status is not None:
            result = [task for task in result if task["status"] == status]
        if min_priority is not None:
            result = [task for task in result if task["priority"] >= min_priority]
        return result

    def update_status(self, task_id: int, status: str) -> dict | None:
        task = self.tasks.get(task_id)
        if task is None:
            return None
        task["status"] = status
        return task

    def delete(self, task_id: int) -> bool:
        return self.tasks.pop(task_id, None) is not None

    def stats(self) -> dict:
        by_status = {"todo": 0, "in_progress": 0, "done": 0}
        for task in self.tasks.values():
            by_status[task["status"]] += 1
        return {"total_tasks": len(self.tasks), "by_status": by_status}

    def reset(self) -> None:
        self.tasks.clear()
        self.next_id = 1


storage = TaskStorage()
