"""Google Takvim'e anında bildirim veren etkinlik ekler (OAuth yenileme anahtarı ile)."""
from __future__ import annotations

import datetime as dt
import os

import requests

TOKEN_URL = "https://oauth2.googleapis.com/token"


def _access_token() -> str:
    r = requests.post(TOKEN_URL, data={
        "client_id": os.environ["GOOGLE_CLIENT_ID"],
        "client_secret": os.environ["GOOGLE_CLIENT_SECRET"],
        "refresh_token": os.environ["GOOGLE_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }, timeout=20)
    r.raise_for_status()
    return r.json()["access_token"]


def create_alert(summary: str, description: str) -> dict:
    """Şimdiden 2 dk sonra başlayan, 1 dk önce telefona bildirim gönderen etkinlik."""
    calendar_id = os.environ.get("GOOGLE_CALENDAR_ID") or "primary"
    start = dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=2)
    end = start + dt.timedelta(minutes=30)
    body = {
        "summary": summary,
        "description": description,
        "start": {"dateTime": start.isoformat(), "timeZone": "Europe/Istanbul"},
        "end": {"dateTime": end.isoformat(), "timeZone": "Europe/Istanbul"},
        "reminders": {"useDefault": False, "overrides": [
            {"method": "popup", "minutes": 1},
            {"method": "popup", "minutes": 0},
        ]},
        "colorId": "11",  # kırmızı
    }
    r = requests.post(
        f"https://www.googleapis.com/calendar/v3/calendars/{requests.utils.quote(calendar_id)}/events",
        headers={"Authorization": f"Bearer {_access_token()}"}, json=body, timeout=20)
    r.raise_for_status()
    return r.json()
