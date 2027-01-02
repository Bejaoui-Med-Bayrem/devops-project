"""Data access: stores tasks in memory."""


class TaskRepository:
    def __init__(self):
        self._tasks = {}
        self._next_id = 1

    def list_all(self):
        return list(self._tasks.values())

    def add(self, title):
        task = {"id": self._next_id, "title": title}
        self._tasks[task["id"]] = task
        self._next_id += 1
        return task

    def delete(self, task_id):
        return self._tasks.pop(task_id, None) is not None
