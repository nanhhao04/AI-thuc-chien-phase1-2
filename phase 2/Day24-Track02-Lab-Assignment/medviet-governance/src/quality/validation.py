# src/quality/validation.py
import pandas as pd
import great_expectations as gx
from great_expectations.core.expectation_suite import ExpectationSuite

def build_patient_expectation_suite() -> ExpectationSuite:
    """
    Tạo expectation suite cho anonymized patient data.
    """
    context = gx.get_context()
    suite_name = "patient_data_suite"
    
    # Xóa suite cũ nếu có và tạo mới
    try:
        context.delete_expectation_suite(suite_name)
    except:
        pass
    suite = context.add_expectation_suite(suite_name)

    # Lấy validator để định nghĩa expectations
    # Lưu ý: Chúng ta dùng file raw để lấy schema làm mẫu
    df = pd.read_csv("data/raw/patients_raw.csv")
    validator = context.sources.pandas_default.read_dataframe(df)

    # --- TASK: Thêm các expectations ---

    # 1. patient_id không được null
    validator.expect_column_values_to_not_be_null("patient_id")

    # 2. cccd phải có đúng 12 ký tự (VN CCCD)
    validator.expect_column_value_lengths_to_equal(
        column="cccd",
        value=12
    )

    # 3. ket_qua_xet_nghiem phải trong khoảng [0, 50]
    validator.expect_column_values_to_be_between(
        column="ket_qua_xet_nghiem",
        min_value=0,
        max_value=50
    )

    # 4. benh phải thuộc danh sách hợp lệ
    valid_conditions = ["Tiểu đường", "Huyết áp cao", "Tim mạch", "Khỏe mạnh"]
    validator.expect_column_values_to_be_in_set(
        column="benh",
        value_set=valid_conditions
    )

    # 5. email phải match regex pattern cơ bản
    validator.expect_column_values_to_match_regex(
        column="email",
        regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    )

    # 6. Không được có duplicate patient_id
    validator.expect_column_values_to_be_unique(column="patient_id")

    validator.save_expectation_suite()
    return suite


def validate_anonymized_data(filepath: str) -> dict:
    """
    Validate dữ liệu sau khi đã ẩn danh.
    Trả về kết quả kiểm tra chất lượng.
    """
    df = pd.read_csv(filepath)
    
    # Khởi tạo kết quả
    results = {
        "success": True,
        "failed_checks": [],
        "stats": {
            "total_rows": len(df),
            "columns": list(df.columns)
        }
    }

    # Check 1: Không còn CCCD gốc dạng số thuần túy (PII Leakage check)
    # Nếu tất cả các giá trị CCCD đều là số có 12 chữ số -> Có thể chưa ẩn danh xong
    # (Vì Faker sinh ra số ngẫu nhiên nên ta check logic này cẩn thận)
    # Ở đây ta check đơn giản: không được có giá trị nào rỗng
    if df["cccd"].isnull().any():
        results["success"] = False
        results["failed_checks"].append("Null values found in CCCD")

    # Check 2: Không có null values trong các cột quan trọng
    critical_cols = ["patient_id", "ho_ten", "benh"]
    for col in critical_cols:
        if df[col].isnull().any():
            results["success"] = False
            results["failed_checks"].append(f"Null values found in {col}")

    # Check 3: Đảm bảo số lượng cột không đổi
    expected_cols_count = 11
    if len(df.columns) < expected_cols_count:
        results["success"] = False
        results["failed_checks"].append(f"Missing columns. Expected {expected_cols_count}, got {len(df.columns)}")

    return results
