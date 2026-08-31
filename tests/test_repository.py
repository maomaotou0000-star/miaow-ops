from miaow_ops.models import OpsTask
from miaow_ops.repository import TaskRepository


def test_task_lifecycle(tmp_path):
    repository = TaskRepository(tmp_path / "tasks.db")
    task_id = repository.add(OpsTask(None, "Review ads", "Owner", "2026-08-28", "High"))
    assert repository.list()[0].title == "Review ads"
    repository.set_status(task_id, "Done")
    assert repository.list()[0].status == "Done"


def test_seed_only_populates_empty_database(tmp_path):
    repository = TaskRepository(tmp_path / "tasks.db")
    tasks = [OpsTask(None, "Initial", "Owner", "2026-08-28")]
    repository.seed_if_empty(tasks)
    repository.seed_if_empty(tasks)
    assert len(repository.list()) == 1

