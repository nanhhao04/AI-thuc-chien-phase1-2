import os
import sys
import json
import pytest

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.tool.tools import (
    search_google, 
    get_user_location, 
    search_laptop_shop, 
    check_stock, 
    check_price, 
    LAPTOP_TOOLS_CONFIG
)

def test_search_google():
    result = search_google("laptop gaming")
    data = json.loads(result)
    assert isinstance(data, list)
    assert len(data) > 0
    # Check if logic or fallback works
    if "snippet" in data[0]:
        assert "laptop" in data[0]["snippet"].lower() or "kết quả" in data[0]["snippet"].lower()

def test_get_user_location():
    result = get_user_location()
    assert result == "Quận 1, TP. Hồ Chí Minh"

def test_search_laptop_shop():
    result = search_laptop_shop("Quận 7")
    assert "shop tại Quận 7" in result
    assert "Phong Vũ, FPT Shop, CellphoneS" in result

def test_check_stock():
    # Test valid item
    result = check_stock("macbook air m1")
    data = json.loads(result)
    assert data["item"] == "macbook air m1"
    assert data["stock"] == 15
    
    # Test unknown item
    result = check_stock("alienware")
    data = json.loads(result)
    assert "Liên hệ shop" in data["stock"]

def test_check_price():
    # Test valid item
    result = check_price("macbook air m1")
    data = json.loads(result)
    assert data["item"] == "macbook air m1"
    assert "18.500.000" in data["price"]
    
    # Test unknown item
    result = check_price("alienware")
    data = json.loads(result)
    assert "vui lòng liên hệ" in data["price"]

def test_laptop_tools_config():
    assert len(LAPTOP_TOOLS_CONFIG) == 5
    tool_names = [t["name"] for t in LAPTOP_TOOLS_CONFIG]
    expected_names = ["SearchGoogle", "GetUserLocation", "SearchLaptopShop", "CheckStock", "CheckPrice"]
    for name in expected_names:
        assert name in tool_names

if __name__ == "__main__":
    # If running as a script
    pytest.main([__file__])
