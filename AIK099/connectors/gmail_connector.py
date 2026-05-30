import os
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

class GmailConnector:
    """
    Hỗ trợ kết nối Gmail API sử dụng các key từ biến môi trường (.env).
    """
    def __init__(self):
        self.client_id = os.getenv("GOOGLE_CLIENT_ID")
        self.client_secret = os.getenv("GOOGLE_CLIENT_SECRET")
        self.refresh_token = os.getenv("GOOGLE_GMAIL_REFRESH_TOKEN")
        self.scopes = [
            "https://www.googleapis.com/auth/gmail.readonly",
            "https://www.googleapis.com/auth/gmail.send",
            "https://www.googleapis.com/auth/gmail.modify",
        ]

    def get_service(self):
        """
        Khởi tạo và trả về Gmail service.
        Sử dụng refresh_token để tự động lấy access_token mới nếu cần.
        """
        if not all([self.client_id, self.client_secret, self.refresh_token]):
            raise ValueError("Thiếu các thông tin cấu hình Google Gmail trong file .env")

        creds = Credentials(
            token=None,  # Sẽ được lấy tự động khi refresh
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
        
        return build("gmail", "v1", credentials=creds)
