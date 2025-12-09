# museum_gui.py
import tkinter as tk
from tkinter import simpledialog, messagebox
from src.museumSystem import MuseumSystem, loadOrInitSystem  

def format_tour_for_visitor(t):
    active_count = sum(1 for b in t.bookings if b.status != "cancelled")
    available = t.capacity - active_count
    title = t.exhibit.name.split(":", 1)[0]
    return (
        f"Tour ID: {t.tourId}\n"
        f"Tour: {title}\n"
        f"Guide: {t.guideName}\n"
        f"Time: {t.dateTime}\n"
        f"Capacity: {available}/{t.capacity}\n"
        f"Description:\n{t.exhibit.name}\n"
        "----------------------------------------"
    )

def visitor_view_tours(system: MuseumSystem):
    tours = system.listTours()
    if not tours:
        messagebox.showinfo("Visitor – Tours", "No tours available.")
        return
    text = "\n".join(format_tour_for_visitor(t) for t in tours)
    messagebox.showinfo("Visitor – All Tours", text)

def visitor_book_tour(system: MuseumSystem):
    tour_id_str = simpledialog.askstring(
        "Book Tour", "Enter tour ID (leave blank to cancel):"
    )
    if tour_id_str is None or tour_id_str.strip() == "":
        return
    try:
        tour_id = int(tour_id_str)
    except ValueError:
        messagebox.showerror("Error", "Tour ID must be a number.")
        return
    
    name = simpledialog.askstring(
        "Book Tour", "Enter your name (leave blank to cancel):"
    )
    if name is None or name.strip() == "":
        return

    booking = system.bookTour(tour_id, name)
    if booking is None:
        messagebox.showerror("Booking failed", "Could not create booking.")
    else:
        messagebox.showinfo(
            "Booking created",
            f"Booking ID: {booking.bookingId}\n"
            f"Tour ID: {booking.tour.tourId}\n"
            f"Status: {booking.status}"
        )

def visitor_menu_popup(system: MuseumSystem):
    window = tk.Toplevel()
    window.title("Visitor Menu")

    tk.Button(window, text="View all tours",
              command=lambda: visitor_view_tours(system)).pack(padx=10, pady=5)
    tk.Button(window, text="Book a tour",
              command=lambda: visitor_book_tour(system)).pack(padx=10, pady=5)
    tk.Button(window, text="Close",
              command=window.destroy).pack(padx=10, pady=10)

# Main GUI (mock-up)

def run_gui():
    system = loadOrInitSystem() 

    root = tk.Tk()
    root.title("Museum Touring Scheduler")

    tk.Label(root, text="Museum Touring Scheduler",
             font=("Arial", 16)).pack(padx=20, pady=10)

    tk.Button(root, text="Continue as Visitor",
              command=lambda: visitor_menu_popup(system)).pack(padx=10, pady=5)

    def guide_coming_soon():
        messagebox.showinfo("Guide", "GUI for guide not implemented yet.\nUse console version if needed.")

    def admin_coming_soon():
        messagebox.showinfo("Admin", "GUI for admin not implemented yet.\nUse console version if needed.")

    tk.Button(root, text="Log in as Guide",
              command=guide_coming_soon).pack(padx=10, pady=5)
    tk.Button(root, text="Log in as Admin",
              command=admin_coming_soon).pack(padx=10, pady=5)

    def on_exit():
        system.save_to_file()
        root.destroy()

    tk.Button(root, text="Exit", command=on_exit).pack(padx=10, pady=15)

    root.protocol("WM_DELETE_WINDOW", on_exit)
    root.mainloop()

if __name__ == "__main__":
    run_gui()
