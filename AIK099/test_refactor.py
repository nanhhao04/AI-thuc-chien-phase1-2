import os
from dotenv import load_dotenv
from connectors.gmail_connector import GmailConnector
from connectors.calendar_connector import CalendarConnector

load_dotenv()

def test_gmail():
    print("Testing Gmail Connector...")
    try:
        connector = GmailConnector()
        service = connector.get_service()
        results = service.users().labels().list(userId='me').execute()
        labels = results.get('labels', [])
        print(f"Successfully connected to Gmail! Found {len(labels)} labels.")
        return True
    except Exception as e:
        print(f"Gmail connection failed: {e}")
        return False

def test_calendar():
    print("\nTesting Calendar Connector...")
    try:
        connector = CalendarConnector()
        service = connector.get_service()
        calendar_list = service.calendarList().list().execute()
        calendars = calendar_list.get('items', [])
        print(f"Successfully connected to Calendar! Found {len(calendars)} calendars.")
        return True
    except Exception as e:
        print(f"Calendar connection failed: {e}")
        return False

if __name__ == "__main__":
    g_res = test_gmail()
    c_res = test_calendar()
    
    if g_res and c_res:
        print("\nAll tests passed! ✅")
    else:
        print("\nSome tests failed. ❌")
