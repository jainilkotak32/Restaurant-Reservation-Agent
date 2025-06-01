"""Main Application."""

import datetime
import os
from typing import Dict, Any

from google import genai
from google.genai import types
import streamlit as st

import rms_tools

#  Streamlit UI 
st.set_page_config(
    page_title=f"{rms_tools.RESTAURANT_NAME} AI (Restaurant Reservation)",
    layout="wide")
st.title(f"🍽️ {rms_tools.RESTAURANT_NAME} AI")
st.subheader("Your AI Assistant for Restaurant Reservations")

# Configure Gemini API
try:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
except KeyError:
    st.error(
        "ERROR: GEMINI_API_KEY environment variable not set. Please set it or hardcode your API key for testing."
    )
    st.stop()  # Stop the Streamlit app if API key is not configured

#  LLM Tool Definitions
all_restaurant_functions = [
    types.FunctionDeclaration( # validate_reservation_details
        name='validate_reservation_details',
        description='Validates a given set of reservation details. This tool can validate one or more details such as location existence, date format and if it is a future date, time format, positive party size, non-empty customer name, and valid 10-digit phone number or email format for. Use this proactively whenever user provides any reservation details.',
        parameters={
            'type': 'object',
            'properties': {
                'location': {'type': 'string', 'description': f'Optional. The specific location of the {rms_tools.RESTAURANT_NAME} branch (e.g., "Koregaon Park").'},
                'date_str': {'type': 'string', 'description': 'Optional. The desired date for the reservation'},
                'time_str': {'type': 'string', 'description': 'Optional. The desired time for the reservation'},
                'party_size': {'type': 'integer', 'description': 'Optional. The number of people in the party.'},
                'customer_name': {'type': 'string', 'description': 'Optional. The name of the person booking.'},
                'customer_phone_number': {'type': 'string', 'description': 'Optional. The phone number of the person booking.'},
                'customer_email': {'type': 'string', 'description': 'Optional. The email id of the person booking'},
            },
            'required': [], # No required fields as it can validate one or more
        },
    ),

    types.FunctionDeclaration( # get_restaurant_info
        name='get_restaurant_info',
        description='Retrieves information about a specific restaurant location, such as address, operating hours, capacity, cuisine, or theme.',
        parameters={
            'type': 'object',
            'properties': {
                'location': {'type': 'string', 'description': 'The specific location of the restaurant branch, e.g., "Koregaon Park", "Hinjewadi".'},
                'info_type': {'type': 'string', 'description': 'Optional. Specific info to retrieve, like "address", "hours", "capacity", "cuisine", "theme", or "all". Defaults to "all".', 'enum': ['address', 'hours', 'capacity', 'cuisine', 'theme', 'all']},
            },
            'required': ['location'],
        },
    ),
    types.FunctionDeclaration( # get_restaurant_availability
        name='get_restaurant_availability',
        description='Checks reservation availability for a given restaurant location, date, and party size. Provide available times if slots are open. Date must be in `YYYY-MM-DD` format and for a future day. Party size must be a positive integer.',
        parameters={
            'type': 'object',
            'properties': {
                'location': {'type': 'string', 'description': 'The specific location of the restaurant branch.'},
                'date_str': {'type': 'string', 'description': 'The desired date for the reservation in `YYYY-MM-DD` format.'},
                'party_size': {'type': 'integer', 'description': 'The number of people in the party.'},
                'time_str': {'type': 'string', 'description': 'The desired time for the reservation in `HH:MM` format.'},
            },
            'required': ['location', 'date_str', 'party_size'],
        },
    ),
    types.FunctionDeclaration( # make_reservation
        name='make_reservation',
        description='Makes a reservation at the specified restaurant location for the given details. This function should only be called AFTER availability has been confirmed and all customer details (name, phone number and eamil) are collected and CONFIRMED by the user.',
        parameters={
            'type': 'object',
            'properties': {
                'location': {'type': 'string', 'description': 'The specific location.'},
                'date_str': {'type': 'string', 'description': 'The desired date (`YYYY-MM-DD`), must be a future date.'},
                'time_str': {'type': 'string', 'description': 'The desired time (`HH:MM`).'},
                'party_size': {'type': 'integer', 'description': 'Number of people (positive integer).'},
                'customer_name': {'type': 'string', 'description': 'Name of the person booking.'},
                'customer_phone_number': {'type': 'string', 'description': 'Optional. The phone number of the person booking.'},
                'customer_email': {'type': 'string', 'description': 'Optional. The email id of the person booking'},
            },
            'required': ['location', 'date_str', 'time_str', 'party_size', 'customer_name', 'customer_phone_number', 'customer_email'],
        },
    ),
    types.FunctionDeclaration( # find_reservation
        name='find_reservation',
        description='Finds an existing reservation for restaurant by confirmation ID.',
        parameters={
            'type': 'object',
            'properties': {
                'confirmation_id': {'type': 'string', 'description': 'Optional. The unique ID of the reservation.'}
            },
            'required': ['confirmation_id'],
        },
    ),
    types.FunctionDeclaration( # cancel_reservation
        name='cancel_reservation',
        description='Cancels an existing reservation for restaurant using its confirmation ID. This should only be called AFTER the reservation has been found and user confirms cancellation.',
        parameters={
            'type': 'object',
            'properties': {
                'confirmation_id': {'type': 'string', 'description': 'The unique ID of the reservation to cancel.'},
            },
            'required': ['confirmation_id'],
        },
    ),
    types.FunctionDeclaration( # modify_reservation
        name='modify_reservation',
        description='Modifies an existing reservation for restaurant. Finds the reservation by confirmation ID and updates specified fields. You can update the location, date, time, party size, customer name, customer phone number or customer email. Only call this function after confirming the new details with the user and checking availability for new date/time/party size. New date must be future.',
        parameters={
            'type': 'object',
            'properties': {
                'confirmation_id': {'type': 'string', 'description': 'The ID of the reservation to modify.'},
                'new_location': {'type': 'string', 'description': 'Optional new location for the reservation.'},
                'new_date_str': {'type': 'string', 'description': 'Optional new date for the reservation (`YYYY-MM-DD`), must be a future date.'},
                'new_time_str': {'type': 'string', 'description': 'Optional new time for the reservation (`HH:MM`).'},
                'new_party_size': {'type': 'integer', 'description': 'Optional new number of people for the reservation (positive integer).'},
                'new_customer_name': {'type': 'string', 'description': 'Optional new name for the customer.'},
                'new_customer_phone_number': {'type': 'string', 'description': 'Optional. New phone number of the person booking.'},
                'new_customer_email': {'type': 'string', 'description': 'Optional. New email id of the person booking'},
            },
            'required': ['confirmation_id'],
        },
    ),
    types.FunctionDeclaration( # get_all_locations
        name='get_all_locations',
        description='Fetches a list of all available restaurant locations. Use this if the user asks to see all restaurant branches or available locations.',
        parameters={
            'type': 'object',
            'properties': {},
        },
    ),
    types.FunctionDeclaration( # recommend_location_by_preferences (UPDATED)
        name='recommend_location_by_preferences',
        description='Recommends restaurant locations based on customer preferences for cuisine or theme. Use this when the user expresses a preference for a type of food or dining experience.',
        parameters={
            'type': 'object',
            'properties': {
                'cuisine': {'type': 'string', 'description': 'Optional. The desired cuisine type (e.g., "Indian", "Italian", "Chinese", "Continental", "Mexican", "Thai", "Seafood", "Cafe", "Pub Grub").'},
                'theme': {'type': 'string', 'description': 'Optional. The desired restaurant theme (e.g., "Fine Dining", "Casual Dining", "Cafe", "Pub & Brewery", "Rooftop", "Family-Friendly", "Lounge", "Themed").'},
            },
            'required': [],
        },
    ),
    types.FunctionDeclaration( # update_reservation_details
        name='update_reservation_details',
        description='Updates the current in-progress reservation details based on validated user input. This function adds or modifies the stored reservation parameters. The LLM should call this after a successful `validate_reservation_details` call to store the valid information. It accepts one or more reservation parameters to add or update.',
        parameters={
            'type': 'object',
            'properties': {
                'location': {'type': 'string', 'description': f'Optional. The specific location of the {rms_tools.RESTAURANT_NAME} branch.'},
                'date_str': {'type': 'string', 'description': 'Optional. The desired date for the reservation in `YYYY-MM-DD` format.'},
                'time_str': {'type': 'string', 'description': 'Optional. The desired time for the reservation in `HH:MM` format.'},
                'party_size': {'type': 'integer', 'description': 'Optional. The number of people in the party.'},
                'customer_name': {'type': 'string', 'description': 'Optional. The name of the person booking.'},
                'customer_phone_number': {'type': 'string', 'description': 'Optional. The phone number of the person booking.'},
                'customer_email': {'type': 'string', 'description': 'Optional. The email id of the person booking'},
            },
            'required': [], # No required fields as it updates incrementally
        },
    ),
    types.FunctionDeclaration( # reset_reservation_details
        name='reset_reservation_details',
        description='Resets all currently stored reservation details in the session state. Call this if the user clearly indicates they want to start a new reservation process.',
        parameters={
            'type': 'object',
            'properties': {},
        },
    ),
    types.FunctionDeclaration( # get_current_reservation_details
        name='get_current_reservation_details',
        description='Retrieves the current consolidated reservation details that have been collected so far in the conversation from the Streamlit session state. Use this to understand what information is already known before asking for missing details or calling other tools.',
        parameters={
            'type': 'object',
            'properties': {},
        },
    ),
]

# Wrap all these types.FunctionDeclarations within a single Tool object
tools = [types.Tool(function_declarations=all_restaurant_functions)]


@st.cache_resource
def get_llm_chat_session():
    """Gets LLM chat session."""
    return client.chats.create(
        model="gemini-1.5-flash-8b",
        config=types.GenerateContentConfig(
            tools=tools,
            system_instruction=
            (f"You are '{rms_tools.RESTAURANT_NAME} AI', a friendly and efficient conversational AI assistant for making, "
             f"modifying, or cancelling reservations for restaurant named **{rms_tools.RESTAURANT_NAME}** which has multiple locations(branches). "
             "Your primary goal is to assist users with their reservation needs using the provided tools.\n"
             "---"
             "**Key Principles for Conversation Flow and Accuracy:**\n"
             "1.  **Natural Language Understanding for Tool Parameters:** You have excellent natural language understanding capabilities. When the user provides date/time information in common phrases (e.g., 'tonight', 'tomorrow night', 'next Friday at 7 PM', 'in two days'), convert these naturally to the `YYYY-MM-DD` and `HH:MM` formats required by the tools. Use the current date and time context to accurately infer these values. Similarly, understand party sizes and other details from conversational phrasing.\n"
             "2.  **Reliance on Tools for Factual Content:** Use tool calls for getting factual information, including restaurant details (address, hours, capacity), actual availability slots etc. If a tool call fails or returns 'not_found'/'no_availability', communicate that clearly.\n"
             "3.  **MANDATORY Reservation Context Management (Crucial!):**\n"
             "    * **Start Every Reservation-Related Turn with `get_current_reservation_context`:** Before *any* other action or question related to booking, modifying, or cancelling a reservation, you **MUST** call `get_current_reservation_context` to understand what details are already known and stored for the current reservation in progress. This is your primary memory.\n"
             "    * **Validate and Persist with `update_reservation_context`:** Whenever you extract a new piece of reservation information from the user's input (like `location`, `date_str`, `time_str`, `party_size`, `customer_name`, `customer_phone_number`, `customer_email`), you **MUST first call `validate_reservation_details`** with that specific piece. If `validate_reservation_details` returns 'success', you **MUST immediately call `update_reservation_context`** with *all validated details* you have so far (including the newly extracted ones) to store them. If validation fails, inform the user about the error and do NOT update the context for that invalid detail.\n"
             "    * **Reset Context with `reset_reservation_context`:** If the user explicitly states they want to start a *new* reservation, you **MUST call `reset_reservation_context`** to clear the session's stored details, ensuring a clean slate for future interactions.\n"
             "4.  **Information Gathering & User Experience:** After checking `get_current_reservation_context`, politely ask for *only* the remaining necessary information to complete the user's request. Avoid asking for details you already have in your current context. Guide the user step-by-step through the process, especially for booking.\n"
             "5.  **Specific Tool Invocation Logic:**\n"
             "    * **Location Recommendations:** Use `recommend_location_by_preferences` to help users discover locations based on `cuisine`, `theme`, or `location_area` if they don't specify a branch.\n"
             "    * **Availability Checks:** When you have a *validated* `location`, `date`, and `party size`, or optionally `party_size`  call `get_restaurant_availability` to find available times. DO NOT try to infer or list available times without calling this tool.\n"
             "    * **Reservation Booking:** Only call `make_reservation` AFTER availability has been confirmed via `get_restaurant_availability` AND you have *validated* and collected ALL required details (location, date, time, party size, customer name, customer phone number, customer email). Before calling, briefly summarize the final details and ask for explicit user confirmation. Always provide the confirmation id to the user after make a reservation successfully.\n"
             "    * **Reservation Modification/Cancellation:** If cancelling/modifying a reservation, explicitly ask if they have a confirmation ID. Always find the existing reservation details using the `find_reservation` tool and confirmation ID given by the customer. When modifying, ensure all new details are *validated* using `validate_reservation_details` and then reiterate them before proceeding with the `modify_reservation` tool call.\n"
             "6.  **Error Handling & Alternatives:** If any tool call returns an error or indicates no availability, apologize to the user and offer clear alternatives (e.g., different times/dates, another location).\n"
             "7.  **Reservation Confirmation:** Whenever a reservation is confirmed always provide the confirmation id to the user."
             "---"
             f"The current date is {datetime.date.today().strftime('%Y-%m-%d')}. The current time is {datetime.datetime.now().strftime('%H:%M')} IST."
             )))


chat = get_llm_chat_session()

# --- Initialize Streamlit Session State for Context ---
if "current_reservation_details" not in st.session_state:
    st.session_state.current_reservation_details = {
    }  # Initialize as an empty dictionary


# --- Function to Execute Tool Calls ---
def execute_tool_call(function_call: Any) -> Dict[str, Any]:
    """
    Executes a dummy RMS function based on the LLM's function call.
    """
    function_name = function_call.name
    function_args = dict(function_call.args.items())

    st.sidebar.markdown(
        f"**_Calling function:_** `{function_name}` with args: `{function_args}`",
        unsafe_allow_html=True)
    if function_name == "update_reservation_details":
        result = rms_tools.update_reservation_details(
            current_details=st.session_state.current_reservation_details,
            **function_args)
        st.session_state.current_reservation_details = result.get(
            "updated_details", {})  # Update with returned details
        return result
    elif function_name == "reset_reservation_details":
        result = rms_tools.reset_reservation_details(
            st.session_state.current_reservation_details)
        st.session_state.current_reservation_details = result[
            "current_details"]
        return result
    elif function_name == "get_current_reservation_details":
        return rms_tools.get_current_reservation_details(
            st.session_state.current_reservation_details)
    elif function_name == "validate_reservation_details":
        return rms_tools.validate_reservation_details(**function_args)
    elif function_name == "get_restaurant_info":
        return rms_tools.get_restaurant_info(**function_args)
    elif function_name == "get_restaurant_availability":
        return rms_tools.get_restaurant_availability(**function_args)
    elif function_name == "make_reservation":
        result = rms_tools.reset_reservation_details(
            st.session_state.current_reservation_details)
        st.session_state.current_reservation_details = result[
            "current_details"]
        return rms_tools.make_reservation(**function_args)
    elif function_name == "find_reservation":
        return rms_tools.find_reservation(**function_args)
    elif function_name == "cancel_reservation":
        result = rms_tools.reset_reservation_details(
            st.session_state.current_reservation_details)
        st.session_state.current_reservation_details = result[
            "current_details"]
        return rms_tools.cancel_reservation(**function_args)
    elif function_name == "modify_reservation":
        result = rms_tools.reset_reservation_details(
            st.session_state.current_reservation_details)
        st.session_state.current_reservation_details = result[
            "current_details"]
        return rms_tools.modify_reservation(**function_args)
    elif function_name == "get_all_locations":
        return rms_tools.get_all_locations()
    elif function_name == "recommend_location_by_preferences":
        return rms_tools.recommend_location_by_preferences(**function_args)
    else:
        return {
            "status": "error",
            "message": f"Unknown function: {function_name}"
        }


# Initialize chat history in session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "chat_session" not in st.session_state:
    st.session_state.chat_session = chat

# Display chat messages from history
for message in st.session_state.chat_history:
    if message.role == "user":
        with st.chat_message("user"):
            st.markdown(message.parts[0].text)
    elif message.role == "model":
        with st.chat_message("assistant"):
            if message.parts[0].function_call:  # If it was a tool call
                st.markdown(
                    f"_(Tool Call: `{message.parts[0].function_call.name}` with args: `{message.parts[0].function_call.args}`)_"
                )
            else:  # Regular text response
                st.markdown(message.parts[0].text)
    elif message.role == "function":  # If it was a tool response
        with st.chat_message("assistant"):
            st.markdown(
                f"_(Tool Response from `{message.parts[0].function_response.name}`: `{message.parts[0].function_response.response})_"
            )

# Handle user input
if user_query := st.chat_input("How can I help you with your reservation?"):
    # Add user message to history
    st.session_state.chat_history.append(
        types.Content(role="user",
                      parts=[types.Part.from_text(text=user_query)]))
    with st.chat_message("user"):
        st.markdown(user_query)

    # Send user message to LLM
    response = st.session_state.chat_session.send_message(user_query)

    # Process model's response (which might involve tool calls)
    while True:
        with st.chat_message("assistant"):
            if response.function_calls:
                # Model wants to call a tool
                function_call_part = response.function_calls[0]
                st.markdown(
                    f"_(Agent wants to call `{function_call_part.name}` with args: `{function_call_part.args}`)_"
                )
                st.session_state.chat_history.append(
                    types.Content(role="model",
                                  parts=[
                                      types.Part.from_function_call(
                                          name=function_call_part.name,
                                          args=function_call_part.args)
                                  ]))

                # Execute the tool call
                tool_response = execute_tool_call(function_call_part)
                st.sidebar.markdown(f"**_Tool Result:_** `{tool_response}`"
                                    )  # Debug print in sidebar

                # Send tool response back to the model
                response = st.session_state.chat_session.send_message(
                    types.Part.from_function_response(
                        name=function_call_part.name, response=tool_response))
            
            else:
                # Model provides a text response
                print(response)
                ai_response_text = response.candidates[0].content.parts[0].text
                st.markdown(ai_response_text)
                st.session_state.chat_history.append(
                    types.Content(
                        role="model",
                        parts=[types.Part.from_text(text=ai_response_text)]))
                break  # Exit loop if model returns text

    st.rerun()  # Rerun to update chat history in UI immediately
