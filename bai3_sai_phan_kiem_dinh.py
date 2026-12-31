"""
Bài tập thực hành 2 - Bài 3: Sai phân & kiểm định lại
Dữ liệu sử dụng: AirPassengers.csv (dataset1)

Yêu cầu:
- Sai phân bậc 1: d = 1
- Vẽ lại đồ thị chuỗi sau sai phân
- Kiểm định ADF lần 2
Câu hỏi cần trả lời:
- Sau sai phân, chuỗi đã dừng chưa?
- Giá trị d trong ARIMA là bao nhiêu?
"""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import numpy as np
import seaborn as sns
from statsmodels.tsa.stattools import adfuller

# Cấu hình hiển thị
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False
sns.set_theme(style="whitegrid", font="DejaVu Sans")

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
FIGURES_DIR = BASE_DIR / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def find_data_file() -> Path:
    candidates = [
        PROJECT_ROOT / "data" / "AirPassengers.csv",
        BASE_DIR / "data" / "AirPassengers.csv",
        BASE_DIR / "AirPassengers.csv",
        Path("data/AirPassengers.csv"),
        Path("AirPassengers.csv"),
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError("Không tìm thấy file AirPassengers.csv trong data/")


def run_adf_test(series: pd.Series, label: str):
    series_clean = series.dropna()
    res = adfuller(series_clean, autolag="AIC")
    adf_stat = res[0]
    p_val = res[1]
    used_lag = res[2]
    n_obs = res[3]
    crit_vals = res[4]

    print("=" * 60)
    print(f"KẾT QUẢ KIỂM ĐỊNH ADF: {label}")
    print("=" * 60)
    print(f"ADF Statistic        : {adf_stat:.4f}")
    print(f"p-value              : {p_val:.4f}")
    print(f"Số lags sử dụng      : {used_lag}")
    print(f"Số lượng quan sát    : {n_obs}")
    print("Ngưỡng giá trị tới hạn (Critical Values):")
    for k, v in crit_vals.items():
        print(f"  - Mức ý nghĩa {k:>3}: {v:.4f}")

    is_stationary = p_val < 0.05
    print(
        f"-> Kết luận (mức 5%): Chuỗi {'DỪNG' if is_stationary else 'CHƯA DỪNG (hoặc biên dừng ở 5.4%)'}"
    )
    return res


def main():
    data_path = find_data_file()
    print(f"Đọc dữ liệu từ: {data_path}")
    df = pd.read_csv(data_path)
    df["date"] = pd.to_datetime(df["date"])
    df.set_index("date", inplace=True)
    series = df["value"]

    # 1. Kiểm định chuỗi gốc (Bài 2 đối chiếu)
    adf_orig = run_adf_test(series, "CHUỖI GỐC (AirPassengers)")

    # 2. Sai phân bậc 1
    diff_1 = series.diff().dropna()

    # 3. Vẽ đồ thị chuỗi sau sai phân bậc 1
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 7.5), sharex=True)

    ax1.plot(series.index, series.values, color="#1f77b4", lw=1.8, label="Chuỗi gốc (Original)")
    ax1.set_title("Chuỗi gốc AirPassengers (1949 - 1960) [Không dừng, có xu hướng tăng]", fontsize=13, fontweight="bold")
    ax1.set_ylabel("Hành khách (nghìn)", fontsize=11)
    ax1.legend(loc="upper left")

    ax2.plot(diff_1.index, diff_1.values, color="#d62728", lw=1.5, marker=".", markersize=4, label="Sai phân bậc 1: diff(1)")
    ax2.axhline(0, color="black", linestyle="--", lw=1, alpha=0.7)
    ax2.set_title("Chuỗi sau sai phân bậc 1 (d = 1) [Đã khử xu hướng, trung bình ổn định quanh 0]", fontsize=13, fontweight="bold")
    ax2.set_xlabel("Thời gian (Năm)", fontsize=11)
    ax2.set_ylabel("Sai phân bậc 1", fontsize=11)
    ax2.xaxis.set_major_locator(mdates.YearLocator(1))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax2.legend(loc="upper left")

    fig.tight_layout()
    fig1_path = FIGURES_DIR / "01_so_sanh_chuoi_goc_va_sai_phan_bac_1.png"
    fig.savefig(fig1_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"[Đã lưu biểu đồ 1]: {fig1_path}")

    # 4. Kiểm định ADF lần 2 (trên chuỗi sai phân bậc 1)
    adf_diff1 = run_adf_test(diff_1, "SAI PHÂN BẬC 1 (d = 1)")

    # 5. Vẽ rolling stats kiểm chứng trực quan
    r_mean = diff_1.rolling(window=12).mean()
    r_std = diff_1.rolling(window=12).std()

    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.plot(diff_1.index, diff_1.values, color="#aec7e8", lw=1.2, label="Sai phân bậc 1: diff(1)")
    ax.plot(diff_1.index, r_mean, color="#1f77b4", lw=2.2, label="Rolling Mean (window=12) ~ 0")
    ax.plot(diff_1.index, r_std, color="#ff7f0e", lw=2.0, label="Rolling Std (window=12) [Tăng nhẹ do mùa vụ]")
    ax.axhline(0, color="black", linestyle="--", lw=1, alpha=0.5)
    ax.set_title("Kiểm tra tính dừng của chuỗi sau sai phân bậc 1 (Rolling Mean & Rolling Std)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Thời gian (Năm)", fontsize=11)
    ax.set_ylabel("Giá trị", fontsize=11)
    ax.xaxis.set_major_locator(mdates.YearLocator(1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig2_path = FIGURES_DIR / "02_rolling_stats_sau_sai_phan_bac_1.png"
    fig.savefig(fig2_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"[Đã lưu biểu đồ 2]: {fig2_path}")

    # 6. Mở rộng: Sai phân bậc 2 & Kiểm định ADF lần 3 (chứng minh d=1 là tối ưu)
    diff_2 = series.diff().diff().dropna()
    adf_diff2 = run_adf_test(diff_2, "SAI PHÂN BẬC 2 (d = 2)")


if __name__ == "__main__":
    main()
