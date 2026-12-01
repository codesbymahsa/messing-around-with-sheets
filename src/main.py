import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from langchain.chat_models import init_chat_model
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
SPREADSHEET_ID = os.getenv("SPREADSHEET_ID")
SHEET_NAME = os.getenv("SHEET_NAME")
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL")
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587


def get_spreadsheet_data():
    """Fetch spreadsheet data"""
    sheets_service = build('sheets', 'v4', developerKey=GOOGLE_API_KEY)
    all_rows = sheets_service.spreadsheets().values().get(spreadsheetId=SPREADSHEET_ID, range=SHEET_NAME).execute()['values']
    with open("last_row.txt", "r") as row_count_file:
        saved_row_count = row_count_file.read().strip()
        previous_row_count = int(saved_row_count) if saved_row_count else 0

    new_rows = all_rows[previous_row_count:]
    headers = all_rows[0]
    return all_rows, new_rows, headers

def summarize_with_ai(text):
    system_prompt = """
    You are a helpful assistant that summarizes spreadsheet data.
    You will receive new rows that were added to a Google Sheet.
    Please provide a clear, concise summary of this data.
    """
    model = init_chat_model("gemini-3.5-flash", model_provider="google_genai", api_key=GEMINI_API_KEY)
    message = [{"role": "system", "content": system_prompt},
               {"role": "user", "content": f"Here are the new rows from the spreadsheet \n {text}"}]
    response = model.invoke(message).text
    return response

def send_email(subject, body):
    """Send email with the summary."""
    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECIPIENT_EMAIL
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()
    server.login(SENDER_EMAIL, SENDER_PASSWORD)
    server.send_message(msg)
    server.quit()
    print(f"Email sent successfully to {RECIPIENT_EMAIL}")

all_rows, new_rows, headers = get_spreadsheet_data()

message = f"Headers: {headers} \n New Rows: {new_rows}"

current_row_count = len(all_rows)
with open("last_row.txt", "w") as row_count_file:
    row_count_file.write(str(current_row_count))

summary = summarize_with_ai(message)
body = f"Here is today's summary \n\n {summary} \n\n Thanks!"
send_email("Daily Spreadsheet Summary", body)
