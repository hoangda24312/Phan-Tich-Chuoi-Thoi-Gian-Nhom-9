import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from statsmodels.tsa.stattools import acf, pacf
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

# 1. Tải và xem trước dữ liệu
file_csv = "airline-passengers.csv"
if not os.path.exists(file_csv):      # chưa có file thì tải về và lưu
    url = "https://raw.githubusercontent.com/jbrownlee/Datasets/master/airline-passengers.csv"
    pd.read_csv(url).to_csv(file_csv, index=False)
    print("Đã lưu file:", os.path.abspath(file_csv))

df = pd.read_csv(file_csv, parse_dates=["Month"], index_col="Month")
df = df.asfreq("MS")          # tần suất tháng
print(df.head())
df.info()
df.plot(figsize=(12, 4), title="AirPassengers 1949-1960", legend=False)
plt.ylabel("Hành khách (nghìn)")
plt.tight_layout(); plt.show()

# 2. ACF, PACF đến 40 lags
y = df["Passengers"]
a = acf(y, nlags=40)
p = pacf(y, nlags=40, method="ywm")
print(pd.DataFrame({"ACF": a, "PACF": p}).round(3).to_string())
print("Ngưỡng 95% xấp xỉ:", round(1.96 / np.sqrt(len(y)), 3))

fig, ax = plt.subplots(2, 1, figsize=(12, 7))
plot_acf(y, lags=40, ax=ax[0])
plot_pacf(y, lags=40, method="ywm", ax=ax[1])
plt.tight_layout(); plt.show()

# Kiểm tra thêm: khử xu hướng để thấy rõ mùa vụ
d = np.log(y).diff().dropna()
plot_acf(d, lags=40, title="ACF sau log + sai phân bậc 1")
plt.tight_layout(); plt.show()
print("ACF sai phân, lag 1/6/12/24/36:", acf(d, nlags=40)[[1, 6, 12, 24, 36]].round(3))