from task import Task
from volunteer import Volunteer


class AssignmentServer:
    tasks: dict[int, Task]
    volunteers: dict[int, Volunteer]
    assignments: dict[Task, Volunteer]

    def __init__(self, tasks: dict[int, Task], volunteers: dict[int, Volunteer]):
        self.tasks = tasks
        self.volunteers = volunteers
        self.assignments = {}
        # TODO: Add logging configuration and initialization logging

    def get_interested_volunteers(self, task: Task) -> list[Volunteer]:
        return [
            volunteer for volunteer in self.volunteers.values()
            if volunteer.is_interested(task)
        ]

    def assign_tasks(self):
        for task in self.tasks.values():
            interested_volunteers = self.get_interested_volunteers(task)
            if len(interested_volunteers) > 0:
                self.assignments[task] = interested_volunteers[0]
            else:
                # TODO: Handle edge case when no volunteers exist
                # This will raise IndexError if volunteers list is empty
                self.assignments[task] = list(self.volunteers.values())[0]

    def print_assignments(self):
        for task in self.tasks.values():
            assignee = self.assignments.get(task)
            print(task)
            if assignee:
                print(f"    Assigned to {assignee}")
            else:
                print(f"    Unassigned")
            print()

    # NEW METHODS ADDED BELOW (Task 1, 2, 3 implementations)
    
    def assign_tasks_with_satisfaction(self):
        """Enhanced assignment algorithm with satisfaction scoring and multi-person support"""
        # TODO: Add info logging for algorithm start and completion
        # Clear previous assignments
        for volunteer in self.volunteers.values():
            volunteer.assigned_tasks = []
        self.assignments = {}
        
        # Create new assignments dict to support multiple volunteers per task
        multi_assignments = {}
        
        for task in self.tasks.values():
            interested_volunteers = self.get_interested_volunteers(task)
            interested_volunteers.sort(key=lambda v: v.get_preference_score(task), reverse=True)
            
            assigned_volunteers = []
            
            # Assign interested volunteers first
            for i in range(min(task.volunteers_needed, len(interested_volunteers))):
                volunteer = interested_volunteers[i]
                volunteer.assign_task(task)
                assigned_volunteers.append(volunteer)
            
            # Fill remaining slots with available volunteers
            while len(assigned_volunteers) < task.volunteers_needed:
                min_tasks = min(v.get_task_count() for v in self.volunteers.values())
                available_volunteers = [v for v in self.volunteers.values() 
                                      if v.get_task_count() == min_tasks and v not in assigned_volunteers]
                if available_volunteers:
                    volunteer = available_volunteers[0]
                    volunteer.assign_task(task)
                    assigned_volunteers.append(volunteer)
                else:
                    break
            
            multi_assignments[task] = assigned_volunteers
            self.assignments[task] = assigned_volunteers[0] if assigned_volunteers else None
        
        return multi_assignments

    def assign_tasks_improved(self):
        """Improved greedy algorithm for better satisfaction scores"""
        # Clear previous assignments
        for volunteer in self.volunteers.values():
            volunteer.assigned_tasks = []
        self.assignments = {}
        
        # Create all possible task-volunteer combinations with scores
        combinations = []
        for task in self.tasks.values():
            for volunteer in self.volunteers.values():
                score = volunteer.get_preference_score(task)
                combinations.append((score, task, volunteer))
        
        combinations.sort(key=lambda x: x[0], reverse=True)
        
        task_assignments = {task: [] for task in self.tasks.values()}
        
        # Greedy assignment: prioritize high-satisfaction assignments
        for score, task, volunteer in combinations:
            if (len(task_assignments[task]) >= task.volunteers_needed or 
                volunteer in task_assignments[task]):
                continue
            
            # TODO: Magic number 2 should be configurable

            if score >= 2 or volunteer.get_task_count() < 2:
                volunteer.assign_task(task)
                task_assignments[task].append(volunteer)
        
        # Fill remaining slots with any available volunteers
        for task in self.tasks.values():
            while len(task_assignments[task]) < task.volunteers_needed:
                min_tasks = min(v.get_task_count() for v in self.volunteers.values())
                available_volunteers = [v for v in self.volunteers.values() 
                                      if v.get_task_count() == min_tasks and v not in task_assignments[task]]
                if available_volunteers:
                    volunteer = available_volunteers[0]
                    volunteer.assign_task(task)
                    task_assignments[task].append(volunteer)
                else:
                    break
        
        # Update assignments for backward compatibility
        for task, volunteers in task_assignments.items():
            self.assignments[task] = volunteers[0] if volunteers else None
        
        return task_assignments

    def calculate_satisfaction_score(self) -> int:
        """Calculate overall satisfaction score based on README requirements"""
        total_score = 0
        
        # Calculate base scores for each assignment
        for volunteer in self.volunteers.values():
            for task in getattr(volunteer, 'assigned_tasks', []):
                preference_score = volunteer.get_preference_score(task)
                total_score += preference_score
        
        # Calculate overwork penalty
        if self.volunteers:

            total_tasks = sum(task.volunteers_needed for task in self.tasks.values())
            fair_max_tasks = (total_tasks + len(self.volunteers) - 1) // len(self.volunteers)
            
            for volunteer in self.volunteers.values():
                overwork = max(0, volunteer.get_task_count() - fair_max_tasks)
                total_score -= overwork  # 1 point penalty per overworked task
        
        # TODO: Add info logging for total satisfaction score
        return total_score

    def print_assignments_with_scores(self):
        """Print assignments with preference scores"""
        for task in self.tasks.values():
            print(task)
            # Find volunteers assigned to this task
            assigned_volunteers = []
            for volunteer in self.volunteers.values():
                if hasattr(volunteer, 'assigned_tasks') and task in volunteer.assigned_tasks:
                    assigned_volunteers.append(volunteer)
            
            if assigned_volunteers:
                for volunteer in assigned_volunteers:
                    preference_score = volunteer.get_preference_score(task)
                    print(f"    Assigned to {volunteer} (preference score: {preference_score})")
            else:
                print(f"    Unassigned")
            print()

    def print_satisfaction_summary(self):
        """Print satisfaction score and volunteer workload summary"""
        score = self.calculate_satisfaction_score()
        print(f"Overall Satisfaction Score: {score}")
        
        print("\nVolunteer Workload:")
        for volunteer in self.volunteers.values():
            print(f"  {volunteer}: {volunteer.get_task_count()} tasks")
        print()

