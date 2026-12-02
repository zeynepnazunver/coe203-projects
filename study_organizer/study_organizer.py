import json

import os

from datetime import date, datetime


COURSES_FILE = "courses.json"
TASKS_FILE = "tasks.json"
PLAN_FILE = "study_plan.txt"
REPORTS_FOLDER = "reports"


def load_list(filename):
    if not os.path.exists(filename):
        return []

    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)


def save_list(filename, items):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)


def days_left(due_text):
    due = datetime.strptime(due_text, "%Y-%m-%d").date()

    return (due - date.today()).days


def get_due(task):
    return task["due"]


def choose_course(courses):
    list_courses(courses)

    if len(courses) == 0:
        return None

    choice = input("Course number: ").strip()

    if choice.isdigit() and 1 <= int(choice) <= len(courses):
        return courses[int(choice) - 1]

    print("Invalid number.")
    return None


def add_course(courses):
    code = input("Course code (e.g. COE203): ").strip().upper().replace(" ", "")
    name = input("Course name (e.g. Advanced Python): ").strip()

    if code == "" or name == "":
        print("Code and name cannot be empty.")
        return

    for course in courses:
        if course["code"] == code:
            print(code + " already exists.")
            return

    courses.append({"code": code, "name": name})

    save_list(COURSES_FILE, courses)
    print("Course added.")


def list_courses(courses):
    if len(courses) == 0:
        print("No courses yet. Add a course first.")
        return

    for i, course in enumerate(courses, start=1):
        print(f"{i}. {course['code']} - {course['name']}")


def delete_course(courses, tasks):
    course = choose_course(courses)

    if course is None:
        return

    courses.remove(course)

    for task in tasks.copy():
        if task["course"] == course["code"]:
            tasks.remove(task)

    save_list(COURSES_FILE, courses)
    save_list(TASKS_FILE, tasks)
    print(course["code"] + " and its tasks were deleted.")


def add_task(courses, tasks):
    course = choose_course(courses)
    if course is None:
        return

    title = input("Task title (e.g. Homework 1): ").strip()

    while True:
        due = input("Due date (YYYY-MM-DD): ").strip()
        try:
            days_left(due)
            break
        except ValueError:
            print("Invalid date, try again.")

    tasks.append({"course": course["code"], "title": title, "due": due, "done": False})
    save_list(TASKS_FILE, tasks)
    print("Task added.")


def list_tasks(tasks):
    if len(tasks) == 0:
        print("No tasks yet.")
        return

    tasks.sort(key=get_due)

    for i, task in enumerate(tasks, start=1):
        if task["done"]:
            status = "DONE"
        else:
            left = days_left(task["due"])
            if left < 0:
                status = "LATE!"
            elif left == 0:
                status = "TODAY"
            else:
                status = str(left) + " days left"

        print(f"{i}. [{task['course']}] {task['title']} - {task['due']} ({status})")


def mark_done(tasks):
    list_tasks(tasks)
    if len(tasks) == 0:
        return

    choice = input("Task number: ").strip()

    if choice.isdigit() and 1 <= int(choice) <= len(tasks):
        tasks[int(choice) - 1]["done"] = True
        save_list(TASKS_FILE, tasks)
        print("Task marked as done.")
    else:
        print("Invalid number.")


def create_plan(tasks):
    tasks.sort(key=get_due)

    count = 0

    with open(PLAN_FILE, "w", encoding="utf-8") as f:
        title = "STUDY PLAN - " + str(date.today())
        f.write(title + "\n\n")
        print("\n" + title)

        for task in tasks:
            if task["done"]:
                continue

            left = days_left(task["due"])
            if left <= 2:
                priority = "HIGH"
            elif left <= 7:
                priority = "MEDIUM"
            else:
                priority = "LOW"

            line = (f"[{priority}] {task['course']} - {task['title']} "
                    f"(due {task['due']}, {left} days left)")
            f.write(line + "\n")
            print(line)

            count += 1

    print(f"\nStudy plan with {count} task(s) saved to {PLAN_FILE}.")


def create_reports(courses, tasks):
    if len(courses) == 0:
        print("No courses yet.")
        return

    os.makedirs(REPORTS_FOLDER, exist_ok=True)

    for course in courses:
        filename = os.path.join(REPORTS_FOLDER, course["code"] + ".txt")

        count = 0

        with open(filename, "w", encoding="utf-8") as f:
            title = "COURSE REPORT: " + course["code"] + " - " + course["name"]
            f.write(title + "\n\n")
            print("\n" + title)

            for task in tasks:
                if task["course"] == course["code"]:
                    if task["done"]:
                        status = "DONE"
                    else:
                        status = "NOT DONE"
                    line = f"- {task['title']} (due {task['due']}) - {status}"
                    f.write(line + "\n")
                    print(line)
                    count += 1

            if count == 0:
                f.write("No tasks for this course.\n")
                print("No tasks for this course.")

        print("(saved to " + filename + ")")

    print(f"\n{len(courses)} report(s) created.")


def main():
    courses = load_list(COURSES_FILE)
    tasks = load_list(TASKS_FILE)

    while True:
        print("\n===== STUDY ORGANIZER =====")
        print("1. Add course")
        print("2. List courses")
        print("3. Delete course")
        print("4. Add task")
        print("5. List tasks")
        print("6. Mark task as done")
        print("7. Create study plan")
        print("8. Create course reports")
        print("0. Exit")
        choice = input("Choice: ").strip()

        if choice == "1":
            add_course(courses)
        elif choice == "2":
            list_courses(courses)
        elif choice == "3":
            delete_course(courses, tasks)
        elif choice == "4":
            add_task(courses, tasks)
        elif choice == "5":
            list_tasks(tasks)
        elif choice == "6":
            mark_done(tasks)
        elif choice == "7":
            create_plan(tasks)
        elif choice == "8":
            create_reports(courses, tasks)
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


main()
