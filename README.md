# 🍽️ Foodie Spot AI: Your Conversational Restaurant Reservation Agent

## Table of Contents

  * [About Foodie Spot AI](#about-foodie-spot-ai)
  * [Use Case and Business Strategy](#use-case-and-business-strategy)
  * [Features](#features)
  * [How It Works](#how-it-works)
  * [Tools Used](#tools-used)
  * [Prompt Engineering Strategy](#prompt-engineering-strategy)
  * [Getting Started](#getting-started)
      * [Prerequisites](#prerequisites)
      * [Installation](#installation)
      * [Running the Application](#running-the-application)
  * [Conversation Examples](#conversation-examples)
  * [Project Structure](#project-structure)
  * [Future Enhancements](#future-enhancements)

-----

## About Foodie Spot AI

Welcome to **Foodie Spot AI**\! This is a smart, conversational AI assistant designed to streamline the restaurant reservation process for "Foodie Spot" – a fictional chain of restaurants across Pune, India. Built with Google's Gemini-1.5-Flash-8b model and Streamlit, this agent allows users to interact naturally to book, modify, find, and cancel reservations, as well as get information about restaurant locations and recommendations.

-----

## Use Case and Business Strategy
Checkout the use case and business strategy for this Conversational AI Restaurant Reservation Agent(Foodie Spot AI) in the doc linked below:

* [Foodie Spot AI: Usecase and Business Strategy](https://docs.google.com/document/d/1z2apVkpy_JqUq_4l4VRVcOLv2yaYBFEjOVdfxoZXjVM/edit?usp=sharing)

-----

## Features

  * **Book Reservations:** Easily make new reservations by providing details like location, date, time, party size, customer name, email and phone number.
  * **Find Reservations:** Locate existing reservations using a confirmation ID.
  * **Modify Reservations:** Update details of an existing reservation (date, time, party size, name, contact details).
  * **Cancel Reservations:** Cancel unwanted reservations with a confirmation ID.
  * **Restaurant Information:** Get details about specific Foodie Spot locations (address, hours, capacity, cuisine, theme).
  * **Location Recommendations:** Discover Foodie Spot branches based on preferred cuisine or theme.
  * **Intelligent Context Management:** The AI remembers previously provided reservation details within the same conversation, avoiding repetitive questions.
  * **Input Validation:** Proactively validates user input for dates, times, party sizes, and contact information.

-----

## How It Works

The **Foodie Spot AI** operates by combining a powerful Large Language Model (LLM) with a set of well-defined tools (functions) that interact with a simulated Restaurant Management System (RMS).

1.  **User Input:** You type your request into the Streamlit chat interface.
2.  **LLM Processing:** The LLM receives your query. It's guided by a detailed `system_instruction` prompt that tells it how to behave and *when* to use its tools.
3.  **Tool Selection:** Based on your query and its internal guidelines, the LLM decides which tool (or sequence of tools) to call to fulfill your request.
4.  **Context Management:** Crucially, the agent utilizes dedicated tools (`get_current_reservation_details`, `update_reservation_details`, `reset_reservation_details`) to store and retrieve reservation parameters. This means it remembers the details you've provided across turns.
5.  **Tool Execution:** The selected tool's corresponding Python function (from `rms_tools.py`) is executed with the parameters determined by the LLM.
6.  **Response Generation:** The output from the tool (e.g., available times, a confirmation ID, an error message) is fed back to the LLM. The LLM then generates a natural language response for you, using the tool's output as factual basis.

-----

## Tools Used

The AI agent has access to the following custom tools to manage reservations and retrieve restaurant information:

| Tool Name                       | Tool Purpose                                                                                                                              |
| :------------------------------ | :---------------------------------------------------------------------------------------------------------------------------------------- |
| `validate_reservation_details`  | Checks if provided reservation details (date, time, party size, contact, etc.) are in a valid format and logically sound.                   |
| `get_all_locations`           | Gets the list of all Foodie Spot Locations.                                   |
| `get_restaurant_info`           | Retrieves specific information (address, hours, capacity, cuisine, theme) about a Foodie Spot location.                                   |
| `get_restaurant_availability`   | Checks available reservation slots for a given location, date, party size and time(optional).                                                          |
| `make_reservation`              | Creates a new reservation once all details are confirmed and a slot is available.                                                         |
| `find_reservation`              | Searches for an existing reservation using the confirmation ID.                                                         |
| `modify_reservation`            | Updates the details of an existing reservation.                                                                                           |
| `cancel_reservation`            | Deletes an existing reservation.                                                                                                          |
| `recommend_location_by_preferences` | Suggests Foodie Spot locations based on user preferences for cuisine or theme.                                                     |
| `update_reservation_details`    | Adds or modifies reservation parameters in the internal session context.  |
| `get_current_reservation_details` | Retrieves all currently known reservation details from the session context.  |
| `reset_reservation_details`     | Clears all stored reservation details from the session context, typically after a reservation is completed or a new one is started.       |

-----

## Prompt Engineering Strategy
My engineering strategy focuses on these key principles:

1.  **Clear Persona & Goal Definition:**

      * The prompt explicitly defines the LLM's role as a "highly precise, friendly, and efficient AI assistant for **Foodie Spot** restaurants in Pune."
      * Its **ONLY purpose** is stated upfront: to manage reservations by meticulously using tools. This narrow focus helps prevent the LLM from hallucinating or going off-topic.

2.  **Prioritized & Explicit Tool Usage:**

      * **Immediate Context Management**: The prompt dictates that `get_current_reservation_details`, `validate_reservation_details`, and `update_reservation_details` *must* be called on every user turn if it involves or might involve a reservation. This ensures the LLM's "memory" is always up-to-date and consistent, tackling the common LLM challenge of maintaining conversational state. The sequential steps provide a mini-algorithm for the LLM to follow before generating a human-readable response.
      * **`immediately` Keyword**: Used strategically to enforce the rapid execution of crucial tool calls (e.g., after validating details, immediately update context).

3.  **Using to Tools for Facts:**

      * The directive "Use tool calls for getting factual information" prevents the LLM from inventing information like available times or restaurant addresses, ensuring all factual responses are grounded in tool outputs.

4.  **Efficient Information Gathering:**

      * The prompt encourages the LLM to ask *only* for the remaining missing details needed to complete the user's request by cross-referencing `get_current_reservation_details`. This minimizes redundant questions, improving user experience.

5.  **Structured Conversation Flow & Tooling Logic:**

      * Specific scenarios (Initial Discovery, New Reservation, Finding, Modifying, Cancelling) are detailed with clear instructions on which tools to prioritize and when (e.g., check availability *before* proposing final booking).
      * The prompt emphasizes confirming details with the user before committing to actions like `make_reservation`, acting as a critical human-in-the-loop validation step.

6.  **Contextual Awareness (Date/Time):**

      * Providing "Today's Date" and "Current Time" allows the LLM to correctly interpret relative time expressions like "tomorrow" or "tonight," enhancing its natural language understanding.

This multi-faceted approach to prompt engineering ensures the Foodie Spot AI is not just conversational, but also highly functional, reliable, and user-friendly in managing restaurant reservations.

-----

## Getting Started

Follow these instructions to get your Foodie Spot AI agent up and running locally.

### Prerequisites

Before you begin, ensure you have the following installed:

  * **Python 3.12+**
  * An **API Key** for the Gemini API.

### Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/jainilkotak32/restaurant_reservation_agent.git
    cd restaurant_reservation_agent
    ```

2.  **Create a virtual environment (recommended):**

    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install the required dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up your Gemini API Key:**
    You can set it as an environment variable before running the app:

    ```bash
    export GEMINI_API_KEY="your_api_key_here"
    ```

    (On Windows, use `set GEMINI_API_KEY="your_api_key_here"`)

### Running the Application

Once everything is set up, you can launch the Streamlit application:

```bash
streamlit run app.py
```

This will open the application in your web browser, usually at `http://localhost:8501`.

-----

## Conversation Examples

Here are some example interactions to demonstrate the agent's capabilities:

<pre>
<b>User:</b> Book a table
<b>Agent:</b> I'm ready to help you book a table. To get started, could you please tell me the location you'd like to book at?
</pre>
<pre>
<b>User:</b> I want Indian Food
<b>Agent:</b> (Tool Call: <i>recommend_location_by_preferences</i> with args: <i>{'cuisine': 'Indian'}</i>)
<b>Agent:</b> I see several Indian restaurants. To help me narrow down the choice, which of these locations would you prefer: Kondhwa, JM Road, Nigdi, or Baner?
</pre>
<pre>
<b>User:</b> Book for baner
<b>Agent:</b> Okay, Baner location. What date and time are you looking for? And how many people in your party?
</pre>
<pre>
<b>User:</b> Book for tonight at 11
<b>Agent:</b> (Tool Call: <i>get_current_reservation_details</i> with args: <i>{}</i>)
<b>Agent:</b> To confirm, you'd like a table at the Baner location tonight at 11 PM. How many people are in your party? And could you please provide your name and phone number? Also, your email address would be helpful.
</pre>
<pre>
<b>User:</b> We are 5 people
<b>Agent:</b> Okay, 5 people. And your name, phone number, and email address, please?
</pre>
<pre>
<b>User:</b> I am Rahul, my email is rahul@naamtosunhoga.com, my number is 9898989898
<b>Agent:</b> (Tool Call: <i>get_restaurant_availability</i> with args: <i>{'party_size': 5, 'location': 'Baner', 'date_str': '2025-06-02', 'time_str': '23:00'}</i>)
<b>Agent:</b> Sorry, there are no tables available at 11 PM tonight at the Baner location for 5 people. However, there are several other times available. Would you like to consider 10 PM, 9:30 PM, 9 PM, 8:30 PM, 8 PM, 7:30 PM, 7 PM, or 6:30 PM?
</pre>
<pre>
<b>User:</b> Book for tomorrow
<b>Agent:</b> Okay, tomorrow. What time tomorrow would you like, and how many people are in your party? Also, could you please re-confirm your name, phone number, and email address: Rahul, rahul@naamtosunhoga.com, 9898989898?
</pre>
<pre>
<b>User:</b> 10pm. We are 5 people
<b>Agent:</b> (Tool Call: <i>get_restaurant_availability</i> with args: <i>{'date_str': '2025-06-03', 'time_str': '22:00', 'party_size': 5, 'location': 'Baner'}</i>)
<b>Agent:</b> (Tool Call: <i>make_reservation</i> with args: <i>{'customer_name': 'Rahul', 'party_size': 5, 'time_str': '22:00', 'date_str': '2025-06-03', 'customer_phone_number': '9898989898', 'location': 'Baner', 'customer_email': 'rahul@naamtosunhoga.com'}</i>)
<b>Agent:</b> Your reservation is confirmed! Your confirmation ID is 316B424C. Enjoy your dinner!
</pre>


-----

## Project Structure

```
.
├── app.py                     # Main Streamlit application
├── rms_tools.py               # Contains all the core RMS functions (tools)
├── data_utils.py              # Helper functions and mock restaurant data
├── requirements.txt           # Python dependencies
└── agent.py                   # Contains the LLM tool definitions, and system instruction.
```

-----

## Future Enhancements

  * **Persistence beyond Session:** Implement a simple database (e.g., SQLite) for `RESTAURANT_DATA` to make reservations persistent across app restarts.
  * **Improve Function Calling:** The LLM does not call the tools it should in some situations. Bigger models seem to do better in my experiments.
  * **User Authentication:** Add a basic login system.
  * **Deployment:** Deploy the application to a cloud platform like Google Cloud Run or Streamlit Community Cloud.
  * **Enhanced Error Messages:** Provide more nuanced user-facing error messages from tool outputs.
  * **Voice Interface:** Integrate a speech-to-text and text-to-speech module.
  