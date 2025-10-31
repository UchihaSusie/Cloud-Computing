import csv

class Task:
    id: int
    name: str
    description: str
    volunteers_needed: int  # Add this new field

    def __init__(self, id: int, name: str, description: str, volunteers_needed: int = 1):
        self.id = id
        self.name = name
        self.description = description
        self.volunteers_needed = volunteers_needed  # Add this line

    def __str__(self):
        return f"Task #{self.id}: {self.name}"

    def __repr__(self):
        return f"Task({self.__dict__})"
