import os
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

class CalendarConnector:
    """
    Hỗ trợ kết nối Google Calendar API sử dụng các key từ biến môi trường (.env).
    """
    def __init__(self):
        self.client_id = os.getenv("GOOGLE_CLIENT_ID")
        self.client_secret = os.getenv("GOOGLE_CLIENT_SECRET")
        self.refresh_token = os.getenv("GOOGLE_CALENDAR_REFRESH_TOKEN")
        self.scopes = ["https://www.googleapis.com/auth/calendar"]

    def get_service(self):
        """
        Khởi tạo và trả về Google Calendar service.
        Sử dụng refresh_token để tự động lấy access_token mới nếu cần.
        """
        if not all([self.client_id, self.client_secret, self.refresh_token]):
            raise ValueError("Thiếu các thông tin cấu hình Google Calendar trong file .env")

        creds = Credentials(
            token=None,
            refresh_token=self.refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=self.client_id,
            client_secret=self.client_secret,
            scopes=self.scopes
        )

        # Kiểm tra và làm mới token nếu cần
        if not creds.valid:
            if creds.expired and creds.refresh_token:
                creds.refresh(Request())
        
        return build("calendar", "v3", credentials=creds)
