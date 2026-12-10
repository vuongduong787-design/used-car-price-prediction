# GUI — Dự đoán giá ô tô cũ

Giải nén và chép **cả thư mục GUI** vào thư mục dự án, ví dụ `D:\MC\GUI`.

```text
MC/
├── car_price_prediction.ipynb
├── train.csv
├── test.csv
├── requirements.txt
└── GUI/
    ├── app.py
    ├── model_utils.py
    ├── car_price_model.joblib
    ├── car_price_options.json
    ├── requirements-gui.txt
    └── run_gui.bat
```

## Cài đặt lần đầu trên Windows

Mở PowerShell trong `D:\MC\GUI`. Dùng Python 3.11, ví dụ 3.11.9:

```powershell
python --version
python -m venv .venv-gui
.\.venv-gui\Scripts\python.exe -m pip install -r requirements-gui.txt
```

## Chạy

Nhấp đúp `run_gui.bat`, hoặc chạy:

```powershell
.\.venv-gui\Scripts\python.exe app.py
```

GUI có sẵn mô hình Random Forest được huấn luyện từ notebook và bộ dữ liệu của dự án. Chọn hãng, dòng xe, năm sản xuất, số km, hộp số, nhiên liệu và loại xe. Bấm **Dự đoán giá**. Các nút **Điền mẫu** và **Làm mới** giúp nhập dữ liệu thử hoặc xóa toàn bộ biểu mẫu; **Sao chép kết quả** chép giá vừa dự đoán.

Phím **Enter** sẽ chạy dự đoán; phím **Esc** sẽ làm mới biểu mẫu. Kết quả dùng đơn vị giá của dữ liệu nguồn.

GUI dùng môi trường và mô hình đóng gói riêng. Khi cập nhật dữ liệu trong notebook, cần xuất lại mô hình nếu muốn GUI phản ánh dữ liệu mới.
