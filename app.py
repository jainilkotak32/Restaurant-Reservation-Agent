"""Main Application."""

from google.genai import types
import streamlit as st

import agent
import rms_tools

#  Streamlit UI 
st.set_page_config(
    page_title=f"{rms_tools.RESTAURANT_NAME} AI (Restaurant Reservation)",
    layout="wide")
st.title(f"🍽️ {rms_tools.RESTAURANT_NAME} AI")
st.subheader("Your AI Assistant for Restaurant Reservations")

# Restaurant Reservation Agent object
chat = agent.get_llm_chat_session()

# Initialize Streamlit Session State for Context
if "current_reservation_details" not in st.session_state:
    st.session_state.current_reservation_details = {
    }  # Initialize as an empty dictionary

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
                tool_response = agent.execute_tool_call(function_call_part)
                st.sidebar.markdown(f"**_Tool Result:_** `{tool_response}`"
                                    )  # Debug print in sidebar

                # Send tool response back to the model
                response = st.session_state.chat_session.send_message(
                    types.Part.from_function_response(
                        name=function_call_part.name, response=tool_response))
            
            else:
                # Model provides a text response
                ai_response_text = response.text
                if not ai_response_text:
                    st.markdown("I don't understand, please contact the restaurant for assistance")
                    st.session_state.chat_history.append(
                        types.Content(
                            role="model",
                            parts=[types.Part.from_text(text="I don't understand, please contact the restaurant for assistance")]))
                else:
                    st.markdown(ai_response_text)
                    st.session_state.chat_history.append(
                        types.Content(
                            role="model",
                            parts=[types.Part.from_text(text=ai_response_text)]))
                break  # Exit loop if model returns text

    st.rerun()  # Rerun to update chat history in UI immediately
