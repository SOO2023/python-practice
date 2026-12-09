import csv
import json
import sys
from typing import Literal


class BaseModel:
    def to_dict(self) -> dict:
        return self.__dict__.copy()


class Attendee(BaseModel):
    __total_registered: int = 0

    def __init__(
        self,
        name: str,
        email: str,
        phone: str,
        ticket_type: Literal["Regular", "VIP"],
    ) -> None:
        self.name = name
        self.email = email.lower()
        self.phone = phone
        self.ticket_type = ticket_type

        # increment head count
        self.__increment_headcount()

    @classmethod
    def __increment_headcount(cls) -> None:
        cls.__total_registered += 1

    @classmethod
    def total_registered(cls):
        return cls.__total_registered

    def __str__(self) -> str:
        return f"{self.name} ({self.email} - {self.ticket_type})"


class Session(BaseModel):
    def __init__(
        self,
        title: str,
        speaker: str,
        capacity: int,
        attendees: list[str] | None = None,
    ) -> None:
        self.title = title
        self.speaker = speaker
        self.capacity = capacity
        self.attendees = attendees or []

    def __str__(self) -> str:
        return f"{self.title} by {self.speaker} - {len(self.attendees)}/{self.capacity} seats taken"

    def is_full(self) -> bool:
        return len(self.attendees) == self.capacity

    def available_seats(self) -> int:
        return self.capacity - len(self.attendees)

    def add_attendee(self, email: str) -> bool:
        if self.is_full():
            print("\nSession is full")
            return False

        if email.lower() in self.attendees:
            print("\nEmail already added")
            return False

        self.attendees.append(email.lower())
        return True

    def remove_attendee(self, email: str) -> bool:
        try:
            self.attendees.remove(email.lower())
            return True
        except ValueError:
            return False


# helper function to validate integer input
def validate_input_options(text: str, options: list[int]) -> int:
    """Helper func to validate input if the options are integers"""
    min_, max_ = min(options), max(options)
    range = f"{min_} to {max_}" if len(options) > 2 else f"{min_} or {max_}"

    while True:
        try:
            option = int(input(text))
            if option not in options:
                raise ValueError
            break
        except ValueError:
            print(
                f"\nInvalid input. Select {'from' if len(options) > 2 else 'either'} {range}"
            )
            continue

    return option


def register_attendee(attendees: dict[str, Attendee]) -> None:
    name: str = input("\nEnter your name: ")
    email: str = input("Enter your email: ").lower()
    phone: str = input("Enter your phone: ")
    ticket_type: int = validate_input_options(
        "Enter ticket type [1 -> Regular or 2 -> VIP): ", [1, 2]
    )

    if email in attendees:
        print("\nEmail already exists")
        return

    attendees[email] = Attendee(
        name=name,
        email=email,
        phone=phone,
        ticket_type="VIP" if ticket_type == 2 else "Regular",
    )

    print("\nRegistration completed successfully!")


def sign_up_for_session(
    attendees: dict[str, Attendee], sessions: dict[str, Session]
) -> None:
    email: str = input("\nEnter your signup email: ").lower()
    title_map = {i: title for i, title in enumerate(sessions, start=1)}
    title_option: int = validate_input_options(
        "Which session would you like to attend?\n"
        + "\n".join(f"{i}. {title}" for i, title in title_map.items())
        + "\n: ",
        list(title_map.keys()),
    )

    if email not in attendees:
        print("\nYou aint registered yet")
        return

    session = sessions[title_map[title_option]]
    is_added = session.add_attendee(email)

    if is_added:
        print(f"\nYou have been booked for the {session.title!r} session.")


def search_attendee(attendees: dict[str, Attendee], query: str) -> list[Attendee]:
    results = []

    for attendee in attendees.values():
        if (
            query.lower() in attendee.name.lower()
            or query.lower() in attendee.email.lower()
        ):
            results.append(attendee)

    return results


def find_attendee_sessions(sessions: dict[str, Session], email: str) -> list[str]:
    results = []

    for session in sessions.values():
        if email.lower() in session.attendees:
            results.append(session.title)

    return results


def save_attendees(
    attendees: dict[str, Attendee], filename: str = "attendees.csv"
) -> None:
    attendees_list = list(attendees.values())
    fieldnames = ["name", "email", "phone", "ticket_type"]

    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        csv_writer = csv.DictWriter(f, fieldnames=fieldnames)

        csv_writer.writeheader()

        for attendee in attendees_list:
            csv_writer.writerow(attendee.to_dict())


def save_sessions(sessions: dict[str, Session], filename: str = "sessions.csv") -> None:
    sessions_list = list(sessions.values())
    fieldnames = ["title", "speaker", "capacity", "attendees"]

    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        csv_writer = csv.DictWriter(f, fieldnames=fieldnames)

        csv_writer.writeheader()

        for session in sessions_list:
            session_data = session.to_dict()
            session_data["attendees"] = json.dumps(session_data["attendees"])

            csv_writer.writerow(session_data)


default_sessions = {
    "Python Fundamentals": Session(
        title="Python Fundamentals", speaker="John Peter", capacity=30
    ),
    "Machine Learning": Session(
        title="Machine Learning", speaker="Sarah James", capacity=3
    ),
    "Data Science": Session(title="Data Science", speaker="David Smith", capacity=15),
}


def load_sessions(filename: str = "sessions.csv") -> dict[str, Session]:
    sessions = {}

    try:
        with open(filename, mode="r", newline="", encoding="utf-8") as f:
            csv_reader = csv.DictReader(f)

            for row in csv_reader:
                session = Session(
                    title=row["title"],
                    speaker=row["speaker"],
                    capacity=int(row["capacity"]),
                    attendees=json.loads(row["attendees"]),
                )

                sessions[session.title] = session

    except FileNotFoundError:
        pass

    return sessions or default_sessions


def load_attendees(filename: str = "attendees.csv") -> dict[str, Attendee]:
    attendees = {}

    try:
        with open(filename, mode="r", newline="", encoding="utf-8") as f:
            csv_reader = csv.DictReader(f)

            for row in csv_reader:
                attendee = Attendee(
                    name=row["name"],
                    email=row["email"],
                    phone=row["phone"],
                    ticket_type=row["ticket_type"],
                )

                attendees[attendee.email] = attendee

    except FileNotFoundError:
        pass

    return attendees


def event_summary(sessions: dict[str, Session], attendees: dict[str, Attendee]) -> None:
    print()
    print("=" * 20, "Session Report", "=" * 20)
    print(f"{'Title':<25} {'Speaker':<15} {'Enrolment':<12}")
    print("-" * 55)
    for session in sessions.values():
        enrolment = (
            "[FULL]"
            if session.is_full()
            else f"{f'{len(session.attendees)}/{session.capacity} seats':<12}"
        )

        print(f"{session.title:<25} {session.speaker:<15} {enrolment:<12}")
    print("-" * 55)
    print(f"Total registered attendees: {len(attendees.values()):,}")
    print(
        f"Total session sign-ups: {sum(len(sess.attendees) for sess in sessions.values()):,}"
    )
    print(
        f"Total VIP sign-ups: {sum(attd.ticket_type == 'VIP' for attd in attendees.values()):,}"
    )
    print("-" * 55)


if __name__ == "__main__":
    print("========== EVENT MANAGEMENT SYSTEM ==========")
    attendees = load_attendees()
    sessions = load_sessions()

    while True:
        print(
            "\n1. Register Attendee\n2. Sign Up for Session\n3. Search Attendee\n4. Event Summary\n5. Save & Exit\n"
        )
        option = validate_input_options("Select an option [1 - 5]: ", list(range(1, 6)))

        if option == 1:
            register_attendee(attendees)
        elif option == 2:
            sign_up_for_session(attendees, sessions)
        elif option == 3:
            query = input("\nEnter search query: ")
            results = search_attendee(attendees, query)
            if not results:
                print("No attendee found")

            print(f"\nFound {len(results)} result{'s' if len(results) > 1 else ''}\n")
            print("-" * 80)
            for i, attendee in enumerate(results, start=1):
                session_titles = sorted(
                    find_attendee_sessions(sessions, attendee.email)
                )
                print(
                    f"{i}.\t | Name: {attendee.name:}\n\t | Email: {attendee.email}\n\t | "
                    f"Sessions: {', '.join(session_titles) if session_titles else 'N/A'}"
                )
                print("-" * 80)
        elif option == 4:
            event_summary(sessions, attendees)
        else:
            save_attendees(attendees)
            save_sessions(sessions)
            sys.exit()
