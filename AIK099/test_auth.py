import os
import sys
from datetime import datetime

# Add the current directory to sys.path to import tools
sys.path.append(os.getcwd())

from tools.gmail_tool import read_emails
from tools.calendar_tool import list_events

def test_gmail():
    print("\n--- Testing Gmail API ---")
    try:
        # Use .invoke() for LangChain tools
        result = read_emails.invoke({"max_results": 3})
        print("Gmail Result:")
        print(result)
    except Exception as e:
        print(f"Gmail Error: {e}")

def test_calendar():
    print("\n--- Testing Calendar API ---")
    try:
        # Use .invoke() for LangChain tools
        result = list_events.invoke({"days_ahead": 5})
        print("Calendar Result:")
        print(result)
    except Exception as e:
        print(f"Calendar Error: {e}")

if __name__ == "__main__":
    print("🚀 Starting Authentication and Connection Test...")
    print("Note: This will open a browser window for OAuth authentication if tokens are missing.")
    
    test_gmail()
    test_calendar()
    
    print("\n✅ Test complete.")
