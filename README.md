# Du doan gia xe

Du an phan tich va du doan gia xe bang cac mo hinh hoi quy truyen thong. Notebook xu ly du lieu, truc quan hoa, xay dung pipeline tien xu ly va so sanh cac mo hinh bang cross-validation.

## Du lieu

- `train.csv`: tap du lieu huan luyen va kiem tra, gom cot `Price` la bien muc tieu.
- `test.csv`: tap du lieu dau vao cho du doan.
- `submission.csv`: file ket qua du doan mau voi cac cot `ID` va `Price`.
- `car_price_prediction.ipynb`: notebook chinh.

## Noi dung notebook

1. Doc va kiem tra du lieu.
2. Lam sach va xu ly gia tri thieu.
3. Phan tich bien va truc quan hoa.
4. Tach dac trung va bien muc tieu.
5. Ma hoa bien phan loai va chuan hoa du lieu.
6. Huan luyen Median Baseline, Linear Regression, Decision Tree va Random Forest.
7. Danh gia bang R2, MAE va RMSE.
8. Chon mo hinh tot nhat va tao du doan cho `test.csv`.

## Cai dat

Khuyen nghi su dung Python 3.11:

```powershell
cd D:\MC
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m ipykernel install --user --name mc-car-price --display-name "Python (MC Car Price)"
```

Neu PowerShell chan script kich hoat:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Chay notebook

Mo `car_price_prediction.ipynb` bang VS Code hoac Jupyter, chon kernel `Python (MC Car Price)`, roi chay tat ca cac cell theo thu tu.

Co the mo va chay notebook bang Jupyter dung voi terminal neu da cai Jupyter:

```powershell
python -m pip install jupyter
jupyter notebook
```

## Ket qua

Notebook so sanh cac mo hinh va tao file:

```text
submission.csv
```

File phai co du lieu cua moi dong trong `test.csv`, voi cot `ID` giong du lieu dau vao va cot `Price` la gia du doan.
