#!/usr/bin/env python3
"""Connect the weekly Google updates check to your Business Profile (run once on your computer).

Usage: python3 automation/connect_google.py ~/Downloads/client_secret_XXXX.json

It opens Google sign-in in your browser, finds your business profile and saves four
secrets (GBP_CLIENT_ID, GBP_CLIENT_SECRET, GBP_REFRESH_TOKEN, GBP_LOCATION) to the
GitHub repository with the GitHub CLI. The secret values are never printed.
"""
import argparse
import base64
import hashlib
import http.server
import json
import secrets
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

SCOPE = "https://www.googleapis.com/auth/business.manage"
AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
ACCOUNTS = "https://mybusinessaccountmanagement.googleapis.com/v1/accounts"
LOCATIONS = "https://mybusinessbusinessinformation.googleapis.com/v1/{}/locations"
POSTS = "https://mybusiness.googleapis.com/v4/{}/localPosts?pageSize=1"


def call(url, token=None, form=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    data = urllib.parse.urlencode(form).encode() if form else None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=60) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as error:
        detail = error.read().decode(errors="replace")[:400]
        sys.exit(f"Google returned {error.code} for {url.split('?')[0]}:\n{detail}\n"
                 "If this mentions quota 0 or a disabled API, Business Profile API access is not approved or enabled yet.")


def sign_in(client):
    verifier = secrets.token_urlsafe(64)
    state = secrets.token_urlsafe(16)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    received = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            query = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if "code" not in query and "error" not in query:
                self.send_response(404)
                self.end_headers()
                return
            received.update({key: values[0] for key, values in query.items()})
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("<h1>Done. You can close this tab and return to the terminal.</h1>".encode())

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    redirect = f"http://127.0.0.1:{server.server_port}"
    url = AUTH_URL + "?" + urllib.parse.urlencode({
        "client_id": client["client_id"], "redirect_uri": redirect, "response_type": "code", "scope": SCOPE,
        "access_type": "offline", "prompt": "consent", "state": state,
        "code_challenge": challenge, "code_challenge_method": "S256",
    })
    print("Opening Google sign-in. Sign in with the Google account that manages the business profile.")
    print(f"If the browser does not open, visit:\n{url}\n")
    webbrowser.open(url)
    while not received:
        server.handle_request()
    server.server_close()
    if received.get("state") != state or "code" not in received:
        sys.exit(f"Sign-in was not completed: {received.get('error', 'unexpected response')}")
    tokens = call(TOKEN_URL, form={
        "client_id": client["client_id"], "client_secret": client["client_secret"], "code": received["code"],
        "code_verifier": verifier, "grant_type": "authorization_code", "redirect_uri": redirect,
    })
    if "refresh_token" not in tokens:
        sys.exit("Google did not return a long-lived sign-in. Remove this app's access at "
                 "https://myaccount.google.com/permissions and run this again.")
    return tokens["access_token"], tokens["refresh_token"]


def pick_location(token):
    found = []
    for account in call(ACCOUNTS, token).get("accounts", []):
        page = None
        while True:
            query = {"readMask": "name,title", "pageSize": 100, **({"pageToken": page} if page else {})}
            data = call(LOCATIONS.format(account["name"]) + "?" + urllib.parse.urlencode(query), token)
            found += [(f"{account['name']}/{loc['name']}", loc.get("title", "")) for loc in data.get("locations", [])]
            page = data.get("nextPageToken")
            if not page:
                break
    if not found:
        sys.exit("No business profiles were found for this Google account.")
    if len(found) == 1:
        return found[0]
    for number, (_, title) in enumerate(found, 1):
        print(f"{number}. {title}")
    choice = input("Which business profile has the project updates? Enter its number: ").strip()
    if not choice.isdigit() or not 1 <= int(choice) <= len(found):
        sys.exit("No profile chosen.")
    return found[int(choice) - 1]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("client_file", type=Path, help="OAuth client JSON downloaded from Google Cloud (Desktop app).")
    parser.add_argument("--repo", default="tornadoravi/ColorSign", help="GitHub repository that runs the weekly check.")
    args = parser.parse_args()
    data = json.loads(args.client_file.expanduser().read_text())
    client = data.get("installed")
    if not client:
        sys.exit("This file is not a Desktop app OAuth client. In Google Cloud, create an OAuth client of type 'Desktop app'.")
    token, refresh = sign_in(client)
    location, title = pick_location(token)
    call(POSTS.format(location), token)
    print(f"Connected to: {title}")
    values = {"GBP_CLIENT_ID": client["client_id"], "GBP_CLIENT_SECRET": client["client_secret"],
              "GBP_REFRESH_TOKEN": refresh, "GBP_LOCATION": location}
    for name, value in values.items():
        result = subprocess.run(["gh", "secret", "set", name, "--repo", args.repo], input=value, text=True,
                                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        if result.returncode:
            sys.exit(f"Could not save {name} to {args.repo}: {result.stderr.strip()}\n"
                     "Sign in with 'gh auth login' as the repository owner and run this again.")
    print(f"Saved the Google connection to {args.repo}. Test it from GitHub: Actions → Weekly Google updates → Run workflow.")


if __name__ == "__main__":
    main()
