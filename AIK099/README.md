# LangGraph Agent - Gmail + Google Calendar

Agent thông minh kết nối Gmail và Google Calendar, tự động chọn tool phù hợp theo yêu cầu.

## Cấu trúc dự án

```
langgraph_agent/
├── agent.py              ← File chính, chạy agent
├── connectors/           ← Quản lý kết nối API
│   ├── gmail_connector.py
│   └── calendar_connector.py
├── tools/
│   ├── gmail_tool.py     ← Gmail API (đọc/gửi email)
│   └── calendar_tool.py  ← Calendar API (xem/tạo sự kiện)
├── .env                  ← API keys (láy từ biến môi trường)
├── requirements.txt
└── README.md
```

## Hướng dẫn cài đặt

### Bước 1 - Cài thư viện
```bash
pip install -r requirements.txt
```

### Bước 2 - Cấu hình API keys
Chỉnh sửa file `.env` với các thông tin sau:
- `OPENAI_API_KEY`
- `GOOGLE_CLIENT_ID`
- `GOOGLE_CLIENT_SECRET`
- `GOOGLE_GMAIL_REFRESH_TOKEN`
- `GOOGLE_CALENDAR_REFRESH_TOKEN`

### Bước 3 - Chạy agent

```bash
python agent.py
```

## Cách hoạt động

```
Người dùng nhập câu hỏi
    ↓
LLM phân tích intent
    ↓ (nếu cần tool)
Gọi tool phù hợp:
  • Gmail Tool     → Gmail API
  • Calendar Tool  → Google Calendar API  
    ↓
LLM tổng hợp kết quả
    ↓
Trả lời người dùng
```

## Ví dụ câu hỏi

| Câu hỏi | Tool được dùng |
|---------|---------------|
| "Tôi có email nào chưa đọc?" | Gmail Tool |
| "Gửi email cho thầy..." | Gmail Tool |
| "Lịch tuần này có gì?" | Calendar Tool |
| "Tạo cuộc họp thứ Sáu 14h" | Calendar Tool |

## Mở rộng thêm tool

```python
# Thêm tool mới vào tools/
@tool
def my_new_tool(param: str) -> str:
    """Mô tả tool - LLM sẽ đọc docstring này để quyết định khi nào dùng"""
    ...

# Đăng ký trong agent.py
tools = [..., my_new_tool]
```
