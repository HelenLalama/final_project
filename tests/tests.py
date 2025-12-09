import unittest
from museumDemo import MuseumSystem


class TestMuseumSystem(unittest.TestCase):

    def setUp(self):
        # Reset singleton for a clean system each test
        MuseumSystem._instance = None
        self.system = MuseumSystem.getInstance()

        # One exhibit and one tour for most tests
        self.exhibit = self.system.addExhibit("Test Exhibit: A simple test exhibit")
        self.tour = self.system.addTour(
            self.exhibit,
            "Guide Test",
            "2025-01-01 10:00",
            capacity=2
        )

    # Exhibits 
    def test_addExhibit(self):
        self.assertEqual(len(self.system.exhibits), 1)
        self.assertEqual(self.system.exhibits[0].name, "Test Exhibit: A simple test exhibit")

    def test_addExhibit_invalid_name_raises(self):
        with self.assertRaises(ValueError):
            self.system.addExhibit("")

    def test_editExhibitName_success(self):
        ok = self.system.editExhibitName(self.exhibit.exhibitId, "Renamed Exhibit")
        self.assertTrue(ok)
        self.assertEqual(self.exhibit.name, "Renamed Exhibit")

    def test_editExhibitName_not_found(self):
        ok = self.system.editExhibitName(999, "Does not matter")
        self.assertFalse(ok)

    # Tours
    def test_addTour_with_unknown_exhibit_raises(self):
        fake_exhibit = type("FakeExhibit", (), {"exhibitId": 999})()
        with self.assertRaises(ValueError):
            self.system.addTour(fake_exhibit, "Guide X", "2025-01-01 12:00", 5)

    # Bookings
    def test_bookSuccess(self):
        booking = self.system.bookTour(self.tour.tourId, "Visitor A")

        self.assertIsNotNone(booking)
        self.assertEqual(len(self.tour.bookings), 1)
        self.assertEqual(self.tour.bookings[0].visitorName, "Visitor A")

    def test_bookFull(self):
        self.system.bookTour(self.tour.tourId, "Visitor A")
        self.system.bookTour(self.tour.tourId, "Visitor B")

        booking = self.system.bookTour(self.tour.tourId, "Visitor C")
        self.assertIsNone(booking)
        self.assertEqual(len(self.tour.bookings), 2)

    def test_bookTour_empty_name_returns_none(self):
        booking = self.system.bookTour(self.tour.tourId, "")
        self.assertIsNone(booking)
        self.assertEqual(len(self.tour.bookings), 0)

    def test_cancelBooking_by_owner_success(self):
        booking = self.system.bookTour(self.tour.tourId, "Visitor A")
        self.assertIsNotNone(booking)

        ok = self.system.cancelBooking(booking.bookingId, "Visitor A")
        self.assertTrue(ok)
        self.assertEqual(booking.status, "cancelled")

    def test_cancelBooking_wrong_user_fails(self):
        booking = self.system.bookTour(self.tour.tourId, "Visitor A")
        self.assertIsNotNone(booking)

        ok = self.system.cancelBooking(booking.bookingId, "Visitor B")
        self.assertFalse(ok)
        self.assertEqual(booking.status, "reserved")

    def test_listBookingsForVisitor_filters_correctly(self):
        b1 = self.system.bookTour(self.tour.tourId, "Visitor A")
        b2 = self.system.bookTour(self.tour.tourId, "Visitor B")
        self.assertIsNotNone(b1)
        self.assertIsNotNone(b2)

        a_bookings = self.system.listBookingsForVisitor("Visitor A")
        b_bookings = self.system.listBookingsForVisitor("Visitor B")

        self.assertEqual(len(a_bookings), 1)
        self.assertEqual(a_bookings[0].visitorName, "Visitor A")
        self.assertEqual(len(b_bookings), 1)
        self.assertEqual(b_bookings[0].visitorName, "Visitor B")

    # Attendance & notes
    def test_markAttendance_present_success(self):
        booking = self.system.bookTour(self.tour.tourId, "Visitor A")
        self.assertIsNotNone(booking)

        ok = self.system.markAttendance(
            self.tour.tourId,
            booking.bookingId,
            "present",
            "Guide Test"
        )
        self.assertTrue(ok)
        self.assertEqual(booking.status, "present")

    def test_markAttendance_wrong_guide_fails(self):
        booking = self.system.bookTour(self.tour.tourId, "Visitor A")
        self.assertIsNotNone(booking)

        ok = self.system.markAttendance(
            self.tour.tourId,
            booking.bookingId,
            "present",
            "Some Other Guide"
        )
        self.assertFalse(ok)
        self.assertEqual(booking.status, "reserved")

    def test_markAttendance_invalid_status_fails(self):
        booking = self.system.bookTour(self.tour.tourId, "Visitor A")
        self.assertIsNotNone(booking)

        ok = self.system.markAttendance(
            self.tour.tourId,
            booking.bookingId,
            "maybe?",
            "Guide Test"
        )
        self.assertFalse(ok)
        self.assertEqual(booking.status, "reserved")

    def test_addTourNote_success(self):
        ok = self.system.addTourNote(self.tour.tourId, "Great group!", "Guide Test")
        self.assertTrue(ok)
        self.assertIn("Great group!", self.tour.notes)

    def test_addTourNote_wrong_guide_fails(self):
        ok = self.system.addTourNote(self.tour.tourId, "Note", "Other Guide")
        self.assertFalse(ok)
        self.assertEqual(len(self.tour.notes), 0)

    def test_deleteTour_removes_bookings(self):
        b1 = self.system.bookTour(self.tour.tourId, "Visitor A")
        b2 = self.system.bookTour(self.tour.tourId, "Visitor B")
        self.assertIsNotNone(b1)
        self.assertIsNotNone(b2)
        self.assertEqual(len(self.system.bookings), 2)

        ok = self.system.deleteTour(self.tour.tourId, guideName="Guide Test")
        self.assertTrue(ok)

        self.assertIsNone(self.system.findTourById(self.tour.tourId))
        self.assertEqual(len(self.system.bookings), 0)

    def test_deleteTour_wrong_guide_fails(self):
        b1 = self.system.bookTour(self.tour.tourId, "Visitor A")
        self.assertIsNotNone(b1)

        ok = self.system.deleteTour(self.tour.tourId, guideName="Other Guide")
        self.assertFalse(ok)
        self.assertIsNotNone(self.system.findTourById(self.tour.tourId))

    # Dashboard summary
    def test_dashboardSummary_counts(self):
        summary = self.system.dashboardSummary()
        self.assertEqual(summary["totalExhibits"], 1)
        self.assertEqual(summary["totalTours"], 1)
        self.assertEqual(summary["totalBookings"], 0)

        self.system.bookTour(self.tour.tourId, "Visitor A")
        self.system.addExhibit("Second Exhibit")

        summary = self.system.dashboardSummary()
        self.assertEqual(summary["totalExhibits"], 2)
        self.assertEqual(summary["totalTours"], 1)
        self.assertEqual(summary["totalBookings"], 1)


if __name__ == "__main__":
    unittest.main()
