"""
==============================================================================
Google Calendar Tool - Bộ công cụ quản lý Lịch cho Sinh viên
==============================================================================
Yêu cầu:
    pip install google-api-python-client google-auth-oauthlib

Cách hoạt động (OAuth2):
    - Lần đầu chạy: mở trình duyệt để xác thực tài khoản Google
    - Token được lưu ở: credentials/calendar_token.json
    - Lần sau: tự động dùng lại token, không cần đăng nhập lại

Múi giờ mặc định: Asia/Ho_Chi_Minh (UTC+7)
==============================================================================
"""

import os
from datetime import datetime, timedelta, timezone
from langchain_core.tools import tool
from connectors.calendar_connector import CalendarConnector

# ── Nhập thư viện Google API ──
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    CALENDAR_AVAILABLE = True
except ImportError:
    CALENDAR_AVAILABLE = False

# ── Phạm vi quyền truy cập cần xin từ Google ──
SCOPES = ["https://www.googleapis.com/auth/calendar"]

# Xóa phần khai báo đường dẫn file cũ vì đã dùng .env

# ── Múi giờ Việt Nam ──
TIMEZONE = "Asia/Ho_Chi_Minh"
UTC_OFFSET = timezone(timedelta(hours=7))   # UTC+7


# ==============================================================================
# HÀM KHỞI TẠO KẾT NỐI
# ==============================================================================

def get_calendar_service():
    """
    Khởi tạo Google Calendar API service bằng CalendarConnector (lấy config từ .env).
    """
    connector = CalendarConnector()
    return connector.get_service()


def _format_event(event: dict, index: int = None) -> str:
    """
    Helper: Format thông tin một sự kiện thành chuỗi dễ đọc.

    Args:
        event: Dict chứa thông tin sự kiện từ Google Calendar API
        index: Số thứ tự sự kiện (tùy chọn)

    Returns:
        Chuỗi mô tả sự kiện đã được format đẹp
    """
    # Lấy thời gian bắt đầu (có thể là datetime hoặc chỉ là date)
    start_raw = event["start"].get("dateTime", event["start"].get("date", "?"))
    end_raw   = event["end"].get("dateTime", event["end"].get("date", "?"))

    # Format thời gian cho dễ đọc
    try:
        start_str = datetime.fromisoformat(start_raw).strftime("%d/%m/%Y %H:%M")
        end_str   = datetime.fromisoformat(end_raw).strftime("%H:%M")
    except ValueError:
        # Sự kiện cả ngày (all-day event) chỉ có date, không có time
        start_str = start_raw
        end_str   = ""

    title       = event.get("summary", "Không có tiêu đề")
    description = event.get("description", "")
    location    = event.get("location", "")
    event_id    = event.get("id", "")

    # Ghép các thành phần lại
    prefix   = f"{index}. " if index else "   "
    time_str = f"{start_str}" + (f" – {end_str}" if end_str else "")
    line     = f"{prefix}📅 {title}\n   🕐 {time_str}"

    if location:
        line += f"\n   📍 {location}"
    if description:
        line += f"\n   📝 {description[:80]}..."
    line += f"\n   🆔 ID: {event_id}"

    return line


# ==============================================================================
# TOOL 1: XEM LỊCH TRÌNH SẮP TỚI
# ==============================================================================

@tool
def list_events(days_ahead: int = 7) -> str:
    """
    Xem danh sách sự kiện trong Google Calendar trong N ngày tới.

    Args:
        days_ahead: Số ngày muốn xem (mặc định: 7 ngày)

    Returns:
        Danh sách sự kiện với thời gian và tiêu đề, sắp xếp theo thứ tự thời gian
    """
    try:
        service = get_calendar_service()

        # Thời điểm bắt đầu và kết thúc tìm kiếm (theo UTC)
        now = datetime.now(UTC_OFFSET).isoformat()
        end = (datetime.now(UTC_OFFSET) + timedelta(days=days_ahead)).isoformat()

        # Gọi API để lấy danh sách sự kiện
        events_result = service.events().list(
            calendarId="primary",
            timeMin=now,
            timeMax=end,
            maxResults=20,          # Tối đa 20 sự kiện
            singleEvents=True,      # Mở rộng sự kiện lặp lại thành từng instance
            orderBy="startTime"     # Sắp xếp theo thứ tự thời gian
        ).execute()

        events = events_result.get("items", [])
        if not events:
            return f"📭 Không có sự kiện nào trong {days_ahead} ngày tới."

        lines = [f"📅 Lịch trình {days_ahead} ngày tới ({len(events)} sự kiện):\n"]
        for i, event in enumerate(events, 1):
            lines.append(_format_event(event, i))

        return "\n\n".join(lines)

    except Exception as e:
        return f"❌ Lỗi lấy lịch: {str(e)}"


# ==============================================================================
# TOOL 2: XEM LỊCH HÔM NAY
# ==============================================================================

@tool
def get_today_schedule() -> str:
    """
    Lấy toàn bộ lịch trình trong ngày hôm nay.
    Phù hợp để dùng trong tính năng "Daily Morning Briefing".

    Returns:
        Tất cả sự kiện hôm nay, sắp xếp theo thứ tự giờ
    """
    try:
        service = get_calendar_service()

        # Tính thời điểm đầu và cuối ngày hôm nay (theo giờ Việt Nam)
        today     = datetime.now(UTC_OFFSET).replace(hour=0,  minute=0,  second=0, microsecond=0)
        tomorrow  = datetime.now(UTC_OFFSET).replace(hour=23, minute=59, second=59, microsecond=0)

        events_result = service.events().list(
            calendarId="primary",
            timeMin=today.isoformat(),
            timeMax=tomorrow.isoformat(),
            singleEvents=True,
            orderBy="startTime"
        ).execute()

        events = events_result.get("items", [])
        today_str = today.strftime("%d/%m/%Y")

        if not events:
            return f"📭 Hôm nay ({today_str}) bạn không có lịch trình nào. Thư thái thôi! 🎉"

        lines = [f"📅 Lịch trình hôm nay ({today_str}) – {len(events)} sự kiện:\n"]
        for i, event in enumerate(events, 1):
            lines.append(_format_event(event, i))

        return "\n\n".join(lines)

    except Exception as e:
        return f"❌ Lỗi lấy lịch hôm nay: {str(e)}"


# ==============================================================================
# TOOL 3: TÌM KHUNG GIỜ RẢNH
# ==============================================================================

@tool
def find_free_slot(date: str, duration_minutes: int = 60) -> str:
    """
    Tìm các khung giờ rảnh trong một ngày cụ thể để đặt lịch họp.
    Chỉ tìm trong giờ học/làm việc: 08:00 – 22:00.

    Args:
        date:             Ngày cần tìm theo định dạng "YYYY-MM-DD" (ví dụ: "2025-05-10")
        duration_minutes: Thời lượng cần thiết (phút), mặc định 60 phút

    Returns:
        Danh sách các khung giờ rảnh trong ngày, từ 08:00 đến 22:00
    """
    try:
        service = get_calendar_service()

        # Tính thời điểm bắt đầu và kết thúc ngày cần tìm
        day_start = datetime.fromisoformat(f"{date}T08:00:00").replace(tzinfo=UTC_OFFSET)
        day_end   = datetime.fromisoformat(f"{date}T22:00:00").replace(tzinfo=UTC_OFFSET)

        # Lấy tất cả sự kiện trong ngày đó
        events_result = service.events().list(
            calendarId="primary",
            timeMin=day_start.isoformat(),
            timeMax=day_end.isoformat(),
            singleEvents=True,
            orderBy="startTime"
        ).execute()
        events = events_result.get("items", [])

        # Thu thập các khoảng thời gian bận
        busy_slots = []
        for event in events:
            s = event["start"].get("dateTime")
            e = event["end"].get("dateTime")
            if s and e:
                busy_slots.append((
                    datetime.fromisoformat(s),
                    datetime.fromisoformat(e)
                ))

        # Tìm khoảng trống bằng cách duyệt từng giờ trong ngày
        free_slots = []
        check_time  = day_start
        slot_delta  = timedelta(minutes=duration_minutes)

        while check_time + slot_delta <= day_end:
            slot_end = check_time + slot_delta
            # Kiểm tra xem khoảng này có bị chồng với bất kỳ sự kiện nào không
            is_free = all(
                slot_end <= s or check_time >= e
                for s, e in busy_slots
            )
            if is_free:
                free_slots.append(
                    f"   ✅ {check_time.strftime('%H:%M')} – {slot_end.strftime('%H:%M')}"
                )
            check_time += timedelta(minutes=30)     # Kiểm tra mỗi 30 phút

        if not free_slots:
            return f"😔 Ngày {date} không còn khung giờ rảnh {duration_minutes} phút nào."

        return (
            f"🕐 Khung giờ rảnh {duration_minutes} phút vào ngày {date}:\n"
            + "\n".join(free_slots[:8])              # Chỉ hiện 8 slot đầu tiên
            + (f"\n   ... và {len(free_slots) - 8} slot khác" if len(free_slots) > 8 else "")
        )

    except Exception as e:
        return f"❌ Lỗi tìm giờ rảnh: {str(e)}"


# ==============================================================================
# TOOL 4: TẠO SỰ KIỆN MỚI
# ==============================================================================

@tool
def create_event(
    title: str,
    start_datetime: str,
    duration_minutes: int = 60,
    description: str = "",
    location: str = ""
) -> str:
    """
    Tạo sự kiện mới trong Google Calendar.

    Args:
        title:            Tiêu đề sự kiện (ví dụ: "Họp nhóm project")
        start_datetime:   Thời gian bắt đầu theo định dạng "YYYY-MM-DD HH:MM"
        duration_minutes: Thời lượng (phút), mặc định 60 phút
        description:      Mô tả thêm về sự kiện (tùy chọn)
        location:         Địa điểm tổ chức (tùy chọn)

    Returns:
        Xác nhận đã tạo sự kiện kèm đường link Google Calendar
    """
    try:
        service = get_calendar_service()

        # Parse thời gian bắt đầu và tính thời gian kết thúc
        start = datetime.strptime(start_datetime, "%Y-%m-%d %H:%M").replace(tzinfo=UTC_OFFSET)
        end   = start + timedelta(minutes=duration_minutes)

        # Tạo payload theo chuẩn Google Calendar API
        event_body = {
            "summary":     title,
            "description": description,
            "location":    location,
            "start": {
                "dateTime": start.isoformat(),
                "timeZone": TIMEZONE
            },
            "end": {
                "dateTime": end.isoformat(),
                "timeZone": TIMEZONE
            },
            # Đặt nhắc nhở 30 phút trước bằng popup mặc định
            "reminders": {
                "useDefault": False,
                "overrides": [
                    {"method": "popup", "minutes": 30}
                ]
            }
        }

        # Gọi API để tạo sự kiện
        created = service.events().insert(
            calendarId="primary",
            body=event_body
        ).execute()

        return (
            f"✅ Đã tạo sự kiện thành công!\n"
            f"   📌 {title}\n"
            f"   🕐 {start.strftime('%d/%m/%Y %H:%M')} – {end.strftime('%H:%M')}\n"
            f"   ⏱  {duration_minutes} phút\n"
            f"   📍 {location or 'Không có địa điểm'}\n"
            f"   📝 {description or 'Không có mô tả'}\n"
            f"   🔗 {created.get('htmlLink', 'N/A')}"
        )

    except ValueError:
        return "❌ Định dạng thời gian không đúng. Dùng: 'YYYY-MM-DD HH:MM' (ví dụ: '2025-05-10 14:00')"
    except Exception as e:
        return f"❌ Lỗi tạo sự kiện: {str(e)}"


# ==============================================================================
# TOOL 5: CẬP NHẬT SỰ KIỆN
# ==============================================================================

@tool
def update_event(
    event_id: str,
    new_title: str = "",
    new_start_datetime: str = "",
    new_duration_minutes: int = 0,
    new_description: str = "",
    new_location: str = ""
) -> str:
    """
    Cập nhật thông tin một sự kiện đã có trong Google Calendar.
    Chỉ truyền các trường cần thay đổi, các trường để trống sẽ giữ nguyên.

    Args:
        event_id:             ID sự kiện cần sửa (xem từ list_events)
        new_title:            Tiêu đề mới (để trống để giữ nguyên)
        new_start_datetime:   Thời gian mới "YYYY-MM-DD HH:MM" (để trống để giữ nguyên)
        new_duration_minutes: Thời lượng mới (phút), 0 để giữ nguyên
        new_description:      Mô tả mới (để trống để giữ nguyên)
        new_location:         Địa điểm mới (để trống để giữ nguyên)

    Returns:
        Xác nhận đã cập nhật sự kiện thành công
    """
    try:
        service = get_calendar_service()

        # Lấy thông tin sự kiện hiện tại
        event = service.events().get(
            calendarId="primary",
            eventId=event_id
        ).execute()

        # Chỉ cập nhật các trường được truyền vào (trường nào trống → giữ nguyên)
        if new_title:
            event["summary"] = new_title

        if new_description:
            event["description"] = new_description

        if new_location:
            event["location"] = new_location

        if new_start_datetime:
            # Tính lại thời gian bắt đầu và kết thúc
            start = datetime.strptime(new_start_datetime, "%Y-%m-%d %H:%M").replace(tzinfo=UTC_OFFSET)

            # Tính thời lượng: dùng thời lượng mới nếu có, không thì giữ nguyên
            if new_duration_minutes > 0:
                duration = timedelta(minutes=new_duration_minutes)
            else:
                # Giữ nguyên thời lượng cũ
                old_start = datetime.fromisoformat(event["start"]["dateTime"])
                old_end   = datetime.fromisoformat(event["end"]["dateTime"])
                duration  = old_end - old_start

            end = start + duration
            event["start"] = {"dateTime": start.isoformat(), "timeZone": TIMEZONE}
            event["end"]   = {"dateTime": end.isoformat(),   "timeZone": TIMEZONE}

        elif new_duration_minutes > 0:
            # Chỉ thay đổi thời lượng (giữ nguyên thời gian bắt đầu)
            old_start = datetime.fromisoformat(event["start"]["dateTime"])
            end       = old_start + timedelta(minutes=new_duration_minutes)
            event["end"] = {"dateTime": end.isoformat(), "timeZone": TIMEZONE}

        # Gửi yêu cầu cập nhật lên Google Calendar
        updated = service.events().update(
            calendarId="primary",
            eventId=event_id,
            body=event
        ).execute()

        return (
            f"✅ Đã cập nhật sự kiện thành công!\n"
            f"   📌 {updated.get('summary')}\n"
            f"   🔗 {updated.get('htmlLink', 'N/A')}"
        )

    except ValueError:
        return "❌ Định dạng thời gian không đúng. Dùng: 'YYYY-MM-DD HH:MM'"
    except Exception as e:
        return f"❌ Lỗi cập nhật sự kiện: {str(e)}"


# ==============================================================================
# TOOL 6: XOÁ SỰ KIỆN
# ==============================================================================

@tool
def delete_event(event_id: str) -> str:
    """
    Xoá một sự kiện khỏi Google Calendar.
    ⚠️ Hành động này không thể hoàn tác.

    Args:
        event_id: ID sự kiện cần xoá (xem từ kết quả list_events)

    Returns:
        Xác nhận đã xoá hoặc thông báo lỗi
    """
    try:
        service = get_calendar_service()

        # Lấy tên sự kiện trước khi xoá (để xác nhận với người dùng)
        event = service.events().get(
            calendarId="primary",
            eventId=event_id
        ).execute()
        title = event.get("summary", "Không có tiêu đề")

        # Xoá sự kiện
        service.events().delete(
            calendarId="primary",
            eventId=event_id
        ).execute()

        return f"🗑 Đã xoá sự kiện: \"{title}\" (ID: {event_id})"

    except Exception as e:
        return f"❌ Lỗi xoá sự kiện: {str(e)}"


# ==============================================================================
# TOOL 7: GỢI Ý KHUNG GIỜ HỌC
# ==============================================================================

@tool
def suggest_study_slot(exam_date: str, subject: str, hours_needed: int = 3) -> str:
    """
    Gợi ý các khung giờ học ôn thi dựa trên lịch rảnh trước ngày thi.
    Tự động tránh các giờ đã có lịch bận trong Calendar.

    Args:
        exam_date:    Ngày thi theo định dạng "YYYY-MM-DD"
        subject:      Tên môn học cần ôn (ví dụ: "Giải tích")
        hours_needed: Tổng số giờ cần học (mặc định: 3 giờ)

    Returns:
        Đề xuất lịch học ôn thi trong 3 ngày trước khi thi
    """
    try:
        service = get_calendar_service()

        # Tính ngày bắt đầu tìm kiếm: 3 ngày trước kỳ thi
        exam   = datetime.fromisoformat(exam_date).replace(tzinfo=UTC_OFFSET)
        start  = (exam - timedelta(days=3)).replace(hour=8, minute=0, second=0)
        end_dt = exam.replace(hour=22, minute=0, second=0)

        # Lấy tất cả sự kiện trong khoảng thời gian tìm kiếm
        events_result = service.events().list(
            calendarId="primary",
            timeMin=start.isoformat(),
            timeMax=end_dt.isoformat(),
            singleEvents=True,
            orderBy="startTime"
        ).execute()
        events = events_result.get("items", [])

        # Thu thập các khoảng thời gian bận
        busy = []
        for event in events:
            s = event["start"].get("dateTime")
            e = event["end"].get("dateTime")
            if s and e:
                busy.append((datetime.fromisoformat(s), datetime.fromisoformat(e)))

        # Tìm các slot 2 giờ rảnh trong 3 ngày trước thi
        suggestions = []
        check = start
        slot_duration = timedelta(hours=2)

        while check < end_dt and len(suggestions) < hours_needed:
            slot_end = check + slot_duration
            # Chỉ gợi ý trong giờ học hợp lý (08:00 – 22:00)
            if check.hour >= 8 and slot_end.hour <= 22:
                is_free = all(slot_end <= b[0] or check >= b[1] for b in busy)
                if is_free:
                    day_label = check.strftime("%A, %d/%m")
                    suggestions.append(
                        f"   📖 {day_label}: {check.strftime('%H:%M')} – {slot_end.strftime('%H:%M')} (2 giờ)"
                    )
            check += timedelta(hours=1)

        if not suggestions:
            return f"😔 Không tìm được khung giờ rảnh để ôn môn {subject} trước kỳ thi ngày {exam_date}."

        return (
            f"📚 Đề xuất lịch học ôn môn **{subject}** (thi ngày {exam_date}):\n\n"
            + "\n".join(suggestions)
            + f"\n\n💡 Tổng: {len(suggestions)} buổi × 2 giờ = {len(suggestions)*2} giờ học"
        )

    except Exception as e:
        return f"❌ Lỗi gợi ý lịch học: {str(e)}"
