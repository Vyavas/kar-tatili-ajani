"""Google Takvim için yenileme anahtarı (refresh token) alır. Kendi bilgisayarınızda çalıştırın:

    pip install google-auth-oauthlib
    python tools/get_refresh_token.py client_secret.json

Tarayıcı açılır, takvimin sahibi Google hesabıyla giriş yapıp izin verin.
"""
import json
import sys

from google_auth_oauthlib.flow import InstalledAppFlow

flow = InstalledAppFlow.from_client_secrets_file(
    sys.argv[1] if len(sys.argv) > 1 else "client_secret.json",
    scopes=["https://www.googleapis.com/auth/calendar.events"])
creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
print("\nGitHub secret değerleri:\n")
print("GOOGLE_CLIENT_ID     =", creds.client_id)
print("GOOGLE_CLIENT_SECRET =", creds.client_secret)
print("GOOGLE_REFRESH_TOKEN =", creds.refresh_token)
