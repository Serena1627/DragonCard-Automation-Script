import os
import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ["https://www.googleapis.com/auth/calendar"]


def addShiftsToCalendar(shifts):
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    try:
        service = build("calendar", "v3", credentials=creds)

        for shift in shifts:
            event_body = {
                "summary": "DragonCard Office Shift",
                "location": shift.location,
                "start": {
                    "dateTime": shift.start,
                    "timeZone": "America/New_York",
                },
                "end": {
                    "dateTime": shift.end,
                    "timeZone": "America/New_York",
                },
                "reminders": {
                    "useDefault": True,
                },
            }

            service.events().insert(
                calendarId="32881fb4d42ca9e817567d2d4855dcc5c387c4423f4775c236c5d6444103e758@group.calendar.google.com",
                body=event_body
            ).execute()

        return 0

    except HttpError as error:
        print(f"Google Calendar API error: {error}")
        return -1
