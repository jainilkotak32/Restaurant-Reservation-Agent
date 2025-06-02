"""Restaurant Reservation Management System Tools."""

import datetime
from typing import Dict, Any, List, Optional

import data_utils

RESTAURANT_NAME = "Foodie Spot"
RESTAURANT_DATA = data_utils.generate_dummy_restaurant_data()
RESERVATION_LOCATION_MAP = {}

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
        location: The specific location of the branch.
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
        date_valid = data_utils.is_future_date(
            date_str) and data_utils.is_valid_date_format(date_str)
        if not date_valid:
            invalid_details.append("date")
    if time_str:
        time_valid = data_utils.is_valid_time_format(time_str)
        if not time_valid:
            invalid_details.append("time")
        elif date_str:
            if datetime.datetime.strptime(
                    date_str, "%Y-%m-%d").date() == datetime.date.today():
                given_time = datetime.datetime.strptime(time_str,
                                                        "%H:%M").time()
                if datetime.datetime.now().time() > given_time:
                    invalid_details.append(time_str)
    if party_size is not None:  # Use 'is not None' because 0 is a valid int but not a valid party size
        if not isinstance(party_size, int) or party_size <= 0:
            invalid_details.append("party_size")
    if customer_name is not None:
        if not customer_name.strip():
            invalid_details.append("customer_name")
    if customer_phone_number:
        phone_valid = data_utils.is_valid_phone(customer_phone_number)
        if not phone_valid:
            invalid_details.append("phone_number")
    if customer_email:
        email_valid = data_utils.is_valid_email(customer_email)
        if not email_valid:
            invalid_details.append("email")

    if invalid_details:
        return {
            "status": "failure",
            "info": f"The values for {','.join(invalid_details)} are invalid"
        }
    return {"status": "success", "info": "All given details are valid."}


def get_restaurant_availability(
        location: str,
        date_str: str,
        party_size: int,
        time_str: Optional[str] = None) -> Dict[str, Any]:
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
    details_valid = validate_reservation_details(location=location, date_str=date_str, party_size=party_size, time_str=time_str)
    if details_valid["status"] != "success":
        return {
            "status": "error",
            "message": details_valid["info"] # Propogate error from validate_reservation_details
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
        if time_str:
            if time_str in available_slots:
                return {
                    "status": "success",
                    "info": "Given time slot is available."
                }
            else:
                available_slots_sorted = sorted(
                    available_slots,
                    key=lambda avl_time_str: abs(
                        datetime.datetime.strptime(time_str, "%H:%M") -
                        datetime.datetime.strptime(avl_time_str, "%H:%M")))
                return {
                    "status":
                    "failure",
                    "info":
                    (f"Requested time {time_str} is no longer available for {party_size} people on {date_str}.",
                     f"Available slots are: {','.join(available_slots_sorted)}"
                     )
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
    

def recommend_location_by_preferences(
        cuisine: Optional[str] = None,
        theme: Optional[str] = None) -> Dict[str, Any]:
    """
    Recommends restaurant locations based on customer preferences for cuisine or theme.
    Args:
        cuisine: Optional. The desired cuisine type.
        theme: Optional. The desired restaurant theme.
    Returns:
        A dictionary with a list of matching locations and their details, or a 'not_found' message.
    """
    if not (cuisine or theme):
        return {
            "status":
            "error",
            "message":
            "Please provide at least one preference: cuisine or theme to get recommendations for restaurant."
        }

    matching_locations = []

    for loc_name, details in RESTAURANT_DATA.items():
        matches_cuisine = (cuisine is None) or (details.get(
            "cuisine", "").lower() == cuisine.lower())
        matches_theme = (theme is None) or (details.get("theme", "").lower()
                                            == theme.lower())

        if matches_cuisine and matches_theme:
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
        if cuisine: criteria.append(f"cuisine: {cuisine}")
        if theme: criteria.append(f"theme: {theme}")
        return {
            "status":
            "not_found",
            "message":
            f"No restaurant locations found matching criteria: {', '.join(criteria)}."
        }


def update_reservation_details(
        current_details: Dict[
            str, Any],  # Now accepts current_details as an argument
        location: Optional[str] = None,
        date_str: Optional[str] = None,
        time_str: Optional[str] = None,
        party_size: Optional[int] = None,
        customer_name: Optional[str] = None,
        customer_phone_number: Optional[str] = None,
        customer_email: Optional[str] = None) -> Dict[str, Any]:
    """
    Updates the current reservation details being collected from the user.
    This function adds or modifies the stored reservation parameters within the
    provided `current_details` dictionary.
    Args:
        current_details: The dictionary holding the reservation context for the current session.
        location: The specific location of the branch.
        date_str: The desired date (YYYY-MM-DD).
        time_str: The desired time (HH:MM).
        party_size: Number of people.
        customer_name: Name of the person booking.
        customer_phone_number: Phone number of the person booking.
        customer_email: E-mail id of the person booking.
    Returns:
        A dictionary with the updated consolidated reservation details.
    """
    if location:
        current_details['location'] = location
    if date_str:
        current_details['date_str'] = date_str
    if time_str:
        current_details['time_str'] = time_str
    if party_size is not None:
        current_details['party_size'] = party_size
    if customer_name:
        current_details['customer_name'] = customer_name
    if customer_phone_number:
        current_details["customer_phone_number"] = customer_phone_number
    if customer_email:
        current_details["customer_email"] = customer_email

    return {
        "status": "success",
        "updated_details": current_details
    }  # Return updated details


def reset_reservation_details(
    current_details: Dict[str, Any]
) -> Dict[str, Any]:  # Now accepts current_details
    """
    Resets all currently stored reservation details in the provided dictionary.
    This should be called after a reservation is successfully made/cancelled,
    or if the user indicates they want to start a completely new reservation process.
    Args:
        current_details: The dictionary holding the reservation context for the current session.
    Returns:
        A dictionary indicating success and an empty context.
    """
    current_details.clear()
    return {
        "status": "success",
        "message": "Reservation context has been reset.",
        "current_details": current_details
    }


def get_current_reservation_details(
    current_details: Dict[str, Any]
) -> Dict[str, Any]:  # Now accepts current_details
    """
    Retrieves the current reservation details stored in the provided context dictionary.
    This function is primarily for the LLM to 'read' the current state of details
    it has collected so far.
    Args:
        current_details: The dictionary holding the reservation context for the current session.
    Returns:
        A dictionary with the current consolidated reservation details.
    """
    return {"status": "success", "current_details": current_details}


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
        customer_phone_number: Phone number of the person booking.
        customer_email: E-mail id of the person booking.
    Returns:
        A dictionary with reservation details if successful, or an error message.
    """
    # Keeping separate input validation for more finegrained information on invalid details.
    if not data_utils.is_valid_phone(customer_phone_number):
        return {
            "status":
            "error",
            "message":
            "Invalid contact info. Please provide a 10-digit phone number."
        }
    if not data_utils.is_valid_email(customer_email):
        return {
            "status": "error",
            "message": "Invalid contact info. Please provide a valid email id."
        }
    if not data_utils.is_valid_date_format(
            date_str) or not data_utils.is_future_date(date_str):
        return {
            "status":
            "error",
            "message":
            "Invalid reservation date. Date must be in `YYYY-MM-DD` format and for a future day."
        }
    if not data_utils.is_valid_time_format(time_str):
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
        return {
            "status":
            "error",
            "message":
            f"The time {time_str} is not a valid reservable slot for {RESTAURANT_NAME} at {location}."
        }

    # Final availability check before booking (redundant with LLM's call, but for robustness)
    availability = get_restaurant_availability(location, date_str, party_size,
                                               time_str)
    if availability["status"] != "success":
        return {"status": "error", "message": availability["info"]}

    confirmation_id = data_utils.generate_confirmation_id()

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
        "location": location
    })
    RESERVATION_LOCATION_MAP[confirmation_id] = location

    return {
        "status": "success",
        "message":
        f"Reservation successfully made! Confirmation Id: {confirmation_id}",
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
    Finds a reservation by confirmation ID.
    Args:
        confirmation_id: The unique ID of the reservation.
    Returns:
        A dictionary with reservation details if found, or an error message.
    """
    # Iterate directly through locations in RESTAURANT_DATA
    loc_name = RESERVATION_LOCATION_MAP[confirmation_id]
    loc_data = RESTAURANT_DATA[loc_name]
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

    loc_name = RESERVATION_LOCATION_MAP[confirmation_id]
    loc_data = RESTAURANT_DATA[loc_name]
    for date_str, reservations_list in loc_data["reservations"].items():
        for i in range(len(reservations_list) - 1, -1, -1):
            res = reservations_list[i]
            if res.get("reservation_id") == confirmation_id:
                del loc_data["reservations"][date_str][i]
                if not loc_data["reservations"][
                        date_str]:  # If no reservations left for the date
                    del loc_data["reservations"][date_str]
                RESERVATION_LOCATION_MAP.pop(confirmation_id)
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
        new_location: Optional[str] = None,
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
        new_location: Optional new location.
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
    details_valid = validate_reservation_details(location=new_location, date_str=new_date_str, time_str=new_time_str, party_size=new_party_size, customer_name=new_customer_name, customer_phone_number=new_customer_phone_number, customer_email=new_customer_email)
    if details_valid["status"] != "success":
        return {
            "status": "error",
            "message": details_valid["info"]
        }

    proposed_location = new_location if new_location else old_res["location"]
    proposed_date = new_date_str if new_date_str else old_res["date"]
    proposed_time = new_time_str if new_time_str else old_res["time"]
    proposed_party_size = new_party_size if new_party_size else old_res[
        "party_size"]

    # Temporarily remove the old reservation to check availability correctly
    cancel_reservation(confirmation_id=confirmation_id)

    availability_check = get_restaurant_availability(proposed_location,
                                                     proposed_date,
                                                     proposed_party_size,
                                                     proposed_time)

    if availability_check["status"] != "success":
        # If modification fails, re-add the original reservation
        if old_res["date"] not in RESTAURANT_DATA[
                old_res["location"]]["reservations"]:
            RESTAURANT_DATA[old_res["location"]]["reservations"][
                old_res["date"]] = []
        RESTAURANT_DATA[old_res["location"]]["reservations"][
            old_res["date"]].append(old_res)
        RESERVATION_LOCATION_MAP[confirmation_id] = old_res["location"]
        return {
            "status":
            "error",
            "message":
            f"Proposed modification to {proposed_date} at {proposed_time} for {proposed_party_size} people is not available."
        }

    updated_res = old_res.copy()
    updated_res["location"] = proposed_location
    updated_res["date"] = proposed_date
    updated_res["time"] = proposed_time
    updated_res["party_size"] = proposed_party_size
    if new_customer_name: updated_res["customer_name"] = new_customer_name
    if new_customer_phone_number:
        updated_res["customer_phone_number"] = new_customer_phone_number
    if new_customer_email: updated_res["customer_email"] = new_customer_email

    # Add the updated reservation
    if proposed_date not in RESTAURANT_DATA[proposed_location]["reservations"]:
        RESTAURANT_DATA[proposed_location]["reservations"][proposed_date] = []

    RESTAURANT_DATA[proposed_location]["reservations"][proposed_date].append(
        updated_res)
    RESERVATION_LOCATION_MAP[confirmation_id] = proposed_location

    return {
        "status": "success",
        "message": f"Reservation {confirmation_id} modified successfully!",
        "new_details": updated_res,
    }
