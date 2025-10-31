import unittest
from task import Task
from volunteer import Volunteer
from assignment_server import AssignmentServer


class TestVolunteer(unittest.TestCase):
    
    def test_preference_score_edge_cases(self):
        task = Task(1, "Task 1", "Description 1")
        volunteer = Volunteer(1, "Test Volunteer")
        
        self.assertEqual(volunteer.get_preference_score(task), -1)
        
        volunteer.add_interested_task(task)
        self.assertEqual(volunteer.get_preference_score(task), 4)


class TestAssignmentServer(unittest.TestCase):
    
    def setUp(self):
        self.task1 = Task(1, "Task 1", "Description 1", 1)
        self.task2 = Task(2, "Task 2", "Description 2", 3)
        
        self.volunteer1 = Volunteer(1, "Volunteer 1")
        self.volunteer1.add_interested_task(self.task1)
        
        self.volunteer2 = Volunteer(2, "Volunteer 2")
        self.volunteer2.add_interested_task(self.task2)
        
        self.tasks = {1: self.task1, 2: self.task2}
        self.volunteers = {1: self.volunteer1, 2: self.volunteer2}
        self.server = AssignmentServer(self.tasks, self.volunteers)
    
    def test_insufficient_volunteers_for_multi_person_task(self):
        assignments = self.server.assign_tasks_with_satisfaction()
        
        self.assertLessEqual(len(assignments[self.task2]), 2)
        self.assertGreater(len(assignments[self.task2]), 0)
    
    def test_no_interested_volunteers(self):
        task3 = Task(3, "Unwanted Task", "Nobody wants this", 1)
        self.tasks[3] = task3
        
        server_with_unwanted = AssignmentServer(self.tasks, self.volunteers)
        assignments = server_with_unwanted.assign_tasks_with_satisfaction()
        
        self.assertIsNotNone(assignments.get(task3))
        self.assertGreater(len(assignments[task3]), 0)
    
    def test_satisfaction_score_with_overwork_penalty(self):
        tasks = {}
        volunteers = {}
        
        for i in range(1, 6):
            tasks[i] = Task(i, f"Task {i}", f"Description {i}", 1)
        
        for i in range(1, 3):
            volunteers[i] = Volunteer(i, f"Volunteer {i}")
            for task in tasks.values():
                volunteers[i].add_interested_task(task)
        
        server = AssignmentServer(tasks, volunteers)
        server.assign_tasks_with_satisfaction()
        
        score = server.calculate_satisfaction_score()
        
        self.assertIsInstance(score, int)


class TestUtil(unittest.TestCase):
    
    def test_load_tasks_with_volunteers_needed(self):
        from util import load_tasks
        
        try:
            tasks = load_tasks("tasks.csv")
            
            self.assertGreater(len(tasks), 0)
            for task in tasks.values():
                self.assertIsInstance(task.volunteers_needed, int)
                self.assertGreaterEqual(task.volunteers_needed, 1)
                
        except FileNotFoundError:
            self.skipTest("tasks.csv file not found")


if __name__ == '__main__':
    unittest.main(verbosity=2)
