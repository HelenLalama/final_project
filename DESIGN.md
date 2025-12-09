# Design Documentation – Museum Touring Scheduler

## System Architecture
The system is structured around a central controller that manages all data and operations. Core logic and data are separated from the console-based user interface to keep responsibilities clear and make the system easier to maintain.

The application consists of domain classes for data representation and a system controller that coordinates actions between users and stored data.

---

## Major Classes

### Exhibit
Represents a museum exhibit.
- Stores an ID, name, and description
- Managed by administrators
- Displayed to visitors when browsing tours

---

### Tour
Represents a guided tour for a specific exhibit.
- Stores guide name, date, time, capacity, bookings, and notes
- Checks availability before allowing bookings
- Displays different information depending on user role

---

### Booking
Represents a visitor’s reservation for a tour.
- Links a visitor to a tour
- Tracks booking status (reserved, cancelled, present, no-show)
- Used to manage attendance

---

### MuseumSystem
Acts as the main controller of the application.
- Stores all exhibits, tours, bookings, and users
- Handles creation and management of tours
- Manages reservations and attendance
- Generates simple system summaries

This class is implemented using the **Singleton pattern** to ensure only one system instance exists.

---

### Login and Menu Functions
Handle console interaction.
- Manage user login
- Display role-based menus
- Call appropriate system methods

---

## Design Decisions
- **Singleton Pattern:** Used to keep all data managed in one shared system instance.
- **Separation of Concerns:** Logic and data handling are separated from user input/output.
- **JSON Storage:** Used to persist data between program runs without complicating the core logic.

---

## Reflections and Improvements
This project reinforced the importance of clean class design and clear separation of responsibilities. One challenge was enforcing role-based access, which required careful checks when managing tours and bookings.

Possible improvements include adding a graphical user interface, improving security for user credentials, expanding reporting features, and improving input validation.
