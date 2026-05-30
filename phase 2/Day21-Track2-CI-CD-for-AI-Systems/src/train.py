import mlflow
import mlflow.sklearn
import pandas as pd
import yaml
import json
import joblib
import os
import sys
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score

# Hỗ trợ in tiếng Việt ra console trên Windows (Python >= 3.7)
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        # Đối với các môi trường cũ hơn hoặc console không hỗ trợ reconfigure
        pass

# Cấu hình MLflow từ biến môi trường nếu có
# MLFLOW_TRACKING_URI thường được set là sqlite:///mlflow.db
tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
mlflow.set_tracking_uri(tracking_uri)

# Tên thí nghiệm trên MLflow
experiment_name = os.getenv("MLFLOW_EXPERIMENT_NAME", "Default_Experiment")
mlflow.set_experiment(experiment_name)

# Ngưỡng đánh giá tối thiểu (không bắt buộc dùng trong script này nhưng có thể dùng để log cảnh báo)
EVAL_THRESHOLD = 0.70


def train(
    params: dict,
    data_path: str = None,
    eval_path: str = None,
) -> float:
    """
    Huấn luyện mô hình RandomForest và ghi nhận kết quả vào MLflow.

    Tham số:
        params (dict): Chứa các siêu tham số như n_estimators, max_depth...
        data_path (str): Đường dẫn tới file CSV dữ liệu huấn luyện.
        eval_path (str): Đường dẫn tới file CSV dữ liệu đánh giá.

    Trả về:
        acc (float): Độ chính xác (accuracy) đạt được trên tập đánh giá.
    """

    # Ưu tiên lấy đường dẫn từ đối tham số, nếu không có thì lấy từ biến môi trường, cuối cùng là mặc định
    data_path = data_path or os.getenv("DATA_TRAIN_PATH", "data/train_phase1.csv")
    eval_path = eval_path or os.getenv("DATA_EVAL_PATH", "data/eval.csv")

    # 1. Đọc dữ liệu từ các file CSV
    print(f"Đang tải dữ liệu từ {data_path} và {eval_path}...")
    try:
        df_train = pd.read_csv(data_path)
        df_eval = pd.read_csv(eval_path)
    except FileNotFoundError as e:
        print(f"Lỗi: Không tìm thấy file dữ liệu tại {e.filename}")
        raise

    # 2. Tách đặc trưng (features) và nhãn (target)
    # Giả định cột nhãn có tên là "target"
    X_train = df_train.drop(columns=["target"])
    y_train = df_train["target"]
    
    X_eval = df_eval.drop(columns=["target"])
    y_eval = df_eval["target"]

    # 3. Bắt đầu một phiên (run) trên MLflow để theo dõi thí nghiệm
    # run_name có thể được set qua biến môi trường để dễ phân biệt
    run_name = os.getenv("MLFLOW_RUN_NAME", "Local_Training")
    
    with mlflow.start_run(run_name=run_name):
        print(f"Đang huấn luyện mô hình (Run: {run_name}) với các tham số:", params)
        
        # 4. Ghi nhận các siêu tham số vào MLflow
        mlflow.log_params(params)

        # 5. Khởi tạo và huấn luyện mô hình RandomForestClassifier
        # random_state=42 giúp kết quả ổn định giữa các lần chạy
        model = RandomForestClassifier(**params, random_state=42)
        model.fit(X_train, y_train)

        # 6. Dự đoán trên tập đánh giá và tính toán các chỉ số hiệu năng
        preds = model.predict(X_eval)
        acc = accuracy_score(y_eval, preds)
        f1 = f1_score(y_eval, preds, average="weighted")

        # 7. Ghi nhận các chỉ số (metrics) vào MLflow
        mlflow.log_metric("accuracy", acc)
        mlflow.log_metric("f1_score", f1)
        
        # 8. Log mô hình trực tiếp vào MLflow Artifacts
        mlflow.sklearn.log_model(model, "model")

        # 9. In kết quả ra console
        print(f"Kết quả huấn luyện -> Accuracy: {acc:.4f} | F1: {f1:.4f}")

        # 10. Lưu các chỉ số ra file cục bộ outputs/metrics.json
        # Bước này quan trọng để CI/CD (GitHub Actions) có thể đọc kết quả sau này
        os.makedirs("outputs", exist_ok=True)
        with open("outputs/metrics.json", "w", encoding="utf-8") as f:
            json.dump({"accuracy": acc, "f1_score": f1}, f, indent=4)
        print("Đã lưu metrics vào outputs/metrics.json")

        # 11. Lưu file mô hình cục bộ vào models/model.pkl
        os.makedirs("models", exist_ok=True)
        joblib.dump(model, "models/model.pkl")
        print("Đã lưu mô hình vào models/model.pkl")

    # 12. Trả về độ chính xác
    return acc


if __name__ == "__main__":
    # Đọc cấu hình siêu tham số từ file params.yaml
    try:
        with open("params.yaml", "r", encoding="utf-8") as f:
            params = yaml.safe_load(f)
        
        # Gọi hàm huấn luyện
        train(params)
    except FileNotFoundError:
        print("Lỗi: Không tìm thấy file params.yaml. Vui lòng kiểm tra lại.")
    except Exception as e:
        print(f"Đã xảy ra lỗi trong quá trình huấn luyện: {e}")

