import os, shutil, datetime
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

# --- CONFIG ---
DB_PATH        = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db.sqlite3")
BACKUP_DIR     = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups")
CREDENTIALS    = os.path.join(os.path.dirname(os.path.abspath(__file__)), "credentials.json")
TOKEN_FILE     = os.path.join(os.path.dirname(os.path.abspath(__file__)), "token.json")
DRIVE_FOLDER   = "school_db_backups"  # folder name in your Google Drive
SCOPES         = ["https://www.googleapis.com/auth/drive.file"]
KEEP_LAST_DAYS = 30  # auto-delete backups older than this
# --------------

def authenticate():
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())
    return creds

def get_or_create_folder(service, folder_name):
    results = service.files().list(
        q=f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false",
        fields="files(id)"
    ).execute()
    files = results.get("files", [])
    if files:
        return files[0]["id"]
    folder = service.files().create(body={
        "name": folder_name,
        "mimeType": "application/vnd.google-apps.folder"
    }, fields="id").execute()
    return folder["id"]

def delete_old_backups(service, folder_id, keep_days):
    cutoff = datetime.datetime.utcnow() - datetime.timedelta(days=keep_days)
    cutoff_str = cutoff.strftime("%Y-%m-%dT%H:%M:%SZ")
    results = service.files().list(
        q=f"'{folder_id}' in parents and createdTime < '{cutoff_str}' and trashed=false",
        fields="files(id, name)"
    ).execute()
    for f in results.get("files", []):
        service.files().delete(fileId=f["id"]).execute()
        print(f"Deleted old backup: {f['name']}")

def main():
    if not os.path.exists(DB_PATH):
        print("❌ Database file not found. Run migrations first.")
        return

    os.makedirs(BACKUP_DIR, exist_ok=True)
    date = datetime.date.today().strftime("%Y-%m-%d")
    backup_path = os.path.join(BACKUP_DIR, f"db_{date}.sqlite3")
    shutil.copy2(DB_PATH, backup_path)
    print(f"📦 Local backup created: {backup_path}")

    creds = authenticate()
    service = build("drive", "v3", credentials=creds)

    folder_id = get_or_create_folder(service, DRIVE_FOLDER)
    delete_old_backups(service, folder_id, KEEP_LAST_DAYS)

    media = MediaFileUpload(backup_path, mimetype="application/octet-stream")
    uploaded = service.files().create(
        body={"name": f"db_{date}.sqlite3", "parents": [folder_id]},
        media_body=media,
        fields="id, name"
    ).execute()

    print(f"✅ Google Drive backup uploaded: {uploaded['name']} (id: {uploaded['id']})")

if __name__ == "__main__":
    main()