from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from google.cloud import storage
import joblib
import os

app = FastAPI()

# Đọc tên bucket từ biến môi trường (được đặt trong systemd service)
GCS_BUCKET = os.environ.get("GCS_BUCKET")
GCS_MODEL_KEY = "models/latest/model.pkl"
MODEL_PATH = os.path.expanduser("~/models/model.pkl")


def download_model():
    """Tải file model.pkl từ GCS về máy khi server khởi động."""
    if not GCS_BUCKET:
        print("Lỗi: Biến môi trường GCS_BUCKET chưa được thiết lập.")
        return

    # Đảm bảo thư mục lưu model tồn tại
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

    # 2.6.1: Tạo một storage.Client()
    client = storage.Client()
    # 2.6.2: Lấy bucket
    bucket = client.bucket(GCS_BUCKET)
    # 2.6.3: Lấy blob
    blob = bucket.blob(GCS_MODEL_KEY)
    
    # 2.6.4: Tải file xuống
    print(f"Đang tải model từ gs://{GCS_BUCKET}/{GCS_MODEL_KEY}...")
    blob.download_to_filename(MODEL_PATH)
    
    # 2.6.5: In thông báo thành công
    print(f"Đã tải model về {MODEL_PATH}")


# Gọi hàm này khi module được import (chạy khi server khởi động)
try:
    download_model()
    model = joblib.load(MODEL_PATH)
except Exception as e:
    print(f"Cảnh báo: Không thể tải hoặc load model: {e}")
    model = None


class PredictRequest(BaseModel):
    features: list[float]


@app.get("/health")
def health():
    """Endpoint kiểm tra sức khỏe server."""
    # 2.6.6: Trả về dict {"status": "ok"}
    return {"status": "ok"}


@app.post("/predict")
def predict(req: PredictRequest):
    """
    Endpoint suy luận.
    Đầu vào: JSON {"features": [f1, f2, ..., f12]}
    Đầu ra:  JSON {"prediction": <0|1|2>, "label": <"thấp"|"trung_bình"|"cao">}
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model is not loaded")

    # 2.6.7: Kiểm tra số lượng đặc trưng
    if len(req.features) != 12:
        raise HTTPException(status_code=400, detail="Expected 12 features (wine quality)")

    # 2.6.8: Dự đoán
    prediction = int(model.predict([req.features])[0])

    # 2.6.9: Trả về kết quả và nhãn
    labels = {0: "thấp", 1: "trung bình", 2: "cao"}
    return {
        "prediction": prediction,
        "label": labels.get(prediction, "không xác định")
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
