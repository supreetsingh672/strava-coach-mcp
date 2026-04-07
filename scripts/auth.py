"""
One-time Strava OAuth setup.
Run this once: python scripts/auth.py
It will open your browser, ask you to authorize, then save tokens locally.
"""
import os
import json
import time
import webbrowser
import requests
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("STRAVA_CLIENT_ID")
CLIENT_SECRET = os.getenv("STRAVA_CLIENT_SECRET")
REDIRECT_URI = "http://localhost:8765/callback"
TOKEN_FILE = os.path.expanduser("~/.strava_coach_tokens.json")

auth_code = None


class CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global auth_code
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)

        if "code" in params:
            auth_code = params["code"][0]
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(b"""
                <html><body style="font-family:sans-serif;text-align:center;padding:60px">
                <h2>Authorization successful!</h2>
                <p>You can close this tab and return to the terminal.</p>
                </body></html>
            """)
        else:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Authorization failed.")

    def log_message(self, format, *args):
        pass  # suppress server logs


def main():
    if not CLIENT_ID or not CLIENT_SECRET:
        print("ERROR: STRAVA_CLIENT_ID and STRAVA_CLIENT_SECRET must be set in your .env file.")
        print("Copy .env.example to .env and fill in your credentials.")
        return

    auth_url = (
        f"https://www.strava.com/oauth/authorize"
        f"?client_id={CLIENT_ID}"
        f"&response_type=code"
        f"&redirect_uri={REDIRECT_URI}"
        f"&approval_prompt=force"
        f"&scope=activity:read_all"
    )

    print("\n Strava Coach MCP — One-time Setup")
    print("=" * 40)
    print("Opening your browser for Strava authorization...")
    print(f"\nIf browser doesn't open, visit:\n{auth_url}\n")

    webbrowser.open(auth_url)

    server = HTTPServer(("localhost", 8765), CallbackHandler)
    server.handle_request()

    if not auth_code:
        print("ERROR: Did not receive authorization code.")
        return

    print("Exchanging code for tokens...")
    resp = requests.post("https://www.strava.com/api/v3/oauth/token", data={
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "code": auth_code,
        "grant_type": "authorization_code",
    })
    resp.raise_for_status()
    tokens = resp.json()

    with open(TOKEN_FILE, "w") as f:
        json.dump(tokens, f, indent=2)

    athlete = tokens.get("athlete", {})
    name = f"{athlete.get('firstname', '')} {athlete.get('lastname', '')}".strip()
    print(f"\n Success! Authenticated as: {name}")
    print(f"Tokens saved to: {TOKEN_FILE}")
    print("\nNext step: add strava-coach to your Claude Desktop config (see README).")


if __name__ == "__main__":
    main()
