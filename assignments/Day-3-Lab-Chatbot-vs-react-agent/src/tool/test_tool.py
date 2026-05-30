import json
import pytest
from unittest.mock import patch, MagicMock
from tools import search_google, get_user_location, search_laptop_shop, check_stock, check_price, LAPTOP_TOOLS_CONFIG


# ── Fixtures ─────────────────────────────────────────────────────

MOCK_SEARCH_RESPONSE = {
    "Heading": "MacBook Air M2",
    "AbstractText": "Laptop mỏng nhẹ hiệu năng cao của Apple",
    "AbstractURL": "https://example.com/macbook",
    "RelatedTopics": [
        {"Text": "Dell XPS 13 - Laptop cao cấp Windows", "FirstURL": "https://example.com/dell"},
    ]
}

def print_io(title: str, inputs: dict, output):
    """In input/output rõ ràng cho mỗi test."""
    print(f"\n{'─'*50}")
    print(f"🧪 {title}")
    print(f"📥 INPUT  : {json.dumps(inputs, ensure_ascii=False, indent=2)}")
    print(f"📤 OUTPUT : {json.dumps(output, ensure_ascii=False, indent=2)}")
    print(f"{'─'*50}")


# ── Test search_google ───────────────────────────────────────────

class TestSearchGoogle:

    @patch("tools.requests.get")
    def test_search_success(self, mock_get):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: MOCK_SEARCH_RESPONSE,
        )
        inputs = {"query": "laptop gaming"}
        output = json.loads(search_google(**inputs))

        print_io("search_google → kết quả bình thường", inputs, output)

        assert len(output) >= 1
        assert output[0]["title"] == "MacBook Air M2"

    @patch("tools.requests.get", side_effect=Exception("Network error"))
    def test_search_error_fallback(self, mock_get):
        inputs = {"query": "macbook"}
        output = json.loads(search_google(**inputs))
        
        print_io("search_google → lỗi network (fallback)", inputs, output)
        assert "Kết quả tìm kiếm cho: macbook" in output[0]["snippet"]


# ── Test get_user_location ───────────────────────────────────────

def test_get_user_location():
    output = get_user_location()
    print_io("get_user_location", {}, output)
    assert output == "Quận 1, TP. Hồ Chí Minh"


# ── Test search_laptop_shop ──────────────────────────────────────

def test_search_laptop_shop():
    location = "Hà Nội"
    output = search_laptop_shop(location)
    print_io("search_laptop_shop", {"location": location}, output)
    assert location in output
    assert "Phong Vũ, FPT Shop, CellphoneS" in output


# ── Test check_stock ─────────────────────────────────────────────

class TestCheckStock:

    def test_check_stock_existing(self):
        inputs = {"item_name": "MacBook Air M1"}
        output = json.loads(check_stock(**inputs))
        print_io("check_stock → sản phẩm có sẵn", inputs, output)
        assert output["stock"] == 15

    def test_check_stock_unknown(self):
        inputs = {"item_name": "Alienware"}
        output = json.loads(check_stock(**inputs))
        print_io("check_stock → sản phẩm lạ", inputs, output)
        assert "Liên hệ shop" in output["stock"]


# ── Test check_price ─────────────────────────────────────────────

class TestCheckPrice:

    def test_check_price_existing(self):
        inputs = {"item_name": "MacBook Air M1"}
        output = json.loads(check_price(**inputs))
        print_io("check_price → sản phẩm có sẵn", inputs, output)
        assert "18.500.000" in output["price"]

    def test_check_price_unknown(self):
        inputs = {"item_name": "Alienware"}
        output = json.loads(check_price(**inputs))
        print_io("check_price → sản phẩm lạ", inputs, output)
        assert "vui lòng liên hệ" in output["price"]


# ── Test Registry ───────────────────────────────────────────────

def test_laptop_tools_config():
    assert len(LAPTOP_TOOLS_CONFIG) == 5
    for tool in LAPTOP_TOOLS_CONFIG:
        assert "name" in tool
        assert "description" in tool
        assert "function" in tool
        assert callable(tool["function"])


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])