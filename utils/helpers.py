from datetime import datetime


def current_timestamp():

    return datetime.utcnow()


def normalize_airport(code: str):

    if not code:
        return ""

    return code.upper().strip()