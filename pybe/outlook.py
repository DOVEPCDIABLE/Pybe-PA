"""Optional read-only Microsoft Graph connector. Tokens live in memory only."""
import datetime
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from .core import request_json


class Outlook:
    def __init__(self):
        self.pending = None
        self.token = None
        self.expires = 0

    def form(self, endpoint, data):
        req = urllib.request.Request("https://login.microsoftonline.com/common/oauth2/v2.0/" + endpoint,
                                     data=urllib.parse.urlencode(data).encode())
        try:
            with urllib.request.urlopen(req, timeout=25) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            result = json.loads(error.read())
            code = result.get("error", "sign_in_failed")
            if code in {"authorization_pending", "slow_down"}:
                return {"status": code}
            raise ValueError("Microsoft sign-in failed: " + code) from None

    def begin(self, client_id):
        client_id = str(uuid.UUID(client_id))
        result = self.form("devicecode", {"client_id": client_id,
                           "scope": "https://graph.microsoft.com/Mail.Read https://graph.microsoft.com/Calendars.Read"})
        self.pending = {"client_id": client_id, "device_code": result["device_code"],
                        "expires": time.time() + result["expires_in"], "next": time.time() + result.get("interval", 5),
                        "interval": result.get("interval", 5)}
        return {key: result[key] for key in ("user_code", "verification_uri", "message", "expires_in", "interval") if key in result}

    def poll(self):
        if not self.pending or time.time() >= self.pending["expires"]:
            self.pending = None
            raise ValueError("Sign-in expired. Start again.")
        if time.time() < self.pending["next"]:
            return {"status": "authorization_pending", "interval": self.pending["interval"]}
        result = self.form("token", {"grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                                   "client_id": self.pending["client_id"], "device_code": self.pending["device_code"]})
        if result.get("status"):
            if result["status"] == "slow_down":
                self.pending["interval"] += 5
            self.pending["next"] = time.time() + self.pending["interval"]
            return {"status": result["status"], "interval": self.pending["interval"]}
        self.token = result["access_token"]
        self.expires = time.time() + result["expires_in"]
        self.pending = None
        return {"status": "connected"}

    def sync(self, assistant):
        if not self.token or time.time() >= self.expires:
            self.token = None
            raise ValueError("Connect Outlook first (or reconnect after token expiry).")
        start = datetime.datetime.now(datetime.timezone.utc)
        query = urllib.parse.urlencode({"startDateTime": start.isoformat(), "endDateTime": (start + datetime.timedelta(days=7)).isoformat(),
                                        "$top": "50", "$select": "id,subject,start,end,location"})
        headers = {"Authorization": "Bearer " + self.token}
        events = request_json("https://graph.microsoft.com/v1.0/me/calendarView?" + query, headers=headers, timeout=30)["value"]
        messages = request_json("https://graph.microsoft.com/v1.0/me/mailFolders/inbox/messages?$top=20&$select=id,subject,from,receivedDateTime,bodyPreview", headers=headers, timeout=30)["value"]
        for kind, items in (("event", events), ("mail", messages)):
            for item in items:
                assistant.import_text("Outlook " + kind + ": " + (item.get("subject") or "Untitled"), json.dumps(item, ensure_ascii=False), "outlook:" + kind + ":" + item["id"])
        return {"events": len(events), "messages": len(messages), "note": "Imported up to 50 events for the next 7 days and 20 inbox previews. Older imports remain until deleted."}
