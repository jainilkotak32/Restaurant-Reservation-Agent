"""Restaurant Reservation Management System Tools."""

import datetime
from typing import Dict, Any, List, Optional

import data_utils

RESTAURANT_NAME = "Foodie Spot"
RESTAURANT_DATA = data_utils.generate_dummy_restaurant_data()

def validate_reservation_details(
    location: Optional[str] = None,
    date_str: Optional[str] = None,
    time_str: Optional[str] = None,
    party_size: Optional[int] = None,
    customer_name: Optional[str] = None,
    customer_phone_number: Optional[str] = None,
    customer_email: Optional[str] = None) -> Dict[str, Any]:
    """
    Validates a given set of reservation details.
    Checks format, future dates, positive party size, and valid contact info.
    Also checks if the location exists.
    Args:
        location: The specific location of the Foodie Spot branch.
        date_str: The desired date (YYYY-MM-DD).
        time_str: The desired time (HH:MM).
        party_size: Number of people.
        customer_name: Name of the person booking.
        customer_phone_number: Phone number of the customer.
        customer_email: E-mail id of the customer.
    Returns:
        A dictionary indicating "success" if all provided details are valid,
        or "error" with a specific message if any detail is invalid.
    """
    invalid_details = []
    if location:
        location_valid = location in RESTAURANT_DATA
        if not location_valid:
            invalid_details.append("location")
    if date_str:
        date_valid = data_utils._is_future_date(date_str) and data_utils._is_valid_date_format(date_str)
        if not date_valid:
            invalid_details.append("date")
    if time_str:
        time_valid = data_utils._is_valid_time_format(time_str)
        if not time_valid:
            invalid_details.append("time")
    if party_size is not None: # Use 'is not None' because 0 is a valid int but not a valid party size
        if not isinstance(party_size, int) or party_size <= 0:
            invalid_details.append("party_size")
    if customer_name is not None:
        if not customer_name.strip():
            invalid_details.append("customer_name")
    if customer_phone_number:
        phone_valid = data_utils._is_valid_phone(customer_phone_number)
        if not phone_valid:
            invalid_details.append("phone_number")
    if customer_email:
        email_valid = data_utils._is_valid_email(customer_email)
        if not email_valid:
            invalid_details.append("email")

    if invalid_details:
        return {
            "status": "failure",
            "info": f"The values for {','.join(invalid_details)} are invalid"
        }
    return {
        "status": "success",
        "info": "All given details are valid."
    }

def get_restaurant_info(location: str,
                        info_type: str = "all") -> Dict[str, Any]:
    """
    Retrieves information about a specific restaurant location, such as address,
    operating hours, capacity, cuisine, or theme.
    Args:
        location: The specific location (e.g., "Koregaon Park").
        info_type: Specific info to retrieve (e.g., "address", "hours", "capacity", "cuisine", "theme", "all").
    Returns:
        A dictionary containing the requested information or an error message.
    """
    if location not in RESTAURANT_DATA:
        return {
            "status":
            "error",
            "message":
            f"Location '{location}' not found for {RESTAURANT_NAME}. Available locations are: {list(RESTAURANT_DATA.keys())}."
        }

    data = RESTAURANT_DATA[location]
    if info_type == "all":
        return {
            "status": "success",
            "restaurant_name": RESTAURANT_NAME,
            "location": location,
            "info": data
        }
    elif info_type in data:
        return {
            "status": "success",
            "restaurant_name": RESTAURANT_NAME,
            "location": location,
            "info": {
                info_type: data[info_type]
            }
        }
    else:
        return {
            "status":
            "error",
            "message":
            f"Info type '{info_type}' not available for {RESTAURANT_NAME} at {location}. Available info types are: {','.join(data.keys())}."
        }


def get_restaurant_availability(location: str, date_str: str,
                                party_size: int, time_str: Optional[str]=None) -> Dict[str, Any]:
    """
    Checks reservation availability for a given restaurant location, date, and party size.
    Simulates checking available slots.
    Args:
        location: The specific location.
        date_str: The desired date for the reservation (YYYY-MM-DD).
        party_size: The number of people in the party.
        time_str: The desired time of reservation (HH:MM).
    Returns:
        A dictionary with available times or an error/no availability message.
    """
    if not data_utils._is_valid_date_format(date_str):
        return {
            "status": "error",
            "message": "Invalid date format. Please use `YYYY-MM-DD`."
        }
    if not data_utils._is_future_date(date_str):
        return {
            "status": "error",
            "message":
            "Cannot book a reservation for a past date."
        }
    if not isinstance(party_size, int) or party_size <= 0:
        return {
            "status": "error",
            "message": "Party size must be a positive integer."
        }
    if time_str:
        if not data_utils._is_valid_time_format(time_str):
            return {
            "status": "error",
            "message": "Invalid Time."
        }

    info = get_restaurant_info(location)  # Call with just location
    if info["status"] == "error":
        return info  # Propagate error from get_restaurant_info

    location_data = RESTAURANT_DATA[location]
    reservations_on_date = location_data["reservations"].get(date_str, [])
    capacity = location_data["capacity"]

    available_slots = []
    potential_slots = location_data.get("reservable_slots", [])

    for slot_time in potential_slots:
        current_bookings_at_slot = sum(r["party_size"]
                                       for r in reservations_on_date
                                       if r["time"] == slot_time)
        if (current_bookings_at_slot + party_size) <= capacity:
            available_slots.append(slot_time)

    if available_slots:
        if time_str in available_slots:
            return{
                "status": "success",
                "info": "Given time slot is available."
            }
        return {
            "status": "success",
            "available_times": sorted(available_slots)
        }
    else:
        return {
            "status":
            "no_availability",
            "message":
            f"No availability found for {party_size} people on {date_str} at {RESTAURANT_NAME} ({location})."
        }


def make_reservation(location: str, date_str: str, time_str: str,
                     party_size: int, customer_name: str,
                     customer_phone_number: str,
                     customer_email: str) -> Dict[str, Any]:
    """
    Makes a reservation at the specified restaurant location for the given details.
    Args:
        location: The specific location.
        date_str: The desired date (YYYY-MM-DD).
        time_str: The desired time (HH:MM).
        party_size: Number of people.
        customer_name: Name of the person booking.
        customer_phone_number: Phone number of the customer.
        customer_email: E-mail id of the customer.
    Returns:
        A dictionary with reservation details if successful, or an error message.
    """
    # Input Validation
    if not data_utils._is_valid_phone(
            customer_phone_number):
        return {
            "status":
            "error",
            "message":
            "Invalid contact info. Please provide a 10-digit phone number."
        }
    if not data_utils._is_valid_email(customer_email):
        return {
            "status":
            "error",
            "message":
            "Invalid contact info. Please provide a valid email id."
        }
    if not data_utils._is_valid_date_format(
            date_str) or not data_utils._is_future_date(date_str):
        return {
            "status":
            "error",
            "message":
            "Invalid reservation date. Date must be in `YYYY-MM-DD` format and for a future day."
        }
    if not data_utils._is_valid_time_format(time_str):
        return {
            "status": "error",
            "message": "Invalid time format. Please use HH:MM."
        }
    if not isinstance(party_size, int) or party_size <= 0:
        return {
            "status": "error",
            "message": "Party size must be a positive integer."
        }
    if not customer_name:
        return {"status": "error", "message": "Customer name cannot be empty."}

    # Check if location exists
    info = get_restaurant_info(location)
    if info["status"] == "error":
        return info

    location_data = RESTAURANT_DATA[location]

    # Check if time is a reservable slot
    if time_str not in location_data["reservable_slots"]:
        print(location_data["reservable_slots"])
        return {
            "status":
            "error",
            "message":
            f"The time {time_str} is not a valid reservable slot for {RESTAURANT_NAME} at {location}."
        }

    # Final availability check before booking (redundant with LLM's call, but for robustness)
    availability = get_restaurant_availability(location, date_str, party_size)
    if availability["status"] != "success" or time_str not in availability.get(
            "available_times", []):
        available_time_slots = availability.get("available_times", [])
        available_time_slots = sorted(available_time_slots, key=lambda avl_time_str: abs(datetime.strptime(time_str, "%H:%M") - datetime.strptime(avl_time_str, "%H:%M")))
        print(available_time_slots)
        return {
            "status":
            "error",
            "message":
            (f"Requested time {time_str} is no longer available for {party_size} people on {date_str}.",
             f"Available slots are: {','.join(available_time_slots)}")
        }

    confirmation_id = data_utils._generate_confirmation_id()

    if date_str not in location_data["reservations"]:
        location_data["reservations"][date_str] = []

    location_data["reservations"][date_str].append({
        "reservation_id": confirmation_id,
        "time": time_str,
        "party_size": party_size,
        "customer_name": customer_name,
        "customer_phone_number": customer_phone_number,
        "customer_email": customer_email,
        "date": date_str,
        "location":
        location  # Keep location in the reservation for easy lookup
    })

    return {
        "status": "success",
        "message": "Reservation successfully made!",
        "confirmation_id": confirmation_id,
        "location": location,
        "date": date_str,
        "time": time_str,
        "party_size": party_size,
        "customer_name": customer_name,
        "customer_phone_number": customer_phone_number,
        "customer_email": customer_email
    }


def find_reservation(confirmation_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Finds a reservation by confirmation ID or customer details.
    Args:
        confirmation_id: The unique ID of the reservation.
    Returns:
        A dictionary with reservation details if found, or an error message.
    """
    # Iterate directly through locations in RESTAURANT_DATA
    customer_reservations = []
    for loc_name, loc_data in RESTAURANT_DATA.items():
        for date_str, reservations_list in loc_data["reservations"].items():
            for res in reservations_list:
                if confirmation_id and res.get(
                        "reservation_id") == confirmation_id:
                    return {
                        "status": "success",
                        "reservation": res,
                        "restaurant_name": RESTAURANT_NAME,
                        "location": loc_name,
                        "date": date_str
                    }                   
    return {
        "status": "not_found",
        "message": "Reservation not found with the provided details."
    }


def cancel_reservation(confirmation_id: str) -> Dict[str, Any]:
    """
    Cancels an existing reservation using its confirmation ID.
    Args:
        confirmation_id: The unique ID of the reservation to cancel.
    Returns:
        A dictionary with success message or error.
    """
    if not confirmation_id:
        return {
            "status": "error",
            "message": "Confirmation ID is required to cancel a reservation."
        }

    for loc_name, loc_data in RESTAURANT_DATA.items(
    ):  # Iterate directly through locations
        for date_str, reservations_list in loc_data["reservations"].items():
            for i in range(len(reservations_list) - 1, -1, -1):
                res = reservations_list[i]
                if res.get("reservation_id") == confirmation_id:
                    del loc_data["reservations"][date_str][i]
                    if not loc_data["reservations"][
                            date_str]:  # If no reservations left for the date
                        del loc_data["reservations"][date_str]
                    return {
                        "status":
                        "success",
                        "message":
                        f"Reservation {confirmation_id} cancelled successfully."
                    }
    return {
        "status": "not_found",
        "message": f"Reservation {confirmation_id} not found to cancel."
    }


def modify_reservation(
        confirmation_id: str,
        new_date_str: Optional[str] = None,
        new_time_str: Optional[str] = None,
        new_party_size: Optional[int] = None,
        new_customer_name: Optional[str] = None,
        new_customer_phone_number: Optional[str] = None,
        new_customer_email: Optional[str] = None) -> Dict[str, Any]:
    """
    Modifies an existing reservation. Finds the reservation by confirmation ID
    and updates specified fields.
    Args:
        confirmation_id: The ID of the reservation to modify.
        new_date_str: Optional new date (YYYY-MM-DD).
        new_time_str: Optional new time (HH:MM).
        new_party_size: Optional new number of people.
        new_customer_name: Optional new customer name.
        new_customer_phone_number: Optional new customer phone number.
        new_customer_email: Optional new customer email.
    Returns:
        A dictionary with the updated reservation details or an error.
    """
    if not confirmation_id:
        return {
            "status": "error",
            "message": "Confirmation ID is required to modify a reservation."
        }

    find_res_result = find_reservation(confirmation_id=confirmation_id)
    if find_res_result["status"] != "success":
        return {
            "status": "error",
            "message":
            f"Reservation {confirmation_id} not found for modification."
        }

    old_res = find_res_result["reservation"]
    location = find_res_result[
        "location"]  # Already in old_res, but for clarity
    if new_customer_phone_number or new_customer_email:
        if not (data_utils._is_valid_phone(new_customer_phone_number)
                or
                data_utils._is_valid_email(new_customer_email)):
            return {
                "status":
                "error",
                "message":
                "Invalid new contact info format. Please provide a 10-digit phone number or a valid email."
            }

    if new_date_str and (not data_utils._is_valid_date_format(new_date_str)
                         or not data_utils._is_future_date(new_date_str)):
        return {
            "status":
            "error",
            "message":
            "Invalid new reservation date. Date must be in `YYYY-MM-DD` format and for a future day."
        }
    if new_time_str and not data_utils._is_valid_time_format(new_time_str):
        return {
            "status": "error",
            "message": "Invalid new time format. Please use HH:MM."
        }
    if new_party_size is not None and (not isinstance(new_party_size, int)
                                       or new_party_size <= 0):
        return {
            "status": "error",
            "message": "New party size must be a positive integer."
        }

    proposed_date = new_date_str if new_date_str else old_res["date"]
    proposed_time = new_time_str if new_time_str else old_res["time"]
    proposed_party_size = new_party_size if new_party_size is not None else old_res[
        "party_size"]

    # Temporarily remove the old reservation to check availability correctly
    temp_removed = None
    if old_res["date"] in RESTAURANT_DATA[location]["reservations"]:
        for i, r in enumerate(
                RESTAURANT_DATA[location]["reservations"][old_res["date"]]):
            if r.get("reservation_id") == confirmation_id:
                temp_removed = RESTAURANT_DATA[location]["reservations"][
                    old_res["date"]].pop(i)
                break

    availability_check = get_restaurant_availability(location, proposed_date,
                                                     proposed_party_size)

    if availability_check[
            "status"] != "success" or proposed_time not in availability_check.get(
                "available_times", []):
        # If modification fails, re-add the original reservation
        if temp_removed:
            RESTAURANT_DATA[location]["reservations"][old_res["date"]].append(
                temp_removed)
            if not RESTAURANT_DATA[location]["reservations"][old_res["date"]]:
                RESTAURANT_DATA[location]["reservations"][old_res["date"]] = []
        return {
            "status":
            "error",
            "message":
            f"Proposed modification to {proposed_date} at {proposed_time} for {proposed_party_size} people is not available."
        }

    updated_res = old_res.copy()
    if new_date_str: updated_res["date"] = new_date_str
    if new_time_str: updated_res["time"] = new_time_str
    if new_party_size is not None: updated_res["party_size"] = new_party_size
    if new_customer_name: updated_res["customer_name"] = new_customer_name
    if new_customer_phone_number: updated_res["customer_phone_number"] = new_customer_phone_number
    if new_customer_email: updated_res["customer_email"] = new_customer_email


    # Add the updated reservation
    if proposed_date not in RESTAURANT_DATA[location]["reservations"]:
        RESTAURANT_DATA[location]["reservations"][proposed_date] = []

    RESTAURANT_DATA[location]["reservations"][proposed_date].append(
        updated_res)

    return {
        "status": "success",
        "message": f"Reservation {confirmation_id} modified successfully!",
        "new_details": updated_res,
    }


def get_all_locations() -> Dict[str, List[Dict[str, str]]]:
    """
    Fetches a list of all available restaurant locations.
    Returns:
        A dictionary with a list of dictionaries, each containing 'location'.
    """
    locations_list = []
    for loc_name in RESTAURANT_DATA.keys():
        locations_list.append({"location": loc_name})

    if locations_list:
        return {
            "status": "success",
            "restaurant_name": RESTAURANT_NAME,
            "locations": sorted(locations_list, key=lambda x: x['location'])
        }
    else:
        return {
            "status": "no_locations",
            "message": f"No {RESTAURANT_NAME} locations found in the system."
        }


def recommend_location_by_preferences(
        cuisine: Optional[str] = None,
        theme: Optional[str] = None,
        location_area: Optional[str] = None) -> Dict[str, Any]:
    """
    Recommends restaurant locations based on customer preferences for cuisine, theme, or a specific area.
    Args:
        cuisine: Optional. The desired cuisine type.
        theme: Optional. The desired restaurant theme.
        location_area: Optional. The specific area in Pune (e.g., "Koregaon Park").
    Returns:
        A dictionary with a list of matching locations and their details, or a 'not_found' message.
    """
    if not (cuisine or theme or location_area):
        return {
            "status":
            "error",
            "message":
            "Please provide at least one preference: cuisine, theme, or location area to get recommendations for restaurant."
        }

    matching_locations = []

    for loc_name, details in RESTAURANT_DATA.items():
        matches_cuisine = (cuisine is None) or (details.get(
            "cuisine", "").lower() == cuisine.lower())
        matches_theme = (theme is None) or (details.get("theme", "").lower()
                                            == theme.lower())
        matches_location_area = (location_area
                                 is None) or (loc_name.lower()
                                              == location_area.lower())

        if matches_cuisine and matches_theme and matches_location_area:
            matching_locations.append({
                "location": loc_name,
                "cuisine": details.get("cuisine"),
                "theme": details.get("theme"),
                "address": details.get("address"),
                "hours": details.get("hours")
            })

    if matching_locations:
        return {"status": "success", "recommendations": matching_locations}
    else:
        criteria = []
        if location_area: criteria.append(f"area: {location_area}")
        if cuisine: criteria.append(f"cuisine: {cuisine}")
        if theme: criteria.append(f"theme: {theme}")
        return {
            "status":
            "not_found",
            "message":
            f"No restaurant locations found matching criteria: {', '.join(criteria)}."
        }