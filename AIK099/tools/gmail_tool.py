"""
==============================================================================
Gmail Tool - Bộ công cụ quản lý Gmail cho Sinh viên
==============================================================================
Yêu cầu:
    pip install google-api-python-client google-auth-oauthlib

Cách hoạt động (OAuth2):
    - Lần đầu chạy: mở trình duyệt để xác thực tài khoản Google
    - Token được lưu ở: credentials/gmail_token.json
    - Lần sau: tự động dùng lại token, không cần đăng nhập lại
==============================================================================
"""

import os
import base64
import re
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from langchain_core.tools import tool
from connectors.gmail_connector import GmailConnector

# ── Nhập thư viện Google API (tự động bỏ qua nếu chưa cài) ──
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    GMAIL_AVAILABLE = True
except ImportError:
    GMAIL_AVAILABLE = False

# ── Phạm vi quyền truy cập cần xin từ Google ──
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",   # Đọc email
    "https://www.googleapis.com/auth/gmail.send",        # Gửi email
    "https://www.googleapis.com/auth/gmail.modify",      # Sửa nhãn, đánh dấu đã đọc
]

# Xóa phần khai báo đường dẫn file cũ vì đã dùng .env


# ==============================================================================
# HÀM KHỞI TẠO KẾT NỐI
# ==============================================================================

def get_gmail_service():
    """
    Khởi tạo Gmail API service bằng GmailConnector (lấy config từ .env).
    """
    connector = GmailConnector()
    return connector.get_service()


def _get_header(headers: list, name: str) -> str:
    """
    Helper: Lấy giá trị của một header cụ thể từ email.
    
    Args:
        headers: Danh sách header của email (dạng list[dict])
        name: Tên header cần lấy (ví dụ: "From", "Subject", "Date")
    
    Returns:
        Giá trị của header, hoặc "?" nếu không tìm thấy
    """
    for h in headers:
        if h.get("name", "").lower() == name.lower():
            return h.get("value", "?")
    return "?"


# ==============================================================================
# TOOL 1: ĐỌC EMAIL CHƯA ĐỌC
# ==============================================================================

@tool
def read_emails(max_results: int = 5) -> str:
    """
    Đọc các email chưa đọc mới nhất từ Gmail.
    
    Args:
        max_results: Số lượng email tối đa cần đọc (mặc định: 5, tối đa: 20)
    
    Returns:
        Danh sách email với người gửi, tiêu đề và trích đoạn nội dung
    """
    try:
        service = get_gmail_service()

        # Truy vấn danh sách ID email chưa đọc
        results = service.users().messages().list(
            userId="me",
            q="is:unread",          # Chỉ lấy email chưa đọc
            maxResults=max_results
        ).execute()

        messages = results.get("messages", [])
        if not messages:
            return "📭 Không có email chưa đọc nào."

        output = []
        for i, msg in enumerate(messages, 1):
            # Lấy chi tiết từng email (chỉ lấy metadata để tiết kiệm băng thông)
            detail = service.users().messages().get(
                userId="me",
                id=msg["id"],
                format="metadata",
                metadataHeaders=["From", "Subject", "Date"]
            ).execute()

            headers = detail["payload"]["headers"]
            sender  = _get_header(headers, "From")
            subject = _get_header(headers, "Subject")
            snippet = detail.get("snippet", "")[:120]  # Trích đoạn 120 ký tự

            output.append(
                f"{i}. 📧 Từ: {sender}\n"
                f"   Tiêu đề: {subject}\n"
                f"   {snippet}..."
            )

        return "📬 Email chưa đọc:\n\n" + "\n\n".join(output)

    except Exception as e:
        return f"❌ Lỗi khi đọc Gmail: {str(e)}"


# ==============================================================================
# TOOL 2: TÌM KIẾM EMAIL
# ==============================================================================

@tool
def search_emails(query: str, max_results: int = 5) -> str:
    """
    Tìm kiếm email theo từ khóa, người gửi, hoặc chủ đề.
    
    Cú pháp tìm kiếm Gmail hỗ trợ:
        - "from:thay@edu.vn"       → Tìm theo người gửi
        - "subject:nộp bài"        → Tìm theo tiêu đề
        - "has:attachment"         → Email có đính kèm
        - "after:2025/05/01"       → Email sau ngày cụ thể
        - Kết hợp: "from:thay subject:bài tập"
    
    Args:
        query:       Chuỗi tìm kiếm (theo cú pháp Gmail search)
        max_results: Số kết quả tối đa (mặc định: 5)
    
    Returns:
        Danh sách email khớp với từ khóa tìm kiếm
    """
    try:
        service = get_gmail_service()

        # Gọi API tìm kiếm với query string
        results = service.users().messages().list(
            userId="me",
            q=query,
            maxResults=max_results
        ).execute()

        messages = results.get("messages", [])
        if not messages:
            return f"🔍 Không tìm thấy email nào với từ khóa: \"{query}\""

        output = []
        for i, msg in enumerate(messages, 1):
            detail = service.users().messages().get(
                userId="me",
                id=msg["id"],
                format="metadata",
                metadataHeaders=["From", "Subject", "Date"]
            ).execute()

            headers = detail["payload"]["headers"]
            sender  = _get_header(headers, "From")
            subject = _get_header(headers, "Subject")
            date    = _get_header(headers, "Date")[:16]  # Chỉ lấy ngày giờ
            snippet = detail.get("snippet", "")[:100]

            output.append(
                f"{i}. 📧 Từ: {sender}\n"
                f"   Tiêu đề: {subject}\n"
                f"   Ngày: {date}\n"
                f"   {snippet}..."
            )

        return f"🔍 Kết quả tìm kiếm \"{query}\" ({len(messages)} email):\n\n" + "\n\n".join(output)

    except Exception as e:
        return f"❌ Lỗi tìm kiếm Gmail: {str(e)}"


# ==============================================================================
# TOOL 3: TÓM TẮT HỘP THƯ ĐẾN
# ==============================================================================

@tool
def summarize_inbox(max_results: int = 10) -> str:
    """
    Tóm tắt tổng quan hộp thư đến: số email chưa đọc,
    danh sách người gửi và các tiêu đề quan trọng.
    
    Hữu ích để AI tổng hợp nhanh tình trạng hộp thư
    mà không cần đọc từng email.
    
    Args:
        max_results: Số email cần phân tích (mặc định: 10)
    
    Returns:
        Bản tóm tắt gọn về hộp thư đến
    """
    try:
        service = get_gmail_service()

        # Đếm tổng số email chưa đọc
        unread_result = service.users().messages().list(
            userId="me",
            q="is:unread",
            maxResults=100  # Chỉ lấy count, không cần chi tiết
        ).execute()
        total_unread = unread_result.get("resultSizeEstimate", 0)

        # Lấy danh sách email gần nhất để tóm tắt
        recent_result = service.users().messages().list(
            userId="me",
            maxResults=max_results
        ).execute()
        messages = recent_result.get("messages", [])

        senders = []
        subjects = []
        for msg in messages:
            detail = service.users().messages().get(
                userId="me",
                id=msg["id"],
                format="metadata",
                metadataHeaders=["From", "Subject"]
            ).execute()
            headers = detail["payload"]["headers"]
            senders.append(_get_header(headers, "From").split("<")[0].strip())
            subjects.append(_get_header(headers, "Subject"))

        # Đếm số lần xuất hiện của mỗi người gửi (để biết ai gửi nhiều nhất)
        from collections import Counter
        top_senders = Counter(senders).most_common(3)

        sender_str = "\n".join([f"   • {s} ({c} email)" for s, c in top_senders])
        subject_str = "\n".join([f"   {i+1}. {s[:60]}" for i, s in enumerate(subjects[:5])])

        return (
            f"📊 Tóm tắt hộp thư đến:\n"
            f"   📭 Tổng chưa đọc: {total_unread} email\n\n"
            f"👤 Người gửi nhiều nhất:\n{sender_str}\n\n"
            f"📋 Tiêu đề gần nhất:\n{subject_str}"
        )

    except Exception as e:
        return f"❌ Lỗi tóm tắt hộp thư: {str(e)}"


# ==============================================================================
# TOOL 4: GỬI EMAIL MỚI
# ==============================================================================

@tool
def send_email(to: str, subject: str, body: str) -> str:
    """
    Gửi email mới qua Gmail.
    
    Args:
        to:      Địa chỉ email người nhận (ví dụ: "teacher@edu.vn")
        subject: Tiêu đề email
        body:    Nội dung email (hỗ trợ văn bản thuần)
    
    Returns:
        Xác nhận gửi thành công hoặc thông báo lỗi
    """
    try:
        service = get_gmail_service()

        # Tạo đối tượng email theo chuẩn MIME
        message = MIMEText(body, "plain", "utf-8")
        message["to"]      = to
        message["subject"] = subject

        # Mã hóa email thành base64 để gửi qua API
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        service.users().messages().send(
            userId="me",
            body={"raw": raw}
        ).execute()

        return f"✅ Đã gửi email thành công!\n   Đến: {to}\n   Tiêu đề: {subject}"

    except Exception as e:
        return f"❌ Lỗi gửi email: {str(e)}"


# ==============================================================================
# TOOL 5: TRẢ LỜI EMAIL
# ==============================================================================

@tool
def reply_email(message_id: str, reply_body: str) -> str:
    """
    Trả lời một email cụ thể (giữ nguyên chủ đề và luồng hội thoại).
    
    Args:
        message_id: ID của email cần trả lời (lấy từ kết quả search_emails)
        reply_body: Nội dung phản hồi cần gửi
    
    Returns:
        Xác nhận đã gửi trả lời hoặc thông báo lỗi
    """
    try:
        service = get_gmail_service()

        # Lấy thông tin chi tiết email gốc để giữ nguyên threading
        original = service.users().messages().get(
            userId="me",
            id=message_id,
            format="metadata",
            metadataHeaders=["From", "Subject", "Message-ID", "References"]
        ).execute()

        headers     = original["payload"]["headers"]
        original_from    = _get_header(headers, "From")
        original_subject = _get_header(headers, "Subject")
        original_msg_id  = _get_header(headers, "Message-ID")
        thread_id        = original.get("threadId", "")

        # Thêm "Re: " vào tiêu đề nếu chưa có
        reply_subject = (
            original_subject
            if original_subject.startswith("Re:")
            else f"Re: {original_subject}"
        )

        # Tạo email reply với header In-Reply-To để Gmail nhận ra là trả lời
        message = MIMEText(reply_body, "plain", "utf-8")
        message["to"]          = original_from
        message["subject"]     = reply_subject
        message["In-Reply-To"] = original_msg_id
        message["References"]  = original_msg_id

        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

        # Gửi trong cùng thread để Gmail gộp vào cùng một luồng hội thoại
        service.users().messages().send(
            userId="me",
            body={"raw": raw, "threadId": thread_id}
        ).execute()

        return (
            f"✅ Đã trả lời email thành công!\n"
            f"   Đến: {original_from}\n"
            f"   Tiêu đề: {reply_subject}"
        )

    except Exception as e:
        return f"❌ Lỗi trả lời email: {str(e)}"


# ==============================================================================
# TOOL 6: SOẠN NHÁP EMAIL
# ==============================================================================

@tool
def draft_email(to: str, subject: str, body: str) -> str:
    """
    Lưu email vào thư mục Nháp (không gửi ngay).
    Hữu ích để AI soạn thảo trước, người dùng kiểm tra rồi mới gửi.
    
    Args:
        to:      Địa chỉ email người nhận
        subject: Tiêu đề email
        body:    Nội dung email đã soạn thảo
    
    Returns:
        Xác nhận đã lưu nháp thành công
    """
    try:
        service = get_gmail_service()

        # Tạo email MIME
        message = MIMEText(body, "plain", "utf-8")
        message["to"]      = to
        message["subject"] = subject

        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

        # Lưu vào Drafts thay vì gửi trực tiếp
        draft = service.users().drafts().create(
            userId="me",
            body={"message": {"raw": raw}}
        ).execute()

        draft_id = draft.get("id", "unknown")
        return (
            f"📝 Đã lưu nháp thành công!\n"
            f"   ID nháp: {draft_id}\n"
            f"   Đến: {to}\n"
            f"   Tiêu đề: {subject}\n"
            f"   → Vào Gmail > Thư nháp để kiểm tra và gửi."
        )

    except Exception as e:
        return f"❌ Lỗi lưu nháp: {str(e)}"


# ==============================================================================
# TOOL 7: ĐÁNH DẤU EMAIL ĐÃ ĐỌC / CHƯA ĐỌC
# ==============================================================================

@tool
def mark_email_read(message_id: str, mark_as: str = "read") -> str:
    """
    Đánh dấu email là đã đọc hoặc chưa đọc.
    
    Args:
        message_id: ID của email cần đánh dấu
        mark_as:    "read" để đánh dấu đã đọc, "unread" để đánh dấu chưa đọc
    
    Returns:
        Xác nhận đã thay đổi trạng thái thành công
    """
    try:
        service = get_gmail_service()

        if mark_as == "read":
            # Xóa nhãn UNREAD để đánh dấu là đã đọc
            service.users().messages().modify(
                userId="me",
                id=message_id,
                body={"removeLabelIds": ["UNREAD"]}
            ).execute()
            status = "đã đọc ✓"
        else:
            # Thêm nhãn UNREAD để đánh dấu là chưa đọc
            service.users().messages().modify(
                userId="me",
                id=message_id,
                body={"addLabelIds": ["UNREAD"]}
            ).execute()
            status = "chưa đọc"

        return f"✅ Đã đánh dấu email {message_id} là {status}"

    except Exception as e:
        return f"❌ Lỗi đánh dấu email: {str(e)}"


# ==============================================================================
# TOOL 8: TẢI FILE ĐÍNH KÈM
# ==============================================================================

@tool
def get_attachment_info(message_id: str) -> str:
    """
    Lấy thông tin các file đính kèm trong một email cụ thể.
    (Hiển thị tên file và kích thước, không tải về máy)
    
    Args:
        message_id: ID của email cần kiểm tra đính kèm
    
    Returns:
        Danh sách tên file và kích thước đính kèm
    """
    try:
        service = get_gmail_service()

        # Lấy toàn bộ cấu trúc email để tìm attachments
        message = service.users().messages().get(
            userId="me",
            id=message_id,
            format="full"
        ).execute()

        # Duyệt qua các phần của email để tìm file đính kèm
        parts = message.get("payload", {}).get("parts", [])
        attachments = []

        for part in parts:
            filename = part.get("filename", "")
            if filename:  # Có filename = là file đính kèm
                size_bytes = part.get("body", {}).get("size", 0)
                size_kb    = round(size_bytes / 1024, 1)
                attach_id  = part.get("body", {}).get("attachmentId", "")
                attachments.append(
                    f"   📎 {filename} ({size_kb} KB) | ID: {attach_id}"
                )

        if not attachments:
            return f"📭 Email {message_id} không có file đính kèm."

        return (
            f"📎 File đính kèm trong email {message_id}:\n"
            + "\n".join(attachments)
        )

    except Exception as e:
        return f"❌ Lỗi lấy thông tin đính kèm: {str(e)}"
