import json
import os

DATA_FILE = "museum_data.json"

# Calsses
class Exhibit:
    # Represents a museum exhibit or collection.
    def __init__(self, exhibitId, name, active=True):
        self.exhibitId = exhibitId
        self.name = name
        self.active = active

    def to_dict(self):
        return {
            "exhibitId": self.exhibitId,
            "name": self.name,
            "active": self.active,
        }

    # Display for Administrator
    def displayForAdmin(self):
        print("--------------------------------------------------")
        print(f"Exhibit ID: {self.exhibitId}")
        title = self.name.split(":", 1)[0]
        print(f"Name: {title}")
        print("Description:")
        print(self.name)

    def __repr__(self):
        return f"Exhibit({self.exhibitId}, {self.name!r})"


class Tour:
    def __init__(self, tourId, exhibit, guideName, dateTime, capacity):
        if capacity <= 0:
            raise ValueError("capacity must be positive")

        self.tourId = tourId
        self.exhibit = exhibit
        self.guideName = guideName
        self.dateTime = dateTime
        self.capacity = capacity
        self.bookings = []
        self.notes = []

    def hasSpace(self):
        active_count = sum(1 for b in self.bookings if b.status != "cancelled")
        return active_count < self.capacity

    def addNote(self, noteText):
        note = noteText.strip()
        if note:
            self.notes.append(note)

    def to_dict(self):
        return {
            "tourId": self.tourId,
            "exhibitId": self.exhibit.exhibitId,
            "guideName": self.guideName,
            "dateTime": self.dateTime,
            "capacity": self.capacity,
            "notes": list(self.notes)
        }

    # Display for visitor
    def displayForVisitor(self):
        active_count = sum(1 for b in self.bookings if b.status != "cancelled")
        available = self.capacity - active_count

        print("--------------------------------------------------")
        print(f"Tour ID: {self.tourId}")
        print(f"Tour: {self.exhibit.name.split(':', 1)[0]}")
        print(f"Guide: {self.guideName}")
        print(f"Time: {self.dateTime}")
        print(f"Capacity: {available}/{self.capacity}")
        print("Description:")
        print(self.exhibit.name)

    # Display for Guide
    def displayForGuide(self):
        active_count = sum(1 for b in self.bookings if b.status != "cancelled")
        available = self.capacity - active_count

        print("--------------------------------------------------")
        print(f"Tour ID: {self.tourId}")
        print(f"Exhibit: {self.exhibit.name.split(':', 1)[0]}")
        print(f"Guide: {self.guideName}")
        print(f"Time: {self.dateTime}")
        print(f"Capacity: {available}/{self.capacity}")
        print(f"Total bookings: {len(self.bookings)}")
        if self.notes:
            print("Notes:")
            for n in self.notes:
                print(f"- {n}")

    def __repr__(self):
        active_count = sum(1 for b in self.bookings if b.status != "cancelled")
        return (
            f"Tour({self.tourId}, exhibit={self.exhibit.name!r}, "
            f"guide={self.guideName!r}, time={self.dateTime!r}, "
            f"capacity={self.capacity}, booked={active_count})"
        )


class Booking:
    # Represents a reservation of one visitor in one tour, with attendance status.
    def __init__(self, bookingId, visitorName, tour, status="reserved"):
        self.bookingId = bookingId
        self.visitorName = visitorName
        self.tour = tour
        # status: "reserved", "cancelled", "present", "no-show"
        self.status = status

    def to_dict(self):
        return {
            "bookingId": self.bookingId,
            "visitorName": self.visitorName,
            "tourId": self.tour.tourId,
            "status": self.status,
        }

    def displayForVisitor(self):
        print("--------------------------------------------------")
        print(f"Booking ID: {self.bookingId}")
        print(f"Status: {self.status}")
        print(f"Tour ID: {self.tour.tourId}")
        print(f"Tour: {self.tour.exhibit.name.split(':', 1)[0]}")
        print(f"Guide: {self.tour.guideName}")
        print(f"Time: {self.tour.dateTime}")

    def displayForGuide(self):
        print("--------------------------------------------------")
        print(f"Booking ID: {self.bookingId}")
        print(f"Visitor: {self.visitorName}")
        print(f"Status: {self.status}")
        print(f"Tour ID: {self.tour.tourId}")
        print(f"Tour: {self.tour.exhibit.name.split(':', 1)[0]}")
        print(f"Time: {self.tour.dateTime}")

    def __repr__(self):
        return (f"Booking({self.bookingId}, visitor={self.visitorName!r}, "
                f"tourId={self.tour.tourId}, status={self.status!r})")


class MuseumSystem:
    # Singleton that manages exhibits, tours, bookings, and users.
    _instance = None

    @classmethod
    def getInstance(cls):
        if cls._instance is None:
            cls._instance = MuseumSystem()
        return cls._instance

    def __init__(self):
        if MuseumSystem._instance is not None:
            raise RuntimeError("Use MuseumSystem.getInstance() instead.")

        self.exhibits = []
        self.tours = []
        self.bookings = []
        self.users = [] 

        self._nextExhibitId = 1
        self._nextTourId = 1
        self._nextBookingId = 1

    # Exhibits(Administrator)
    def addExhibit(self, name):
        if not name or not name.strip():
            raise ValueError("Exhibit name cannot be empty.")
        exhibit = Exhibit(self._nextExhibitId, name.strip())
        self._nextExhibitId += 1
        self.exhibits.append(exhibit)
        return exhibit

    def listExhibits(self, onlyActive=False):
        return list(self.exhibits)

    def findExhibitById(self, exhibitId):
        return next((e for e in self.exhibits if e.exhibitId == exhibitId), None)

    def editExhibitName(self, exhibitId, newName):
        ex = self.findExhibitById(exhibitId)
        if ex is None:
            print(f"[ERROR] Exhibit {exhibitId} not found.")
            return False
        if not newName or not newName.strip():
            print("[ERROR] New name cannot be empty.")
            return False
        ex.name = newName.strip()
        print(f"[OK] Exhibit {exhibitId} renamed to {ex.name}.")
        return True

    # Tours(Guide/Administrator/Visitor)
    def addTour(self, exhibit, guideName, dateTime, capacity):
        if exhibit not in self.exhibits:
            raise ValueError("Exhibit must be registered in the system.")
        if not guideName or not guideName.strip():
            raise ValueError("Guide name cannot be empty!")
        if not dateTime or not dateTime.strip():
            raise ValueError("Date cannot be empty!")
        tour = Tour(self._nextTourId, exhibit, guideName.strip(), dateTime.strip(), capacity)
        self._nextTourId += 1
        self.tours.append(tour)
        return tour

    def listTours(self, onlyActiveExhibits=True):
        return list(self.tours)

    def findTourById(self, tourId):
        return next((t for t in self.tours if t.tourId == tourId), None)

    def deleteTour(self, tourId, guideName=None):
        tour = self.findTourById(tourId)
        if tour is None:
            print(f"[ERROR] Tour {tourId} not found.")
            return False
        if guideName is not None and tour.guideName != guideName:
            print("[ERROR] You can only delete your own tours.")
            return False
        self.tours.remove(tour)
        # remove related bookings
        self.bookings = [b for b in self.bookings if b.tour != tour]
        print(f"[OK] Tour {tourId} deleted.")
        return True

    # Bookings(Visitor/Guide)
    def bookTour(self, tourId, visitorName):
        if not visitorName or not visitorName.strip():
            print("[ERROR] Visitor name cannot be empty.")
            return None

        tour = self.findTourById(tourId)
        if tour is None:
            print(f"[ERROR] Tour with id {tourId} not found.")
            return None
        if not tour.hasSpace():
            print(f"[INFO] Tour {tourId} is full. Cannot book {visitorName}.")
            return None

        booking = Booking(self._nextBookingId, visitorName.strip(), tour)
        self._nextBookingId += 1
        tour.bookings.append(booking)
        self.bookings.append(booking)
        print(f"[OK] Booking created: {booking}")
        return booking

    def listBookingsForTour(self, tourId):
        tour = self.findTourById(tourId)
        if tour is None:
            print(f"[ERROR] Tour with id {tourId} not found.")
            return []
        return list(tour.bookings)

    def listBookingsForVisitor(self, visitorName):
        return [b for b in self.bookings if b.visitorName == visitorName]

    def cancelBooking(self, bookingId, visitorName):
        booking = next(
            (b for b in self.bookings if b.bookingId == bookingId and b.visitorName == visitorName),
            None
        )
        if booking is None:
            print("[ERROR] Booking not found or does not belong to this visitor.")
            return False
        if booking.status == "cancelled":
            print("[INFO] Booking is already cancelled.")
            return False
        booking.status = "cancelled"
        print(f"[OK] Booking {bookingId} cancelled.")
        return True

    # Attendance & Notes(Guide)
    def markAttendance(self, tourId, bookingId, newStatus, guideName):
        tour = self.findTourById(tourId)
        if tour is None:
            print(f"[ERROR] Tour {tourId} not found.")
            return False
        if tour.guideName != guideName:
            print("[ERROR] You can only mark attendance for your own tours.")
            return False
        booking = next((b for b in tour.bookings if b.bookingId == bookingId), None)
        if booking is None:
            print(f"[ERROR] Booking {bookingId} not found for this tour.")
            return False
        if newStatus not in ("present", "no-show"):
            print("[ERROR] Invalid status. Use 'present' or 'no-show'.")
            return False
        booking.status = newStatus
        print(f"[OK] Booking {bookingId} marked as {newStatus}.")
        return True

    def addTourNote(self, tourId, noteText, guideName):
        tour = self.findTourById(tourId)
        if tour is None:
            print(f"[ERROR] Tour {tourId} not found.")
            return False
        if tour.guideName != guideName:
            print("[ERROR] You can only add notes to your own tours.")
            return False
        tour.addNote(noteText)
        print(f"[OK] Note added to Tour {tourId}.")
        return True

    # Simple Dashboard(Administrator)
    def dashboardSummary(self):
        totalTours = len(self.tours)
        totalBookings = len(self.bookings)
        totalExhibits = len(self.exhibits)
        return {
            "totalExhibits": totalExhibits,
            "activeExhibits": totalExhibits, 
            "totalTours": totalTours,
            "totalBookings": totalBookings,
        }

    def to_dict(self):
        return {
            "users": list(self.users),
            "exhibits": [e.to_dict() for e in self.exhibits],
            "tours": [t.to_dict() for t in self.tours],
            "bookings": [b.to_dict() for b in self.bookings],
            "nextIds": {
                "exhibit": self._nextExhibitId,
                "tour": self._nextTourId,
                "booking": self._nextBookingId,
            },
        }

    def save_to_file(self, filename=DATA_FILE):
        data = self.to_dict()
        try:
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            print(f"[INFO] Data saved to {filename}.")
        except Exception as ex:
            print(f"[ERROR] Could not save data to {filename}: {ex}")


def loadOrInitSystem(filename=DATA_FILE) -> MuseumSystem:
    """
    Load system state from JSON file.
    If the file is missing or unreadable, start with an empty system.
    (We assume the JSON will usually be created/maintained externally.)
    """
    system = MuseumSystem.getInstance()

    if not os.path.exists(filename):
        print(f"[ERROR] Data file {filename} not found. Starting with an empty system.")
        return system

    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as ex:
        print(f"[ERROR] Could not read data file {filename}: {ex}")
        print("[INFO] Starting with an empty system.")
        return system

    # Clear existing in-memory lists just in case
    system.exhibits.clear()
    system.tours.clear()
    system.bookings.clear()
    system.users = []

    # Load users
    for u in data.get("users", []):
        if "name" in u and "role" in u:
            system.users.append({
                "name": u["name"],
                "role": u["role"],
                "password": u.get("password", ""),
            })

    # Load exhibits
    ex_by_id = {}
    for ed in data.get("exhibits", []):
        ex = Exhibit(ed["exhibitId"], ed["name"], ed.get("active", True))
        system.exhibits.append(ex)
        ex_by_id[ex.exhibitId] = ex

    # Load tours
    tour_by_id = {}
    for td in data.get("tours", []):
        ex_id = td["exhibitId"]
        exhibit = ex_by_id.get(ex_id)
        if exhibit is None:
            continue
        t = Tour(td["tourId"], exhibit, td["guideName"], td["dateTime"], td["capacity"])
        t.notes = list(td.get("notes", []))
        system.tours.append(t)
        tour_by_id[t.tourId] = t

    # Load bookings
    for bd in data.get("bookings", []):
        tour = tour_by_id.get(bd["tourId"])
        if tour is None:
            continue
        b = Booking(bd["bookingId"], bd["visitorName"], tour, bd.get("status", "reserved"))
        system.bookings.append(b)
        tour.bookings.append(b)

    # Load next IDs
    next_ids = data.get("nextIds", {})
    if "exhibit" in next_ids:
        system._nextExhibitId = next_ids["exhibit"]
    else:
        system._nextExhibitId = (max(ex_by_id.keys()) + 1) if ex_by_id else 1

    if "tour" in next_ids:
        system._nextTourId = next_ids["tour"]
    else:
        system._nextTourId = (max(tour_by_id.keys()) + 1) if tour_by_id else 1

    if "booking" in next_ids:
        max_booking_id = max((b.bookingId for b in system.bookings), default=0)
        system._nextBookingId = max(next_ids["booking"], max_booking_id + 1)
    else:
        system._nextBookingId = max((b.bookingId for b in system.bookings), default=0) + 1

    print(f"[INFO] Data loaded from {filename}.")
    return system


# Login helpers using users list
def guideLogin(system: MuseumSystem):
    print("\n=== Guide Login ===")
    guides = [u for u in system.users if u.get("role") == "guide"]
    if not guides:
        print("[ERROR] No guide accounts configured.")
        return None

    print("Available guides:")
    for u in guides:
        print("-", u["name"])

    guideName = input("Enter your guide name exactly as shown (or leave blank to cancel): ").strip()
    if not guideName:
        print("Login cancelled.")
        return None

    user = next((u for u in guides if u["name"] == guideName), None)
    if user is None:
        print("[ERROR] Unknown guide name.")
        return None

    password = input("Enter guide password (or leave blank to cancel): ").strip()
    if not password:
        print("Login cancelled.")
        return None

    if password != user.get("password", ""):
        print("[ERROR] Incorrect password.")
        return None

    print(f"[OK] Logged in as {guideName}.")
    return guideName


def adminLogin(system: MuseumSystem):
    print("\n=== Admin Login ===")
    admins = [u for u in system.users if u.get("role") == "admin"]
    if not admins:
        print("[ERROR] No admin accounts configured.")
        return None

    print("Available admins:")
    for u in admins:
        print("-", u["name"])

    adminName = input("Enter your admin name exactly as shown (or leave blank to cancel): ").strip()
    if not adminName:
        print("Login cancelled.")
        return None

    user = next((u for u in admins if u["name"] == adminName), None)
    if user is None:
        print("[ERROR] Unknown admin name.")
        return None

    password = input("Enter admin password (or leave blank to cancel): ").strip()
    if not password:
        print("Login cancelled.")
        return None

    if password != user.get("password", ""):
        print("[ERROR] Incorrect password.")
        return None

    print(f"[OK] Logged in as {adminName}.")
    return adminName


# Visitor Menu
def visitorMenu(system: MuseumSystem):
    while True:
        print("\n=== Visitor Menu ===")
        print("1. View all tours")
        print("2. View exhibits")
        print("3. View my bookings")
        print("4. Book a tour")
        print("5. Cancel a booking")
        print("0. Back to main menu")

        choice = input("Option: ").strip()

        if choice == "0":
            break
        elif choice == "1":
            tours = system.listTours()
            if not tours:
                print("No tours available.")
            else:
                for t in tours:
                    t.displayForVisitor()
        elif choice == "2":
            exhibits = system.listExhibits()
            if not exhibits:
                print("No exhibits.")
            else:
                for e in exhibits:
                    print("--------------------------------------------------")
                    print(e.name)
        elif choice == "3":
            name = input("Enter your name to see your bookings (or leave blank to cancel): ").strip()
            if not name:
                print("Action cancelled.")
                continue
            myBookings = system.listBookingsForVisitor(name)
            if not myBookings:
                print("You have no bookings.")
            else:
                for b in myBookings:
                    b.displayForVisitor()
        elif choice == "4":
            raw_tour = input("Enter tourId to book (or leave blank to cancel): ").strip()
            if not raw_tour:
                print("Action cancelled.")
                continue
            try:
                tourId = int(raw_tour)
            except ValueError:
                print("Invalid number.")
                continue
            visitorName = input("Enter your name for this booking (or leave blank to cancel): ").strip()
            if not visitorName:
                print("Action cancelled.")
                continue
            system.bookTour(tourId, visitorName)
        elif choice == "5":
            visitorName = input("Enter your name used for the booking (or leave blank to cancel): ").strip()
            if not visitorName:
                print("Action cancelled.")
                continue
            raw_booking = input("Enter bookingId to cancel (or leave blank to cancel): ").strip()
            if not raw_booking:
                print("Action cancelled.")
                continue
            try:
                bookingId = int(raw_booking)
            except ValueError:
                print("Invalid number.")
                continue
            system.cancelBooking(bookingId, visitorName)
        else:
            print("Invalid option.")


# Guide Menu
def guideMenu(system: MuseumSystem, guideName: str):
    while True:
        print(f"\n=== Guide Menu ({guideName}) ===")
        print("1. View my tours")
        print("2. Create a tour")
        print("3. Delete a tour")
        print("4. View roster for a tour")
        print("5. Mark attendance")
        print("6. Add tour note")
        print("0. Sign out")

        choice = input("Option: ").strip()

        if choice == "0":
            break
        elif choice == "1":
            myTours = [t for t in system.listTours() if t.guideName == guideName]
            if not myTours:
                print("You have no tours.")
            else:
                for t in myTours:
                    t.displayForGuide()
        elif choice == "2":
            exhibits = system.listExhibits()
            if not exhibits:
                print("No exhibits. Ask admin to create one.")
                continue
            for e in exhibits:
                print(f"{e.exhibitId}. {e.name}")
            raw = input("Choose exhibitId (or leave blank to cancel): ").strip()
            if not raw:
                print("Action cancelled.")
                continue
            try:
                exId = int(raw)
            except ValueError:
                print("Invalid number.")
                continue
            exhibit = system.findExhibitById(exId)
            if exhibit is None:
                print("Exhibit not found.")
                continue
            dateTime = input("Enter date/time (e.g., 2025-11-20 11:00) or leave blank to cancel: ").strip()
            if not dateTime:
                print("Action cancelled.")
                continue
            raw_cap = input("Enter capacity (or leave blank to cancel): ").strip()
            if not raw_cap:
                print("Action cancelled.")
                continue
            try:
                capacity = int(raw_cap)
            except ValueError:
                print("Capacity must be a number.")
                continue
            try:
                system.addTour(exhibit, guideName, dateTime, capacity)
                print("[OK] Tour created.")
            except ValueError as ex:
                print("[ERROR]", ex)
        elif choice == "3":
            raw = input("Enter tourId to delete (or leave blank to cancel): ").strip()
            if not raw:
                print("Action cancelled.")
                continue
            try:
                tourId = int(raw)
            except ValueError:
                print("Invalid number.")
                continue
            system.deleteTour(tourId, guideName=guideName)
        elif choice == "4":
            raw = input("Enter tourId to see roster (or leave blank to cancel): ").strip()
            if not raw:
                print("Action cancelled.")
                continue
            try:
                tourId = int(raw)
            except ValueError:
                print("Invalid number.")
                continue
            bookings = system.listBookingsForTour(tourId)
            if not bookings:
                print("No bookings for this tour.")
            else:
                for b in bookings:
                    b.displayForGuide()
        elif choice == "5":
            raw_tour = input("Enter tourId (or leave blank to cancel): ").strip()
            if not raw_tour:
                print("Action cancelled.")
                continue
            raw_booking = input("Enter bookingId to mark (or leave blank to cancel): ").strip()
            if not raw_booking:
                print("Action cancelled.")
                continue
            try:
                tourId = int(raw_tour)
                bookingId = int(raw_booking)
            except ValueError:
                print("Invalid number.")
                continue
            status = input("Enter status ('present' or 'no-show') or leave blank to cancel: ").strip()
            if not status:
                print("Action cancelled.")
                continue
            system.markAttendance(tourId, bookingId, status, guideName)
        elif choice == "6":
            raw = input("Enter tourId (or leave blank to cancel): ").strip()
            if not raw:
                print("Action cancelled.")
                continue
            try:
                tourId = int(raw)
            except ValueError:
                print("Invalid number.")
                continue
            note = input("Enter note text (or leave blank to cancel): ").strip()
            if not note:
                print("Action cancelled.")
                continue
            system.addTourNote(tourId, note, guideName)
        else:
            print("Invalid option.")


# Admin Menu
def adminMenu(system: MuseumSystem, adminName: str):
    while True:
        print(f"\n=== Admin Menu ({adminName}) ===")
        print("1. View exhibits")
        print("2. Add exhibit")
        print("3. Edit exhibit name")
        print("4. View dashboard summary")
        print("0. Sign out")

        choice = input("Option: ").strip()

        if choice == "0":
            break
        elif choice == "1":
            exhibits = system.listExhibits()
            if not exhibits:
                print("No exhibits.")
            else:
                for e in exhibits:
                    e.displayForAdmin()
        elif choice == "2":
            name = input("Enter exhibit name (or leave blank to cancel): ").strip()
            if not name:
                print("Action cancelled.")
                continue
            try:
                ex = system.addExhibit(name)
                print("[OK] Exhibit created:", ex)
            except ValueError as ex:
                print("[ERROR]", ex)
        elif choice == "3":
            raw = input("Enter exhibitId to edit (or leave blank to cancel): ").strip()
            if not raw:
                print("Action cancelled.")
                continue
            try:
                exId = int(raw)
            except ValueError:
                print("Invalid number.")
                continue
            newName = input("Enter new name (or leave blank to cancel): ").strip()
            if not newName:
                print("Edit cancelled.")
                continue
            system.editExhibitName(exId, newName)
        elif choice == "4":
            summary = system.dashboardSummary()
            print("=== Dashboard ===")
            print("Total exhibits:", summary["totalExhibits"])
            print("Active exhibits:", summary["activeExhibits"])
            print("Total tours:", summary["totalTours"])
            print("Total bookings:", summary["totalBookings"])
        else:
            print("Invalid option.")


# Main loop
def runApp():
    system = loadOrInitSystem()

    while True:
        print("\n=== Museum Touring Scheduler ===")
        print("1. Continue as Visitor")
        print("2. Log in as Guide")
        print("3. Log in as Admin")
        print("0. Exit")

        choice = input("Option: ").strip()

        if choice == "0":
            system.save_to_file()
            print("Goodbye.")
            break
        elif choice == "1":
            visitorMenu(system)
        elif choice == "2":
            guideName = guideLogin(system)
            if guideName:
                guideMenu(system, guideName)
        elif choice == "3":
            adminName = adminLogin(system)
            if adminName:
                adminMenu(system, adminName)
        else:
            print("Invalid option.")


if __name__ == "__main__":
    runApp()