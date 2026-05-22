import html
import os
import sys
from datetime import datetime
from string import Template


PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path = [p for p in sys.path if os.path.abspath(p or os.getcwd()) != PROJECT_DIR]
import streamlit as st
sys.path.insert(0, PROJECT_DIR)

from chatbot import chatbot_response


st.set_page_config(page_title="CarTrends WhatsApp Agent", page_icon="CT", layout="centered")

if "uploader_version" not in st.session_state:
    st.session_state.uploader_version = 0
if "message_text" not in st.session_state:
    st.session_state.message_text = ""
if "send_requested" not in st.session_state:
    st.session_state.send_requested = False

theme = {
    "app_background": (
        "linear-gradient(135deg, rgba(13, 115, 104, .94), rgba(29, 43, 83, .94)),"
        "radial-gradient(circle at 20% 20%, rgba(37, 211, 102, .22) 0 8%, transparent 9%),"
        "radial-gradient(circle at 80% 30%, rgba(255, 255, 255, .16) 0 7%, transparent 8%)"
    ),
    "text": "#17211f",
    "user_bubble": "#d8f6df",
    "bot_bubble": "#fff8e7",
    "note": "#47615a",
    "send_background": "#25d366",
    "send_text": "#063b31",
    "refresh_background": "#f7c948",
    "refresh_text": "#17211f",
}

st.markdown(Template("""
<style>
    .stApp {
        background: $app_background;
    }
    .block-container {
        max-width: 760px;
        padding-top: 0;
        padding-bottom: 8px;
    }
    div[data-testid="stAppViewContainer"] > .main {
        padding-top: 0;
    }
    div[data-testid="stVerticalBlock"] {
        gap: 0;
    }
    .wa-shell {
        overflow: hidden;
        border-radius: 0;
        border: 0;
        background: transparent;
        box-shadow: none;
    }
    .app-title {
        margin: 16px 0 8px;
        color: #f7c948;
        font-size: 28px;
        font-weight: 900;
        letter-spacing: 0;
        text-align: center;
        text-shadow: 0 2px 12px rgba(0, 0, 0, .22);
    }
    .wa-chat {
        min-height: 0;
        padding: 10px 14px 8px;
        background: transparent;
    }
    .msg-row {
        display: flex;
        margin: 7px 0;
    }
    .msg-row.user {
        justify-content: flex-end;
    }
    .msg-row.bot {
        justify-content: flex-start;
    }
    .bubble {
        max-width: 78%;
        padding: 9px 11px 7px;
        border-radius: 8px;
        color: $text;
        font-size: 15px;
        line-height: 1.4;
        box-shadow: 0 1px 1px rgba(17, 27, 33, .13);
        overflow-wrap: anywhere;
    }
    .user .bubble {
        background: $user_bubble;
        border-top-right-radius: 2px;
    }
    .bot .bubble {
        background: $bot_bubble;
        border-top-left-radius: 2px;
    }
    .bot .bubble.welcome {
        background: #f7c948;
        color: #10201c;
        font-weight: 800;
        box-shadow: 0 8px 24px rgba(0, 0, 0, .16);
    }
    .file-note {
        display: block;
        margin-bottom: 6px;
        padding: 5px 8px;
        border-radius: 999px;
        background: rgba(7, 94, 84, .12);
        color: #075e54;
        font-size: 12px;
        font-weight: 700;
    }
    .selected-file {
        margin: 6px 0 0 4px;
        color: #eef6f2;
        font-size: 12px;
        font-weight: 700;
    }
    .time {
        display: block;
        margin-top: 3px;
        color: #667781;
        font-size: 10px;
        text-align: right;
    }
    div[data-testid="stFileUploader"] {
        width: 50px;
        height: 46px;
        overflow: hidden;
    }
    div[data-testid="stFileUploader"] label {
        display: none;
    }
    div[data-testid="stFileUploader"] section {
        width: 50px;
        height: 46px;
        min-height: 46px;
        padding: 0;
        border: 0;
        background: transparent;
        overflow: visible;
    }
    div[data-testid="stFileUploader"] button {
        width: 50px;
        height: 46px;
        min-height: 46px;
        padding: 0;
        border-radius: 999px;
        border: 0;
        background: #eef6f2 !important;
        color: #0b554b !important;
        font-size: 0;
        font-weight: 900;
    }
    div[data-testid="stFileUploader"] small,
    div[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzoneInstructions"] {
        display: none;
    }
    div[data-testid="stFileUploader"] button:before {
        content: "📷";
        font-size: 20px;
        line-height: 1;
    }
    div[data-testid="stButton"] button {
        width: 100%;
        min-height: 46px;
        border-radius: 999px;
        border: 0;
        background: $refresh_background;
        color: $refresh_text;
        font-weight: 800;
    }
    div[data-testid="stButton"] button p {
        font-weight: 800;
    }
    .composer-space {
        height: 26px;
    }
    div[data-testid="stHorizontalBlock"]:last-of-type div[data-testid="column"]:nth-of-type(3) button {
        width: 100%;
        background: $send_background !important;
        color: $send_text !important;
    }
    div[data-testid="stHorizontalBlock"]:last-of-type div[data-testid="column"]:nth-of-type(4) button {
        width: 100%;
        border: 1px solid rgba(247, 201, 72, .75);
        background: #fff8e1 !important;
        color: #5c4500 !important;
    }
    #MainMenu, footer, header {
        visibility: hidden;
    }
</style>
""").substitute(
    app_background=theme["app_background"],
    text=theme["text"],
    user_bubble=theme["user_bubble"],
    bot_bubble=theme["bot_bubble"],
    note=theme["note"],
    refresh_background=theme["refresh_background"],
    refresh_text=theme["refresh_text"],
    send_background=theme["send_background"],
    send_text=theme["send_text"],
), unsafe_allow_html=True)


WELCOME_MESSAGE = "Hello! Welcome to CarTrends."


def welcome_messages():
    return [
        {
            "role": "bot",
            "text": WELCOME_MESSAGE,
            "time": datetime.now().strftime("%I:%M %p")
        }
    ]


if "messages" not in st.session_state:
    st.session_state.messages = welcome_messages()
elif (
    st.session_state.messages
    and st.session_state.messages[0].get("role") == "bot"
    and st.session_state.messages[0].get("text") != WELCOME_MESSAGE
):
    st.session_state.messages[0]["text"] = WELCOME_MESSAGE


def add_message(role, text):
    st.session_state.messages.append({
        "role": role,
        "text": text,
        "time": datetime.now().strftime("%I:%M %p")
    })


def reset_chat():
    st.session_state.messages = welcome_messages()
    st.session_state.message_text = ""
    st.session_state.send_requested = False
    st.session_state.uploader_version += 1


def rerun_app():
    if hasattr(st, "rerun"):
        st.rerun()
    st.experimental_rerun()


def request_send():
    st.session_state.send_requested = True


def process_message(uploaded_file):
    user_text = st.session_state.get("message_text", "").strip()
    if not user_text and not uploaded_file:
        st.session_state.send_requested = False
        return

    is_image = uploaded_file and uploaded_file.type.startswith("image/")
    image_bytes = uploaded_file.getvalue() if is_image else None
    display_text = user_text or "Please check this image."
    if uploaded_file and not user_text:
        display_text = "Please check this file." if not is_image else display_text
    user_message = {
        "role": "user",
        "text": display_text,
        "time": datetime.now().strftime("%I:%M %p")
    }
    if uploaded_file:
        user_message["file_name"] = uploaded_file.name
    st.session_state.messages.append(user_message)

    with st.spinner("CarTrends agent is typing..."):
        if uploaded_file and not is_image:
            add_message(
                "bot",
                "I received the file. Please type the part number, product name, or details you want me to check from it."
            )
        else:
            add_message("bot", chatbot_response(display_text, image_bytes=image_bytes))

    st.session_state.message_text = ""
    st.session_state.send_requested = False
    st.session_state.uploader_version += 1
    rerun_app()


def build_chat_html():
    rows = []
    for index, message in enumerate(st.session_state.messages):
        role = "user" if message["role"] == "user" else "bot"
        text = html.escape(message["text"]).replace("\n", "<br>")
        time = html.escape(message["time"])
        file_name = message.get("file_name")
        file_note = ""
        if file_name:
            file_note = f'<span class="file-note">Image uploaded: {html.escape(file_name)}</span>'
        bubble_class = "bubble"
        if index == 0 and role == "bot":
            bubble_class += " welcome"
        rows.append(
            f'<div class="msg-row {role}"><div class="{bubble_class}">{file_note}{text}<span class="time">{time}</span></div></div>'
        )
    return '<div class="wa-shell"><div class="wa-chat">' + "".join(rows) + "</div></div>"


file_key = f"uploaded_file_{st.session_state.uploader_version}"
if st.session_state.send_requested:
    process_message(st.session_state.get(file_key))

st.markdown('<h1 class="app-title">CarTrends Chatbot</h1>', unsafe_allow_html=True)
st.markdown(build_chat_html(), unsafe_allow_html=True)

st.markdown('<div class="composer-space"></div>', unsafe_allow_html=True)
col1, col2, col3, col4 = st.columns([.8, 5, 1, 1.15])
with col1:
    uploaded_file = st.file_uploader(
        "Attach image",
        type=["png", "jpg", "jpeg", "webp"],
        label_visibility="collapsed",
        key=file_key
    )
with col2:
    st.text_input(
        "Message",
        placeholder="Type a message",
        label_visibility="collapsed",
        key="message_text",
        on_change=request_send
    )
with col3:
    st.button("Send", on_click=request_send)
with col4:
    st.button("Refresh", on_click=reset_chat)

if uploaded_file:
    safe_name = html.escape(uploaded_file.name)
    st.markdown(f'<div class="selected-file">Image selected: {safe_name}</div>', unsafe_allow_html=True)
