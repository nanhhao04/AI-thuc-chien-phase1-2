import json
from tools import search_google, LAPTOP_TOOLS_CONFIG, get_user_location, search_laptop_shop, check_stock, check_price

print("--- Testing Search ---")
res_search = search_google(query="laptop 20 triệu")
print(f"Search Result: {res_search[:200]}...")

print("\n--- Testing Location ---")
res_loc = get_user_location()
print(f"User Location: {res_loc}")

print("\n--- Testing Shop Search ---")
res_shop = search_laptop_shop("Quận 1, TP. Hồ Chí Minh")
print(f"Laptop Shops: {res_shop}")

print("\n--- Testing Stock ---")
res_stock = check_stock("MacBook Air M1")
print(f"Stock: {res_stock}")

print("\n--- Testing Price ---")
res_price = check_price("MacBook Air M1")
print(f"Price: {res_price}")

print("\n--- Tool Configuration Registry ---")
print(f"Registry name: LAPTOP_TOOLS_CONFIG")
for tool in LAPTOP_TOOLS_CONFIG:
    print(f"- {tool['name']}: {tool['description']}")
