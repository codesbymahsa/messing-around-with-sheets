import os
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
SPREADSHEET_ID = os.getenv("SPREADSHEET_ID")
SHEET_NAME = os.getenv("SHEET_NAME")
from langchain.chat_models import init_chat_model

def fetch_all_and_new_rows():
    """Fetch spreadsheet data"""
    sheets_service = build('sheets', 'v4', developerKey=GOOGLE_API_KEY)
    all_rows = sheets_service.spreadsheets().values().get(spreadsheetId=SPREADSHEET_ID, range=SHEET_NAME).execute()['values']
    with open("last_row.txt", "r") as row_count_file:
        saved_row_count = row_count_file.read().strip()
        previous_row_count = int(saved_row_count) if saved_row_count else 0

    new_rows = all_rows[previous_row_count:]
    return all_rows, new_rows


all_rows, new_rows = fetch_all_and_new_rows()
current_row_count = len(all_rows)
with open("last_row.txt", "w") as row_count_file:
    row_count_file.write(str(current_row_count))

print("All rows: " + str(all_rows))
print("New rows: " + str(new_rows))