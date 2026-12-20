"""
Bài tập thực hành chương 2 - Bài tập 5: Trực quan hóa dữ liệu chuỗi thời gian
Nguồn dữ liệu chung: data/AirPassengers.csv

Trình tự thực hiện:
1. Vẽ line chart toàn bộ chuỗi.
2. Vẽ rolling mean (window=12) và rolling std.
3. Vẽ seasonal plot theo tháng.
4. Vẽ heatmap seasonality (month x year).
5. Tổng hợp số liệu phục vụ kết luận: xu hướng chung, mùa vụ nổi bật, bất thường (nếu có).
"""

from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


# Thiết lập giao diện biểu đồ rõ ràng, hỗ trợ tốt tiếng Việt (DejaVu Sans)
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False
sns.set_theme(style="whitegrid", font="DejaVu Sans")

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
FIGURES_DIR = BASE_DIR / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def resolve_data_path() -> Path:
    candidates = [
        PROJECT_ROOT / "data" / "AirPassengers.csv",
        BASE_DIR / "AirPassengers.csv",
        Path("data/AirPassengers.csv"),
        Path("AirPassengers.csv"),
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(
        "Không tìm thấy AirPassengers.csv. "
        "Hãy đặt file vào thư mục data/AirPassengers.csv ở gốc repository."
    )


def load_data(data_path: Path) -> pd.DataFrame:
    df = pd.read_csv(data_path)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    return df


def print_data_overview(df: pd.DataFrame, data_path: Path) -> None:
    print("=" * 72)
    print("TỔNG QUAN DỮ LIỆU AIRPASSENGERS")
    print("=" * 72)
    print(f"Đường dẫn dữ liệu : {data_path}")
    print(f"Số dòng / cột     : {df.shape[0]} dòng, {df.shape[1]} cột (gốc: date, value)")
    print(f"Khoảng thời gian  : {df['date'].min().date()} -> {df['date'].max().date()}")
    print(f"Giá trị thiếu     : {df[['date', 'value']].isna().sum().to_dict()}")
    print(f"Dòng trùng date   : {df['date'].duplicated().sum()}")
    print(
        f"Kiểm tra tần suất : {pd.infer_freq(df['date'])} "
        f"(số tháng liên tục kỳ vọng: {(df['year'].max() - df['year'].min() + 1) * 12})"
    )
    print("\nThống kê mô tả cột value:")
    print(df["value"].describe().round(2).to_string())
    print()


def plot_1_line_chart(df: pd.DataFrame) -> None:
    """Bước 1: Vẽ line chart toàn bộ chuỗi."""
    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.plot(
        df["date"],
        df["value"],
        color="#1f77b4",
        linewidth=2,
        marker="o",
        markersize=3,
        label="Số lượng hành khách",
    )

    # Đánh dấu giá trị nhỏ nhất và lớn nhất
    idx_min = df["value"].idxmin()
    idx_max = df["value"].idxmax()
    ax.scatter(df.loc[idx_min, "date"], df.loc[idx_min, "value"], color="#2ca02c", s=70, zorder=5)
    ax.annotate(
        f"Min: {df.loc[idx_min, 'value']} ({df.loc[idx_min, 'date'].strftime('%Y-%m')})",
        xy=(df.loc[idx_min, "date"], df.loc[idx_min, "value"]),
        xytext=(18, -10),
        textcoords="offset points",
        fontsize=9,
        color="#1b6e1b",
        arrowprops=dict(arrowstyle="->", color="#2ca02c", lw=1),
    )

    ax.scatter(df.loc[idx_max, "date"], df.loc[idx_max, "value"], color="#d62728", s=70, zorder=5)
    ax.annotate(
        f"Max: {df.loc[idx_max, 'value']} ({df.loc[idx_max, 'date'].strftime('%Y-%m')})",
        xy=(df.loc[idx_max, "date"], df.loc[idx_max, "value"]),
        xytext=(-135, -6),
        textcoords="offset points",
        fontsize=9,
        color="#a31c1c",
        arrowprops=dict(arrowstyle="->", color="#d62728", lw=1),
    )

    ax.set_ylim(75, 660)

    ax.set_title("Bước 1: Line Chart toàn bộ chuỗi AirPassengers (1949 - 1960)", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Thời gian (Năm)", fontsize=11)
    ax.set_ylabel("Số lượng hành khách (nghìn người)", fontsize=11)
    ax.xaxis.set_major_locator(mdates.YearLocator(1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.legend(loc="upper left")
    fig.tight_layout()
    out_path = FIGURES_DIR / "01_line_chart_toan_bo_chuoi.png"
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"[Bước 1] Đã lưu: {out_path}")


def plot_2_rolling_stats(df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """Bước 2: Vẽ rolling mean (window=12) và rolling std."""
    rolling_mean = df["value"].rolling(window=12).mean()
    rolling_std = df["value"].rolling(window=12).std()

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})

    # Đồ thị trên: Dữ liệu gốc + Rolling Mean + Dải +/- Rolling Std
    ax1.plot(df["date"], df["value"], color="#7faed4", linewidth=1.4, label="Chuỗi gốc (Original)")
    ax1.plot(df["date"], rolling_mean, color="#d62728", linewidth=2.3, label="Rolling Mean (window=12)")
    ax1.fill_between(
        df["date"],
        rolling_mean - rolling_std,
        rolling_mean + rolling_std,
        color="#d62728",
        alpha=0.12,
        label="Rolling Mean ± 1 Rolling Std",
    )
    ax1.set_title("Bước 2: Rolling Mean (window=12) và Rolling Std của AirPassengers", fontsize=14, fontweight="bold", pad=12)
    ax1.set_ylabel("Số lượng hành khách (nghìn người)", fontsize=11)
    ax1.legend(loc="upper left")

    # Đồ thị dưới: Rolling Std tách riêng để quan sát rõ độ biến động tăng dần
    ax2.plot(df["date"], rolling_std, color="#2b2b2b", linewidth=2, label="Rolling Std (window=12)")
    ax2.fill_between(df["date"], 0, rolling_std, color="#2b2b2b", alpha=0.08)
    ax2.set_xlabel("Thời gian (Năm)", fontsize=11)
    ax2.set_ylabel("Độ lệch chuẩn trượt", fontsize=11)
    ax2.xaxis.set_major_locator(mdates.YearLocator(1))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax2.legend(loc="upper left")

    fig.tight_layout()
    out_path = FIGURES_DIR / "02_rolling_mean_std_window12.png"
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"[Bước 2] Đã lưu: {out_path}")
    return rolling_mean, rolling_std


def plot_3_seasonal_plot(df: pd.DataFrame) -> None:
    """Bước 3: Vẽ seasonal plot theo tháng."""
    month_labels = [f"T{m}" for m in range(1, 13)]
    years = sorted(df["year"].unique())
    palette = sns.color_palette("viridis", n_colors=len(years))

    fig, ax = plt.subplots(figsize=(12, 6))
    end_labels = []
    for year, color in zip(years, palette):
        sub = df[df["year"] == year].sort_values("month")
        ax.plot(
            sub["month"],
            sub["value"],
            marker="o",
            markersize=4,
            linewidth=1.8,
            color=color,
            label=str(year),
        )
        end_labels.append((sub["value"].iloc[-1], str(year), color))

    # Tránh chồng nhãn năm ở bên phải tháng 12 (ví dụ: 1957=336 & 1958=337, 1952=194 & 1953=201)
    end_labels.sort(key=lambda item: item[0])
    min_gap = 16
    placed_ys = []
    for y_val, _, _ in end_labels:
        if not placed_ys:
            placed_ys.append(float(y_val))
        else:
            placed_ys.append(max(float(y_val), placed_ys[-1] + min_gap))
    for (_, year_str, color), y_text in zip(end_labels, placed_ys):
        ax.text(
            12.14,
            y_text,
            year_str,
            fontsize=8.5,
            color=color,
            va="center",
        )

    # Đường trung bình theo từng tháng qua tất cả các năm
    monthly_mean = df.groupby("month")["value"].mean()
    ax.plot(
        monthly_mean.index,
        monthly_mean.values,
        color="black",
        linestyle="--",
        linewidth=2.2,
        label="Trung bình các năm",
    )

    ax.set_title("Bước 3: Seasonal Plot theo tháng (1949 - 1960)", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Tháng trong năm", fontsize=11)
    ax.set_ylabel("Số lượng hành khách (nghìn người)", fontsize=11)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(month_labels)
    ax.set_xlim(0.7, 12.85)
    ax.legend(title="Năm", bbox_to_anchor=(1.02, 1), loc="upper left", frameon=True)

    fig.tight_layout()
    out_path = FIGURES_DIR / "03_seasonal_plot_theo_thang.png"
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"[Bước 3] Đã lưu: {out_path}")


def plot_4_heatmap(df: pd.DataFrame) -> pd.DataFrame:
    """Bước 4: Vẽ heatmap seasonality (month x year)."""
    pivot = df.pivot(index="month", columns="year", values="value").sort_index()
    pivot.index = [f"Tháng {m:02d}" for m in pivot.index]

    fig, ax = plt.subplots(figsize=(13, 6.8))
    sns.heatmap(
        pivot,
        annot=True,
        fmt="d",
        cmap="YlOrRd",
        linewidths=0.5,
        linecolor="white",
        cbar_kws={"label": "Số lượng hành khách (nghìn người)"},
        ax=ax,
    )
    ax.set_title("Bước 4: Heatmap Seasonality (Month × Year) - AirPassengers", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Năm", fontsize=11, labelpad=8)
    ax.set_ylabel("Tháng", fontsize=11, labelpad=12)
    plt.yticks(rotation=0)

    fig.tight_layout()
    out_path = FIGURES_DIR / "04_heatmap_seasonality_month_year.png"
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"[Bước 4] Đã lưu: {out_path}")
    return pivot


def print_analysis_summary(df: pd.DataFrame, rolling_mean: pd.Series, rolling_std: pd.Series) -> None:
    """Bước 5: Tổng hợp số liệu phục vụ kết luận."""
    print("\n" + "=" * 72)
    print("SỐ LIỆU ĐỊNH LƯỢNG PHỤC VỤ KẾT LUẬN (BƯỚC 5)")
    print("=" * 72)

    # 1. Xu hướng chung
    yearly = df.groupby("year")["value"].agg(["mean", "min", "max", "sum", "std"])
    yearly["range"] = yearly["max"] - yearly["min"]
    yearly["yoy_pct"] = yearly["sum"].pct_change() * 100
    print("\n1) Thống kê theo năm (xu hướng & biên độ mùa vụ):")
    print(yearly.round(2).to_string())

    total_growth = (yearly["sum"].iloc[-1] / yearly["sum"].iloc[0] - 1) * 100
    cagr = ((yearly["sum"].iloc[-1] / yearly["sum"].iloc[0]) ** (1 / (len(yearly) - 1)) - 1) * 100
    print(f"\n- Tổng lượt khách năm 1949: {yearly['sum'].iloc[0]:,.0f} nghìn")
    print(f"- Tổng lượt khách năm 1960: {yearly['sum'].iloc[-1]:,.0f} nghìn")
    print(f"- Tăng trưởng giai đoạn 1949-1960: +{total_growth:.2f}% (gấp {yearly['sum'].iloc[-1] / yearly['sum'].iloc[0]:.2f} lần), CAGR: {cagr:.2f}%/năm")
    print(f"- Rolling Mean (window=12): từ {rolling_mean.dropna().iloc[0]:.2f} ({df.loc[rolling_mean.first_valid_index(), 'date'].strftime('%Y-%m')}) lên {rolling_mean.dropna().iloc[-1]:.2f} ({df.loc[rolling_mean.last_valid_index(), 'date'].strftime('%Y-%m')})")
    print(f"- Rolling Std  (window=12): từ {rolling_std.dropna().iloc[0]:.2f} ({df.loc[rolling_std.first_valid_index(), 'date'].strftime('%Y-%m')}) lên {rolling_std.dropna().iloc[-1]:.2f} ({df.loc[rolling_std.last_valid_index(), 'date'].strftime('%Y-%m')}) (cao nhất: {rolling_std.max():.2f} tại {df.loc[rolling_std.idxmax(), 'date'].strftime('%Y-%m')})")

    # 2. Mùa vụ nổi bật
    monthly_stats = df.groupby("month")["value"].agg(["mean", "min", "max", "std"])
    monthly_stats["pct_vs_overall"] = (monthly_stats["mean"] / df["value"].mean() - 1) * 100
    print("\n2) Thống kê theo tháng (mùa vụ):")
    print(monthly_stats.round(2).to_string())

    # Tháng cao nhất / thấp nhất từng năm
    peak_months = df.loc[df.groupby("year")["value"].idxmax()][["year", "month", "value"]]
    trough_months = df.loc[df.groupby("year")["value"].idxmin()][["year", "month", "value"]]
    print("\n- Tháng đạt đỉnh từng năm (value_counts):")
    print(peak_months["month"].value_counts().sort_index().to_dict())
    print("  Chi tiết đỉnh:", [(int(r.year), int(r.month), int(r.value)) for r in peak_months.itertuples()])
    print("- Tháng chạm đáy từng năm (value_counts):")
    print(trough_months["month"].value_counts().sort_index().to_dict())
    print("  Chi tiết đáy:", [(int(r.year), int(r.month), int(r.value)) for r in trough_months.itertuples()])

    # 3. Kiểm tra bất thường
    print("\n3) Kiểm tra bất thường (outliers / đột biến):")
    q1, q3 = df["value"].quantile([0.25, 0.75])
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    iqr_outliers = df[(df["value"] < lower) | (df["value"] > upper)]
    print(f"- Ngưỡng IQR trên chuỗi gốc: [{lower:.2f}, {upper:.2f}] -> số điểm ngoài ngưỡng: {len(iqr_outliers)}")

    z_scores = (df["value"] - df["value"].mean()) / df["value"].std()
    z_outliers = df[z_scores.abs() > 3]
    print(f"- Điểm có |Z-score| > 3 trên chuỗi gốc: {len(z_outliers)}")

    # Kiểm tra tăng trưởng cùng kỳ năm trước (YoY%) từng tháng
    df_check = df.copy()
    df_check["yoy_month_pct"] = df_check["value"].pct_change(12) * 100
    yoy_valid = df_check.dropna(subset=["yoy_month_pct"]).copy()
    yoy_mean = yoy_valid["yoy_month_pct"].mean()
    yoy_std = yoy_valid["yoy_month_pct"].std()
    yoy_valid["yoy_z"] = (yoy_valid["yoy_month_pct"] - yoy_mean) / yoy_std
    yoy_extreme = yoy_valid[yoy_valid["yoy_z"].abs() > 2]
    print(f"- Tăng trưởng YoY từng tháng: TB={yoy_mean:.2f}%, SD={yoy_std:.2f}%, min={yoy_valid['yoy_month_pct'].min():.2f}%, max={yoy_valid['yoy_month_pct'].max():.2f}%")
    if len(yoy_extreme) > 0:
        print("  Các tháng có YoY% lệch > 2 SD so với trung bình:")
        for r in yoy_extreme.itertuples():
            print(f"    {r.date.strftime('%Y-%m')}: value={r.value}, YoY={r.yoy_month_pct:+.2f}% (z={r.yoy_z:+.2f})")

    # Điểm đáng chú ý khi tháng sau giảm mạnh bất thường hoặc tăng nhẹ khác thường
    neg_yoy = yoy_valid[yoy_valid["yoy_month_pct"] < 0]
    print(f"- Số tháng có tăng trưởng YoY âm (giảm so với cùng kỳ năm trước): {len(neg_yoy)}")
    if len(neg_yoy) > 0:
        for r in neg_yoy.itertuples():
            print(f"    {r.date.strftime('%Y-%m')}: value={r.value}, YoY={r.yoy_month_pct:+.2f}%")

    # So sánh tháng 12 với tháng 1 năm sau (đảo chiều nhẹ)
    print("\n- Tháng có độ lệch chuẩn trượt giảm cục bộ / giai đoạn chững lại đáng chú ý: năm 1958")
    sub_57_59 = yearly.loc[[1957, 1958, 1959], ["mean", "sum", "yoy_pct", "min", "max"]]
    print(sub_57_59.round(2).to_string())

    # Tỷ lệ đỉnh / đáy từng năm
    print("\n- Tỷ lệ Max/Min trong năm (đánh giá mùa vụ nhân - multiplicative):")
    for y, row in yearly.iterrows():
        print(f"    {y}: min={row['min']:.0f}, max={row['max']:.0f}, biên độ={row['range']:.0f}, tỷ lệ max/min={row['max']/row['min']:.2f}")

    # Kiểm tra tháng 1960-08 vs 1960-07 (điểm đổi đỉnh so với 1958/1959)
    print("\n- Đỉnh mùa hè các năm cuối:")
    print(df[(df["year"] >= 1957) & (df["month"].isin([6, 7, 8, 9]))].pivot(index="year", columns="month", values="value").to_string())
    print("\n- Kiểm tra các năm tháng 7 > tháng 8 hay ngược lại:")
    p78 = df[df["month"].isin([7, 8])].pivot(index="year", columns="month", values="value")
    p78["diff_7_minus_8"] = p78[7] - p78[8]
    print(p78.to_string())


def main() -> None:
    data_path = resolve_data_path()
    df = load_data(data_path)
    print_data_overview(df, data_path)
    plot_1_line_chart(df)
    rolling_mean, rolling_std = plot_2_rolling_stats(df)
    plot_3_seasonal_plot(df)
    plot_4_heatmap(df)
    print_analysis_summary(df, rolling_mean, rolling_std)


if __name__ == "__main__":
    main()
