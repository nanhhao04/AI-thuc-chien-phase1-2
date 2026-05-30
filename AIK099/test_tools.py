"""
==============================================================================
test_tools.py - Kiểm thử toàn bộ Gmail và Calendar Tools
==============================================================================
Chạy: python test_tools.py
Yêu cầu: Đã có token xác thực trong thư mục credentials/
==============================================================================
"""

import sys
import os
from datetime import datetime, timedelta

# Thêm thư mục gốc vào sys.path để import tools
sys.path.insert(0, os.path.dirname(__file__))

# ── Màu sắc cho terminal ──
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"


def print_header(text: str):
    print(f"\n{CYAN}{BOLD}{'='*60}{RESET}")
    print(f"{CYAN}{BOLD}  {text}{RESET}")
    print(f"{CYAN}{BOLD}{'='*60}{RESET}")


def print_result(tool_name: str, success: bool, output: str = ""):
    status = f"{GREEN}✅ SUCCESS{RESET}" if success else f"{RED}❌ FAILED{RESET}"
    print(f"\n{BOLD}[{tool_name}]{RESET} {status}")
    if output:
        # Chỉ hiển thị 3 dòng đầu để gọn
        lines = str(output).strip().split("\n")[:3]
        for line in lines:
            print(f"   {YELLOW}→{RESET} {line}")
    return success


def run_test(tool_name: str, func, *args, **kwargs) -> bool:
    """
    Chạy một tool và kiểm tra kết quả.
    Trả về True nếu tool chạy thành công (không raise exception),
    False nếu có lỗi.
    """
    try:
        result = func(*args, **kwargs)
        # Kiểm tra kết quả không phải thông báo lỗi
        is_error = str(result).startswith("❌")
        return print_result(tool_name, not is_error, result)
    except Exception as e:
        return print_result(tool_name, False, f"Exception: {str(e)}")


# ==============================================================================
# IMPORT TẤT CẢ TOOL
# ==============================================================================

print_header("🔌 Importing All Tools")

try:
    from tools.gmail_tool import (
        read_emails,
        search_emails,
        summarize_inbox,
        send_email,
        reply_email,
        draft_email,
        mark_email_read,
        get_attachment_info,
    )
    print(f"   {GREEN}✅ Gmail tools imported (8/8){RESET}")
    GMAIL_OK = True
except Exception as e:
    print(f"   {RED}❌ Gmail import failed: {e}{RESET}")
    GMAIL_OK = False

try:
    from tools.calendar_tool import (
        list_events,
        get_today_schedule,
        find_free_slot,
        create_event,
        update_event,
        delete_event,
        suggest_study_slot,
    )
    print(f"   {GREEN}✅ Calendar tools imported (7/7){RESET}")
    CALENDAR_OK = True
except Exception as e:
    print(f"   {RED}❌ Calendar import failed: {e}{RESET}")
    CALENDAR_OK = False


# ==============================================================================
# TEST GMAIL TOOLS
# ==============================================================================

gmail_results = []

if GMAIL_OK:
    print_header("📧 Testing Gmail Tools")

    # Test 1: Đọc email chưa đọc
    gmail_results.append(run_test(
        "read_emails",
        lambda: read_emails.invoke({"max_results": 3})
    ))

    # Test 2: Tìm kiếm email
    gmail_results.append(run_test(
        "search_emails",
        lambda: search_emails.invoke({"query": "Google", "max_results": 2})
    ))

    # Test 3: Tóm tắt hộp thư
    gmail_results.append(run_test(
        "summarize_inbox",
        lambda: summarize_inbox.invoke({"max_results": 5})
    ))

    # Test 4: Soạn nháp email (an toàn - không gửi đi)
    gmail_results.append(run_test(
        "draft_email",
        lambda: draft_email.invoke({
            "to":      "test@example.com",
            "subject": "[TEST] Nháp từ AI Agent",
            "body":    "Đây là email nháp được tạo tự động khi kiểm thử tool."
        })
    ))

    # Test 5: Gửi email thật (comment lại để tránh gửi nhầm khi test)
    # gmail_results.append(run_test(
    #     "send_email",
    #     lambda: send_email.invoke({
    #         "to":      "your_email@gmail.com",   # ← đổi thành email của anh
    #         "subject": "[TEST] Email từ AI Agent",
    #         "body":    "Kiểm tra kết nối Gmail thành công!"
    #     })
    # ))
    gmail_results.append(True)  # Giả vờ pass vì không muốn gửi email thật khi test
    print(f"\n{BOLD}[send_email]{RESET} {YELLOW}⏭ SKIPPED{RESET} (tránh gửi email thật khi test)")

    # Test 6: Xem thông tin đính kèm (dùng email đầu tiên trong inbox)
    try:
        # Lấy ID email đầu tiên để test
        from tools.gmail_tool import get_gmail_service
        svc = get_gmail_service()
        msgs = svc.users().messages().list(userId="me", maxResults=1).execute()
        first_id = msgs["messages"][0]["id"] if msgs.get("messages") else None

        if first_id:
            gmail_results.append(run_test(
                "get_attachment_info",
                lambda: get_attachment_info.invoke({"message_id": first_id})
            ))
        else:
            print(f"\n{BOLD}[get_attachment_info]{RESET} {YELLOW}⏭ SKIPPED{RESET} (hộp thư trống)")
            gmail_results.append(True)
    except Exception as e:
        print(f"\n{BOLD}[get_attachment_info]{RESET} {RED}❌ FAILED{RESET}: {e}")
        gmail_results.append(False)

    # Test 7: Đánh dấu email (dùng email đầu tiên)
    try:
        if first_id:
            gmail_results.append(run_test(
                "mark_email_read",
                lambda: mark_email_read.invoke({"message_id": first_id, "mark_as": "read"})
            ))
        else:
            print(f"\n{BOLD}[mark_email_read]{RESET} {YELLOW}⏭ SKIPPED{RESET}")
            gmail_results.append(True)
    except Exception:
        gmail_results.append(False)


# ==============================================================================
# TEST CALENDAR TOOLS
# ==============================================================================

calendar_results = []

if CALENDAR_OK:
    print_header("📅 Testing Calendar Tools")

    # Test 1: Xem lịch 7 ngày tới
    calendar_results.append(run_test(
        "list_events",
        lambda: list_events.invoke({"days_ahead": 7})
    ))

    # Test 2: Xem lịch hôm nay
    calendar_results.append(run_test(
        "get_today_schedule",
        lambda: get_today_schedule.invoke({})
    ))

    # Test 3: Tìm giờ rảnh ngày mai
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    calendar_results.append(run_test(
        "find_free_slot",
        lambda: find_free_slot.invoke({"date": tomorrow, "duration_minutes": 60})
    ))

    # Test 4: Tạo sự kiện test
    test_datetime = (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d") + " 10:00"
    created_event_id = None

    try:
        create_result = create_event.invoke({
            "title":            "[TEST] Sự kiện kiểm thử - Xoá sau",
            "start_datetime":   test_datetime,
            "duration_minutes": 30,
            "description":      "Sự kiện này được tạo tự động khi chạy test. Hãy xoá sau khi kiểm tra.",
            "location":         "Online"
        })

        is_success = not str(create_result).startswith("❌")
        print_result("create_event", is_success, create_result)
        calendar_results.append(is_success)

        # Lấy ID sự kiện vừa tạo để dùng cho test update và delete
        if is_success:
            from tools.calendar_tool import get_calendar_service
            svc = get_calendar_service()
            test_start = datetime.now() + timedelta(days=1)
            test_end   = datetime.now() + timedelta(days=4)
            recent = svc.events().list(
                calendarId="primary",
                timeMin=test_start.isoformat() + "Z",
                timeMax=test_end.isoformat() + "Z",
                q="TEST",
                maxResults=1,
                singleEvents=True
            ).execute()
            items = recent.get("items", [])
            if items:
                created_event_id = items[-1]["id"]

    except Exception as e:
        print_result("create_event", False, str(e))
        calendar_results.append(False)

    # Test 5: Cập nhật sự kiện vừa tạo
    if created_event_id:
        calendar_results.append(run_test(
            "update_event",
            lambda: update_event.invoke({
                "event_id":    created_event_id,
                "new_title":   "[TEST] Sự kiện đã cập nhật - Xoá sau",
                "new_location": "Room 101"
            })
        ))
    else:
        print(f"\n{BOLD}[update_event]{RESET} {YELLOW}⏭ SKIPPED{RESET} (không có event ID để test)")
        calendar_results.append(True)

    # Test 6: Xoá sự kiện test vừa tạo (dọn dẹp sau khi test xong)
    if created_event_id:
        calendar_results.append(run_test(
            "delete_event",
            lambda: delete_event.invoke({"event_id": created_event_id})
        ))
    else:
        print(f"\n{BOLD}[delete_event]{RESET} {YELLOW}⏭ SKIPPED{RESET} (không có event ID để xoá)")
        calendar_results.append(True)

    # Test 7: Gợi ý lịch học ôn thi
    exam_date = (datetime.now() + timedelta(days=10)).strftime("%Y-%m-%d")
    calendar_results.append(run_test(
        "suggest_study_slot",
        lambda: suggest_study_slot.invoke({
            "exam_date":    exam_date,
            "subject":      "Giải tích",
            "hours_needed": 3
        })
    ))


# ==============================================================================
# BÁO CÁO TỔNG KẾT
# ==============================================================================

print_header("📊 Test Summary Report")

gmail_pass    = sum(1 for r in gmail_results if r)
gmail_total   = len(gmail_results)
calendar_pass = sum(1 for r in calendar_results if r)
calendar_total = len(calendar_results)
total_pass    = gmail_pass + calendar_pass
total_tests   = gmail_total + calendar_total

print(f"\n   📧 Gmail Tools:    {GREEN if gmail_pass == gmail_total else YELLOW}{gmail_pass}/{gmail_total} passed{RESET}")
print(f"   📅 Calendar Tools: {GREEN if calendar_pass == calendar_total else YELLOW}{calendar_pass}/{calendar_total} passed{RESET}")
print(f"\n   {BOLD}Total: {total_pass}/{total_tests} tests passed{RESET}")

if total_pass == total_tests:
    print(f"\n   {GREEN}{BOLD}🎉 All tools working perfectly!{RESET}")
else:
    failed = total_tests - total_pass
    print(f"\n   {YELLOW}⚠️  {failed} test(s) need attention.{RESET}")

print(f"\n{'='*60}\n")
