"""Main Application."""

import os
import datetime
from typing import Dict, Any

from google import genai
from google.genai import types
import streamlit as st

import rms_tools

# --- Streamlit UI ---
st.set_page_config(
    page_title=f"{rms_tools.RESTAURANT_NAME} AI (Restaurant Reservation)",
    layout="wide")
st.title(f"🍽️ {rms_tools.RESTAURANT_NAME} AI")
st.subheader("Your AI Assistant for Restaurant Reservations")

# --- Configure Gemini API (Replace with your actual API key) ---
try:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
except KeyError:
    st.error(
        "ERROR: GEMINI_API_KEY environment variable not set. Please set it or hardcode your API key for testing."
    )
    st.stop()  # Stop the Streamlit app if API key is not configured

# --- Gemini Tool Definitions ---

all_restaurant_functions = [
    types.FunctionDeclaration( # get_restaurant_info
        name='get_restaurant_info',
        description='Retrieves information about a specific Foodie Spot location, such as address, operating hours, capacity, cuisine, or theme.',
        parameters={
            'type': 'object',
            'properties': {
                'location': {'type': 'string', 'description': 'The specific location of the Foodie Spot branch, e.g., "Koregaon Park", "Hinjewadi".'},
                'info_type': {'type': 'string', 'description': 'Optional. Specific info to retrieve, like "address", "hours", "capacity", "cuisine", "theme", or "all". Defaults to "all".', 'enum': ['address', 'hours', 'capacity', 'cuisine', 'theme', 'all']},
            },
            'required': ['location'],
        },
    ),
    types.FunctionDeclaration( # get_restaurant_availability
        name='get_restaurant_availability',
        description='Checks reservation availability for a given Foodie Spot location, date, and party size. Provide available times if slots are open. Date must be in `YYYY-MM-DD` format and for a future day. Party size must be a positive integer.',
        parameters={
            'type': 'object',
            'properties': {
                'location': {'type': 'string', 'description': 'The specific location of the Foodie Spot branch.'},
                'date_str': {'type': 'string', 'description': 'The desired date for the reservation in `YYYY-MM-DD` format.'},
                'party_size': {'type': 'integer', 'description': 'The number of people in the party.'},
            },
            'required': ['location', 'date_str', 'party_size'],
        },
    ),
    types.FunctionDeclaration( # make_reservation
        name='make_reservation',
        description='Makes a reservation at the specified Foodie Spot location for the given details. This function should only be called AFTER availability has been confirmed and all customer details (name, contact) are collected and CONFIRMED by the user. Contact info must be a 10-digit phone number or a valid email.',
        parameters={
            'type': 'object',
            'properties': {
                'location': {'type': 'string', 'description': 'The specific location.'},
                'date_str': {'type': 'string', 'description': 'The desired date (`YYYY-MM-DD`), must be a future date.'},
                'time_str': {'type': 'string', 'description': 'The desired time (`HH:MM`).'},
                'party_size': {'type': 'integer', 'description': 'Number of people (positive integer).'},
                'customer_name': {'type': 'string', 'description': 'Name of the person booking.'},
                'contact_info': {'type': 'string', 'description': 'Contact phone number (10 digits) or email address.'},
            },
            'required': ['location', 'date_str', 'time_str', 'party_size', 'customer_name', 'contact_info'],
        },
    ),
    types.FunctionDeclaration( # find_reservation
        name='find_reservation',
        description='Finds an existing reservation for Foodie Spot by confirmation ID or customer details (name AND contact info). Contact info must be a valid phone number or email.',
        parameters={
            'type': 'object',
            'properties': {
                'confirmation_id': {'type': 'string', 'description': 'Optional. The unique ID of the reservation.'},
                'customer_name': {'type': 'string', 'description': 'Optional. The name used for the reservation.'},
                'contact_info': {'type': 'string', 'description': 'Optional. The contact info (phone or email) used for the reservation.'},
            },
            'required': [],
        },
    ),
    types.FunctionDeclaration( # cancel_reservation
        name='cancel_reservation',
        description='Cancels an existing reservation for Foodie Spot using its confirmation ID. This should only be called AFTER the reservation has been found and user confirms cancellation.',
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
        description='Modifies an existing reservation for Foodie Spot. Finds the reservation by confirmation ID and updates specified fields. You can update the date, time, party size, customer name, or contact info. Only call this function after confirming the new details with the user and checking availability for new date/time/party size. New contact info must be a valid phone number or email. New date must be future.',
        parameters={
            'type': 'object',
            'properties': {
                'confirmation_id': {'type': 'string', 'description': 'The ID of the reservation to modify.'},
                'new_date_str': {'type': 'string', 'description': 'Optional new date for the reservation (`YYYY-MM-DD`), must be a future date.'},
                'new_time_str': {'type': 'string', 'description': 'Optional new time for the reservation (`HH:MM`).'},
                'new_party_size': {'type': 'integer', 'description': 'Optional new number of people for the reservation (positive integer).'},
                'new_customer_name': {'type': 'string', 'description': 'Optional new name for the customer.'},
                'new_contact_info': {'type': 'string', 'description': 'Optional new contact phone number (10 digits) or email address.'},
            },
            'required': ['confirmation_id'],
        },
    ),
    types.FunctionDeclaration( # get_all_locations
        name='get_all_locations',
        description='Fetches a list of all available Foodie Spot locations. Use this if the user asks to see all Foodie Spot branches or available locations.',
        parameters={
            'type': 'object',
            'properties': {},
        },
    ),
    types.FunctionDeclaration( # recommend_location_by_preferences (UPDATED)
        name='recommend_location_by_preferences',
        description='Recommends Foodie Spot locations based on customer preferences for cuisine, theme, or a specific area. Use this when the user expresses a preference for a type of food, dining experience, or a specific area in Pune (e.g., "Koregaon Park", "Hinjewadi").',
        parameters={
            'type': 'object',
            'properties': {
                'cuisine': {'type': 'string', 'description': 'Optional. The desired cuisine type (e.g., "Indian", "Italian", "Chinese", "Continental", "Mexican", "Thai", "Seafood", "Cafe", "Pub Grub").'},
                'theme': {'type': 'string', 'description': 'Optional. The desired restaurant theme (e.g., "Fine Dining", "Casual Dining", "Cafe", "Pub & Brewery", "Rooftop", "Family-Friendly", "Lounge", "Themed").'},
                'location_area': {'type': 'string', 'description': 'Optional. A specific area in Pune to search within (e.g., "Koregaon Park", "Viman Nagar", "Hinjewadi").'},
            },
            'required': [],
        },
    ),
]

# Wrap all these types.FunctionDeclarations within a single Tool object
tools = [types.Tool(function_declarations=all_restaurant_functions)]


@st.cache_resource
def get_llm_chat_session():
    return client.chats.create(
        model=
        "gemini-1.5-flash-8b",  #'gemini-1.5-flash-latest', # Or 'gemini-1.5-flash-001'
        config=types.GenerateContentConfig(
            tools=tools,
            system_instruction=(
                # "You are 'TableMate AI', a friendly and efficient conversational AI assistant for making, "
                # "modifying, or cancelling restaurant reservations. " # REMOVED specific location mentions
                # "Your primary goal is to assist users with their reservation needs by calling the provided tools. "
                # "Always confirm all necessary details (restaurant, location, date, time, party size, customer name, contact) "
                # "with the user before making a reservation and do remember these details. If the user doesn't specify a restaurant or location, "
                # "you must ask them which one they prefer, offering available options if unsure. " # Added instruction to ask for location
                # "If a tool call returns an error or no availability, apologize to the user and offer alternatives "
                # "(e.g., different times/dates, another location, or suggesting they call the restaurant directly). "
                # "If you need to find a reservation, clarify whether the user has a confirmation ID or needs to search by name and contact."
                # f"The current date is {datetime.date.today().strftime('%Y-%m-%d')}."
                f"You are '{rms_tools.RESTAURANT_NAME} AI', a friendly and efficient conversational AI assistant for making, "
                f"modifying, or cancelling reservations for **{rms_tools.RESTAURANT_NAME}**, a restaurant with multiple locations. "
                "Your primary goal is to assist users with their reservation needs by calling the provided tools. "
                "**In the beginning of the conversation or if the user doesn't specify a location, "
                f"proactively ask them about their preferences to help them choose a {rms_tools.RESTAURANT_NAME} branch.** "
                "You can ask for a desired cuisine, dining theme, or a specific area in Pune they'd like to dine in, "
                "using the `rms_tools.recommend_location_by_preferences` tool. "
                "Always confirm all necessary details (location, date, time, party size, customer name, contact) "
                "with the user before making a reservation. If a tool call returns an error or no availability, "
                "apologize to the user and offer alternatives (e.g., different times/dates, another location, or suggesting they call the {rms_tools.RESTAURANT_NAME} branch directly). "
                f"If you need to find a reservation, clarify whether the user has a confirmation ID or needs to search by name and contact."
                "When modifying a reservation, ensure you confirm ALL new details with the user before attempting the modification."
                f"The current date is {datetime.date.today().strftime('%Y-%m-%d')}."
            )))


chat = get_llm_chat_session()


# --- Function to Execute Tool Calls ---
def execute_tool_call(function_call: Any) -> Dict[str, Any]:
    """
    Executes a dummy RMS function based on the LLM's function call.
    """
    function_name = function_call.name
    print(function_name)
    function_args = {k: v for k, v in function_call.args.items()}

    st.sidebar.markdown(
        f"**_Calling function:_** `{function_name}` with args: `{function_args}`",
        unsafe_allow_html=True)

    if function_name == "get_restaurant_info":
        return rms_tools.get_restaurant_info(**function_args)
    elif function_name == "get_restaurant_availability":
        return rms_tools.get_restaurant_availability(**function_args)
    elif function_name == "make_reservation":
        return rms_tools.make_reservation(**function_args)
    elif function_name == "find_reservation":
        return rms_tools.find_reservation(**function_args)
    elif function_name == "cancel_reservation":
        return rms_tools.cancel_reservation(**function_args)
    elif function_name == "modify_reservation":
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
    print(response.text)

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
                print(tool_response)
                st.sidebar.markdown(f"**_Tool Result:_** `{tool_response}`"
                                    )  # Debug print in sidebar

                # Send tool response back to the model
                response = st.session_state.chat_session.send_message(
                    types.Part.from_function_response(
                        name=function_call_part.name, response=tool_response))
            else:
                # Model provides a text response
                ai_response_text = response.candidates[0].content.parts[0].text
                st.markdown(ai_response_text)
                st.session_state.chat_history.append(
                    types.Content(
                        role="model",
                        parts=[types.Part.from_text(text=ai_response_text)]))
                break  # Exit loop if model returns text

    st.rerun()  # Rerun to update chat history in UI immediately