# src/pii/anonymizer.py
import pandas as pd
import hashlib
import random
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig
from faker import Faker
from .detector import build_vietnamese_analyzer, detect_pii

fake = Faker("vi_VN")

class MedVietAnonymizer:

    def __init__(self):
        self.analyzer = build_vietnamese_analyzer()
        self.anonymizer = AnonymizerEngine()

    def anonymize_text(self, text: str, strategy: str = "replace") -> str:
        """
        Anonymize text với strategy được chọn.

        Strategies:
        - "mask"    : Nguyen Van A → N****** V** A
        - "replace" : thay bằng fake data (dùng Faker)
        - "hash"    : SHA-256 one-way hash
        - "generalize": chỉ dùng cho tuổi/năm sinh
        """
        results = detect_pii(text, self.analyzer)
        if not results:
            return text

        operators = {}

        if strategy == "replace":
            operators = {
                "PERSON": OperatorConfig("replace", {"new_value": fake.name()}),
                "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": fake.email()}),
                "VN_CCCD": OperatorConfig("replace", {"new_value": "".join([str(random.randint(0,9)) for _ in range(12)])}),
                "VN_PHONE": OperatorConfig("replace", {"new_value": f"0{random.choice([3,5,7,8,9])}{random.randint(10000000, 99999999)}"}),
            }
        elif strategy == "mask":
            # Mặc định mask 10 ký tự bằng '*'
            operators = {
                "PERSON": OperatorConfig("mask", {"chars_to_mask": 10, "masking_char": "*", "from_end": True}),
                "EMAIL_ADDRESS": OperatorConfig("mask", {"chars_to_mask": 15, "masking_char": "*", "from_end": True}),
                "VN_CCCD": OperatorConfig("mask", {"chars_to_mask": 8, "masking_char": "*", "from_end": True}),
                "VN_PHONE": OperatorConfig("mask", {"chars_to_mask": 6, "masking_char": "*", "from_end": True}),
            }
        elif strategy == "hash":
            # Hash dùng SHA-256
            def hash_func(x):
                return hashlib.sha256(x.encode()).hexdigest()
            
            operators = {
                "PERSON": OperatorConfig("custom", {"lambda": hash_func}),
                "EMAIL_ADDRESS": OperatorConfig("custom", {"lambda": hash_func}),
                "VN_CCCD": OperatorConfig("custom", {"lambda": hash_func}),
                "VN_PHONE": OperatorConfig("custom", {"lambda": hash_func}),
            }

        anonymized = self.anonymizer.anonymize(
            text=text,
            analyzer_results=results,
            operators=operators
        )
        return anonymized.text

    def anonymize_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Anonymize toàn bộ DataFrame.
        - Cột text (ho_ten, dia_chi, email): dùng anonymize_text()
        - Cột cccd, so_dien_thoai: replace trực tiếp bằng fake data
        - Cột benh, ket_qua_xet_nghiem: GIỮ NGUYÊN (cần cho model training)
        - Cột patient_id: GIỮ NGUYÊN (pseudonym đã đủ an toàn)
        """
        df_anon = df.copy()

        # Xử lý các cột PII bằng anonymize_text
        df_anon["ho_ten"] = df_anon["ho_ten"].apply(lambda x: self.anonymize_text(str(x), strategy="replace"))
        df_anon["dia_chi"] = df_anon["dia_chi"].apply(lambda x: self.anonymize_text(str(x), strategy="replace"))
        df_anon["email"] = df_anon["email"].apply(lambda x: self.anonymize_text(str(x), strategy="replace"))

        # Replace trực tiếp cccd và so_dien_thoai
        df_anon["cccd"] = df_anon["cccd"].apply(lambda x: "".join([str(random.randint(0,9)) for _ in range(12)]))
        df_anon["so_dien_thoai"] = df_anon["so_dien_thoai"].apply(
            lambda x: f"0{random.choice([3,5,7,8,9])}{random.randint(10000000, 99999999)}"
        )

        return df_anon

    def calculate_detection_rate(self, 
                                  original_df: pd.DataFrame,
                                  pii_columns: list) -> float:
        """
        Tính % PII được detect thành công.
        Mục tiêu: > 95%
        """
        total = 0
        detected = 0

        for col in pii_columns:
            for value in original_df[col].astype(str):
                total += 1
                results = detect_pii(value, self.analyzer)
                if len(results) > 0:
                    detected += 1

        return detected / total if total > 0 else 0.0
