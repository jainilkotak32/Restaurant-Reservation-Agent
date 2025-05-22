"""Helper Functions for Data Generation and Validation."""

import re
from typing import Dict, Any

import datetime
import uuid
import random

def _generate_confirmation_id() -> str:
    """Generates a unique, short confirmation ID."""
    return str(uuid.uuid4())[:8].upper()


def _is_valid_phone(phone_number: str) -> bool:
    """Basic validation for Indian phone numbers (10 digits)."""
    return bool(re.fullmatch(r'^\d{10}$', phone_number))


def _is_valid_email(email: str) -> bool:
    """Basic validation for email format."""
    return bool(
        re.fullmatch(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
                     email))


def _is_valid_date_format(date_str: str) -> bool:
    """Checks if date string is in YYYY-MM-DD format and is a valid date."""
    try:
        datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
        return True
    except ValueError:
        return False


def _is_future_date(date_str: str) -> bool:
    """Checks if date string is a future date (today or later)."""
    if not _is_valid_date_format(date_str):
        return False
    return datetime.datetime.strptime(
        date_str, "%Y-%m-%d").date() >= datetime.date.today()


def _is_valid_time_format(time_str: str) -> bool:
    """Checks if time string is in HH:MM format."""
    try:
        datetime.datetime.strptime(time_str, "%H:%M").time()
        return True
    except ValueError:
        return False


def generate_dummy_restaurant_data() -> Dict[str, Any]:
    """
    Generates a dummy restaurant database for 30 locations of "Foodie Spot" in Pune.
    Includes varying locations, operating hours, capacity, cuisines, themes,
    and pre-existing reservations.
    This function populates the global RESTAURANT_DATA dictionary.
    """
    RESTAURANT_DATA = {}  # Reset for fresh generation on app restart

    # --- Configuration Data ---
    pune_areas = [
        "Koregaon Park", "Viman Nagar", "Hinjewadi", "Baner", "Aundh",
        "Deccan Gymkhana", "Camp", "Shivaji Nagar", "Kothrud", "Hadapsar",
        "Wakad", "Pimple Saudagar", "Magarpatta City", "Erandwane", "Katraj",
        "Swargate", "Bund Garden Road", "JM Road", "FC Road", "Warje",
        "Bhosari", "Chinchwad", "Pimpri", "Akurdi", "Nigdi", "Bibwewadi",
        "Vishrantwadi", "Yerwada", "Kondhwa", "Dhankawadi"
    ]
    random.shuffle(pune_areas)  # Shuffle to ensure random distribution

    cuisines = [
        "Indian", "Italian", "Chinese", "Continental", "Mexican", "Thai",
        "Seafood", "Cafe", "Pub Grub"
    ]
    themes = [
        "Fine Dining", "Casual Dining", "Cafe", "Pub & Brewery", "Rooftop",
        "Family-Friendly", "Lounge", "Themed"
    ]

    # Common customer details for dummy reservations
    customer_details = [
        {
            "name": "Rahul Sharma",
            "phone": "9876543210",
            "email": "rahul.s@example.com"
        },
        {
            "name": "Priya Singh",
            "phone": "9988776655",
            "email": "priya.s@example.com"
        },
        {
            "name": "Amit Kumar",
            "phone": "9123456789",
            "email": "amit.k@example.com"
        },
        {
            "name": "Anjali Mehta",
            "phone": "9012345678",
            "email": "anjali.m@example.com"
        },
        {
            "name": "Suresh Reddy",
            "phone": "9234567890",
            "email": "suresh.r@example.com"
        },
        {
            "name": "Deepa Varma",
            "phone": "9345678901",
            "email": "deepa.v@example.com"
        },
        {
            "name": "Kiran Joshi",
            "phone": "9456789012",
            "email": "kiran.j@example.com"
        },
        {
            "name": "Vivek Rao",
            "phone": "9567890123",
            "email": "vivek.r@example.com"
        },
    ]

    # --- Helper Functions (internal to generation) ---
    def _get_random_operating_hours():
        days_open_count = random.randint(5, 7)
        if days_open_count == 7:
            days = "Mon-Sun"
        elif days_open_count == 6:
            closed_day = random.choice(
                ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
            days = f"Mon-Sun (Closed {closed_day})"
        else:
            days = "Mon-Fri" if random.random() > 0.5 else "Tue-Sat"

        open_hour = random.choice([11, 12, 13, 17, 18])
        close_hour = random.choice([22, 23])
        open_time = datetime.time(open_hour, 0).strftime("%H:%M")
        close_time = datetime.time(close_hour, 0).strftime("%H:%M")
        return f"{days} {open_time} - {close_time}"

    def _generate_reservable_slots():
        slots = []
        for hour in range(18, 22):
            slots.append(datetime.time(hour, 0).strftime("%H:%M"))
            slots.append(datetime.time(hour, 30).strftime("%H:%M"))
        slots.append(datetime.time(22, 0).strftime("%H:%M"))
        return slots

    # --- Generate Data for 30 Locations ---
    for i in range(30):
        location_name = pune_areas.pop(
            0)  # Use unique Pune areas for each entry

        capacity = random.randint(20, 100)
        operating_hours = _get_random_operating_hours()
        cuisine = random.choice(cuisines)
        theme = random.choice(themes)
        reservable_slots = _generate_reservable_slots()

        RESTAURANT_DATA[
            location_name] = {  # Store directly under location name
                "address":
                f"Shop No. {random.randint(1, 100)}, {location_name}, Pune",
                "hours": operating_hours,
                "capacity": capacity,
                "cuisine": cuisine,
                "theme": theme,
                "reservable_slots": reservable_slots,
                "reservations": {}  # Date -> [list of reservation dicts]
            }

        # --- Add Dummy Reservations ---
        num_reservations_to_add = random.randint(0, 3)
        for _ in range(num_reservations_to_add):
            days_offset = random.randint(0, 7)
            reservation_date = (
                datetime.date.today() +
                datetime.timedelta(days=days_offset)).strftime("%Y-%m-%d")

            reservation_time = random.choice(reservable_slots)
            party_size = random.randint(
                2, min(8, capacity // 5 if capacity > 5 else 2))

            current_bookings_at_slot = 0
            if reservation_date in RESTAURANT_DATA[location_name][
                    "reservations"]:
                for res in RESTAURANT_DATA[location_name]["reservations"][
                        reservation_date]:
                    if res["time"] == reservation_time:
                        current_bookings_at_slot += res["party_size"]

            if (current_bookings_at_slot + party_size) > capacity:
                continue  # Skip this reservation if it exceeds capacity

            customer = random.choice(customer_details)
            reservation_id = _generate_confirmation_id()

            if reservation_date not in RESTAURANT_DATA[location_name][
                    "reservations"]:
                RESTAURANT_DATA[location_name]["reservations"][
                    reservation_date] = []

            RESTAURANT_DATA[location_name][
                "reservations"][reservation_date].append({
                    "reservation_id":
                    reservation_id,
                    "customer_name":
                    customer["name"],
                    "phone_number":
                    customer["phone"],
                    "email_id":
                    customer["email"],
                    "date":
                    reservation_date,
                    "time":
                    reservation_time,
                    "party_size":
                    party_size,
                    "location":
                    location_name  # Keep location in the reservation for easy lookup
                })

    return RESTAURANT_DATA