import json
import os
from datetime import date, datetime

DATA_FILE = "data.json"

DEFAULT_DATA = {
    "total_xp": 0,
    "level": 1,
    "current_streak": 0,
    "longest_streak": 0,
    "total_duration": 0,
    "sessions": []
}


def load_data():
    """Load data from JSON file, or create it with defaults if missing/corrupt."""
    if not os.path.exists(DATA_FILE):
        return DEFAULT_DATA.copy()
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        print("Warning: data.json was corrupt or unreadable. Starting fresh.")
        return DEFAULT_DATA.copy()


def save_data(data):
    """Save data to JSON file."""
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=4)
    except IOError as e:
        print(f"Error saving data: {e}")


def add_study_session(data):
    subject = input("Enter your subject name: ").strip()
    if not subject:
        print("Subject name cannot be empty!")
        return

    try:
        duration = int(input("Enter the duration in minutes: "))
        if duration <= 0:
            print("Duration must be a positive number!")
            return
    except ValueError:
        print("Invalid input! Duration must be a number.")
        return

    xp_earned = duration // 10

    # Update streak BEFORE appending the new session
    update_streaks(data)

    session = {
        "subject": subject,
        "duration": duration,
        "date": str(date.today()),
        "xp_earned": xp_earned
    }

    data["sessions"].append(session)
    data["total_xp"] += xp_earned
    data["total_duration"] += duration          # FIX: was never updated
    data["level"] = max(1, data["total_xp"] // 50)

    save_data(data)
    print(f"Session saved! You earned {xp_earned} XP. Total XP: {data['total_xp']} | Level: {data['level']}")


def statistics(data):
    if not data["sessions"]:
        print("No sessions recorded yet. Start studying!")
        return

    total_sessions = len(data["sessions"])
    total_minutes = sum(s["duration"] for s in data["sessions"])
    total_hours = total_minutes / 60

    print("\n--- Study Statistics ---")
    print(f"Total sessions completed : {total_sessions}")
    print(f"Total time studied       : {total_hours:.1f} hours ({total_minutes} minutes)")
    print(f"Total XP earned          : {data['total_xp']}")
    print(f"Current Level            : {data['level']}")

    # Most studied subject
    subject_time = {}
    for session in data["sessions"]:
        subj = session["subject"]
        subject_time[subj] = subject_time.get(subj, 0) + session["duration"]

    most_studied = max(subject_time, key=subject_time.get)
    print(f"Most studied subject     : {most_studied} ({subject_time[most_studied]} mins)")
    print("------------------------\n")


def update_streaks(data):
    """Update streak based on the last session date."""
    if not data["sessions"]:
        # Very first session ever
        data["current_streak"] = 1
        data["longest_streak"] = max(data["longest_streak"], 1)
        return

    last_session = data["sessions"][-1]
    last_date = datetime.strptime(last_session["date"], "%Y-%m-%d").date()
    today = date.today()
    difference = (today - last_date).days

    if difference == 0:
        # Already studied today, no streak change
        return
    elif difference == 1:
        # Studied yesterday — streak continues
        data["current_streak"] += 1
    else:
        # Streak broken — reset to 1 for today
        data["current_streak"] = 1

    if data["current_streak"] > data["longest_streak"]:
        data["longest_streak"] = data["current_streak"]


def show_streaks(data):
    print("\n--- Streak Info ---")
    print(f"Current streak : {data['current_streak']} days")
    print(f"Longest streak : {data['longest_streak']} days")
    print("-------------------\n")


def main_menu():
    data = load_data()

    print("=" * 35)
    print("   Welcome to Study Tracker! 📚")
    print("=" * 35)

    while True:
        print("\n1. Start Study Session")
        print("2. View Statistics")
        print("3. View Streaks")
        print("4. Exit")

        try:
            choice = int(input("Enter your choice: "))
        except ValueError:
            print("Invalid input! Please enter a number (1-4).")
            continue

        if choice == 1:
            add_study_session(data)
        elif choice == 2:
            statistics(data)
        elif choice == 3:
            show_streaks(data)
        elif choice == 4:
            print("Thank you for using Study Tracker! Keep it up! 🚀")
            break
        else:
            print("Invalid choice! Please enter 1, 2, 3, or 4.")


main_menu()
