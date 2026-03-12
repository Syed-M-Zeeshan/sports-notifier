"""
notifier/whatsapp.py – Sends WhatsApp messages via Twilio sandbox.
"""

import time
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

import config

MAX_WHATSAPP_LENGTH = 1600  # WhatsApp has ~4096 limit but Twilio sandbox is lower


def _get_client() -> Client:
    return Client(config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)


def _split_message(text: str, max_len: int = MAX_WHATSAPP_LENGTH) -> list[str]:
    """Split a long message into chunks, breaking at newlines."""
    if len(text) <= max_len:
        return [text]

    chunks: list[str] = []
    current = ""
    for line in text.split("\n"):
        if len(current) + len(line) + 1 > max_len:
            if current:
                chunks.append(current.rstrip())
            current = line + "\n"
        else:
            current += line + "\n"
    if current.strip():
        chunks.append(current.rstrip())
    return chunks


def send_message(body: str, retries: int = 2) -> bool:
    """
    Send a WhatsApp message. Returns True on success.
    Splits into multiple messages if the body is too long.
    """
    client = _get_client()
    chunks = _split_message(body)
    success = True

    for i, chunk in enumerate(chunks):
        for attempt in range(retries + 1):
            try:
                msg = client.messages.create(
                    from_=config.TWILIO_WHATSAPP_FROM,
                    to=config.YOUR_WHATSAPP_NUMBER,
                    body=chunk,
                )
                print(f"  ✅ WhatsApp message sent (SID: {msg.sid})"
                      + (f" [{i+1}/{len(chunks)}]" if len(chunks) > 1 else ""))
                break
            except TwilioRestException as e:
                if attempt < retries:
                    wait = 2 ** (attempt + 1)
                    print(f"  ⚠  Twilio error (attempt {attempt+1}), retrying in {wait}s: {e}")
                    time.sleep(wait)
                else:
                    print(f"  ❌ Failed to send WhatsApp message after {retries+1} attempts: {e}")
                    success = False

    return success
