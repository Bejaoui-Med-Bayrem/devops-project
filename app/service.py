"""Business rules for tasks."""


class TaskService:
    def __init__(self, repository):
        self._repository = repository

    def list_tasks(self):
        return self._repository.list_all()

    def create_task(self, title):
        title = title.strip()
        if not title:
            raise ValueError("title must not be empty")
        return self._repository.add(title)

    def delete_task(self, task_id):
        return self._repository.delete(task_id)
