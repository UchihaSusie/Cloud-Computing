from task import Task


class Volunteer:
    id: int
    name: str
    interested_tasks: list[Task]

    def __init__(self, id: int, name: str):
        self.id = id
        self.name = name
        self.interested_tasks = []

    def __str__(self):
        return f"Volunteer #{self.id}: {self.name}"

    def __repr__(self):
        return f"Volunteer({self.__dict__})"

    def add_interested_task(self, task: Task):
        self.interested_tasks.append(task)

    def remove_interested_task(self, task: Task):
        self.interested_tasks.remove(task)

    def is_interested(self, task: Task) -> bool:
        return task in self.interested_tasks

    def get_preference_score(self, task: Task) -> int:
        """Get preference score for a task based on position in interested_tasks list"""
        if task not in self.interested_tasks:
            return -1  # Not interested
        
        position = self.interested_tasks.index(task)
        # TODO: Magic numbers should be configurable constants
        # Consider creating a config class
        if position == 0:
            return 4  # Top preference
        elif position == 1:
            return 3  # Second choice
        elif position == 2:
            return 2  # Third choice
        else:
            return 1  # Other interested task

    def assign_task(self, task: Task):
        """Assign a task to this volunteer"""
        # TODO: Add validation to prevent duplicate task assignments
        # Current code allows same volunteer to be assigned same task multiple times
        if not hasattr(self, 'assigned_tasks'):
            self.assigned_tasks = []
        self.assigned_tasks.append(task)

    def get_task_count(self) -> int:
        """Get number of assigned tasks"""
        return len(getattr(self, 'assigned_tasks', []))
