import json
from pathlib import Path

import joblib
import numpy as np
import sklearn

MODEL_FILE = "car_price_model.joblib"
CONFIG_FILE = "car_price_options.json"


def to_price(log_price):
    return np.maximum(0, np.expm1(log_price))


def save_model(model, model_name, X, directory="."):
    directory = Path(directory)
    categorical_cols = ["transmission", "fuel_type", "Category"]
    cars = X.dropna(subset=["Manufacturer", "Model"])
    options = {
        "sklearn_version": sklearn.__version__,
        "model_name": model_name,
        "features": X.columns.tolist(),
        "models_by_manufacturer": {
            manufacturer: sorted(set(group["Model"]), key=str.casefold)
            for manufacturer, group in cars.groupby("Manufacturer")
        },
        "options": {
            column: sorted(X[column].dropna().unique().tolist(), key=str.casefold)
            for column in categorical_cols
        },
        "year_min": int(X["manufacturing_year"].min()),
        "year_max": int(X["manufacturing_year"].max()),
        "mileage_max": int(X["kms_driven"].max()),
    }
    joblib.dump(model, directory / MODEL_FILE, compress=3)
    (directory / CONFIG_FILE).write_text(
        json.dumps(options, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def load_model(directory):
    directory = Path(directory)
    model_file = directory / MODEL_FILE
    options_file = directory / CONFIG_FILE
    if not model_file.is_file() or not options_file.is_file():
        raise FileNotFoundError(
            "Thiếu file mô hình hoặc tệp cấu hình. Hãy giải nén lại đầy đủ thư mục GUI."
        )

    options = json.loads(options_file.read_text(encoding="utf-8"))
    if options["sklearn_version"] != sklearn.__version__:
        raise ValueError(
            f"Mô hình dùng scikit-learn {options['sklearn_version']}, "
            f"môi trường hiện dùng {sklearn.__version__}.\n"
            "Cài lại thư viện theo requirements-gui.txt trong thư mục GUI."
        )
    return joblib.load(model_file), options
