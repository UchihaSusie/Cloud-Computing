from assignment_server import AssignmentServer
from util import load_tasks, load_volunteers


def main():
    tasks = load_tasks("tasks.csv")
    volunteers = load_volunteers("volunteers.csv", tasks)

    server = AssignmentServer(tasks, volunteers)
    
    print("=" * 60)
    print("ORIGINAL ALGORITHM")
    print("=" * 60)
    server.assign_tasks()
    server.print_assignments()

    # NEW: Task 1, 2, 3 implementations
    print("=" * 60)
    print("ENHANCED TASK ASSIGNMENT WITH SATISFACTION SCORING")
    print("=" * 60)

    # Test enhanced algorithm (Task 1 & 2)
    print("\n1. ENHANCED ALGORITHM (with satisfaction scoring & multi-person tasks)")
    print("-" * 60)
    server.assign_tasks_with_satisfaction()
    server.print_assignments_with_scores()
    enhanced_score = server.calculate_satisfaction_score()
    server.print_satisfaction_summary()

    # Test improved algorithm (Task 3)
    print("\n2. IMPROVED ALGORITHM (greedy optimization)")
    print("-" * 60)
    server.assign_tasks_improved()
    server.print_assignments_with_scores()
    improved_score = server.calculate_satisfaction_score()
    server.print_satisfaction_summary()

    # Compare results (Task 3)
    print("\n3. ALGORITHM COMPARISON")
    print("-" * 60)
    print(f"Enhanced Algorithm Score:  {enhanced_score}")
    print(f"Improved Algorithm Score:  {improved_score}")
    print(f"Improvement:               {improved_score - enhanced_score}")
    
    if improved_score > enhanced_score:
        print("Improved algorithm performs better!")
    elif improved_score == enhanced_score:
        print("Both algorithms perform equally")
    else:
        print("Enhanced algorithm performs better")


if __name__ == "__main__":
    main()