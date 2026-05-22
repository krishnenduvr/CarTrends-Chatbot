import json
import base64
import os
import random
import re
import urllib.request
from difflib import SequenceMatcher


def get_secret(name, default=""):
    value = os.getenv(name)
    if value:
        return value

    try:
        import streamlit as st
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        pass

    try:
        import api
        return getattr(api, name, default)
    except Exception:
        return default


API_KEY = get_secret("OLLAMA_API_KEY") or get_secret("API_KEY")
MODEL = get_secret("OLLAMA_MODEL", "gpt-oss:120b")
VISION_MODEL = get_secret("OLLAMA_VISION_MODEL", "qwen3-vl:235b")
OLLAMA_BASE_URL = get_secret("OLLAMA_BASE_URL", "https://ollama.com")


def load_intents(path="intents.json"):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)["intents"]


INTENTS = load_intents()


def similarity(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def contains_pattern(message, pattern):
    pattern = pattern.strip().lower()
    message = message.lower()
    if not pattern:
        return False
    if len(pattern) <= 3:
        return re.search(r"\b" + re.escape(pattern) + r"\b", message) is not None
    return pattern in message


def intent_reply(message):
    best_score = 0
    best_intent = None

    for intent in INTENTS:
        for pattern in intent["patterns"]:
            score = similarity(message, pattern)
            if contains_pattern(message, pattern):
                score = max(score, 0.9)
            if score > best_score:
                best_score = score
                best_intent = intent

    if best_intent and best_score >= 0.55 and best_intent["tag"] != "fallback":
        return random.choice(best_intent["responses"])
    return None


def ai_reply(message, image_bytes=None):
    if not API_KEY:
        return "I could not find this in my intents. Please add OLLAMA_API_KEY in Streamlit Secrets so I can answer unknown questions."

    user_message = {"role": "user", "content": message}
    if image_bytes:
        user_message["images"] = [base64.b64encode(image_bytes).decode("utf-8")]

    data = json.dumps({
        "model": VISION_MODEL if image_bytes else MODEL,
        "messages": [
            {
                "role": "system",
                "content": "You are CarTrends WhatsApp sales assistant. If an image is provided, read it like OCR/image order recognition. Extract car part names, part numbers, quantities, brand/model clues, and ask for missing vehicle details. Reply briefly."
            },
            user_message
        ],
        "stream": False
    }).encode("utf-8")

    request = urllib.request.Request(
        f"{OLLAMA_BASE_URL.rstrip('/')}/api/chat",
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result["message"]["content"].strip()
    except Exception as error:
        if image_bytes:
            return (
                "I received the image, but the current vision model could not read it from the API. "
                "Please type the visible part number, product name, or upload a clearer bill/photo. "
                "I can still create the enquiry with vehicle model, year, quantity and delivery pincode."
            )
        return "Sorry, I could not connect to the AI service right now. Please try again later."


def chatbot_response(message, image_bytes=None):
    if image_bytes:
        prompt = message or "Read this image and identify the car parts/order details for quotation or order creation."
        return ai_reply(prompt, image_bytes=image_bytes)
    return intent_reply(message) or ai_reply(message)


if __name__ == "__main__":
    print("CarTrends chatbot ready. Type 'quit' to stop.")
    while True:
        user_message = input("You: ")
        if user_message.lower() in ["quit", "exit", "bye"]:
            break
        print("Bot:", chatbot_response(user_message))
