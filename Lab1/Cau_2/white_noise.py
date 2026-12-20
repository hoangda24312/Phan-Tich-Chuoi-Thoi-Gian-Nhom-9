"""Bài tập 2: Kiểm tra white noise và đối chiếu với AirPassengers."""

import argparse
import csv
from pathlib import Path

import matplotlib
import numpy as np


SEED = 24
NOISE_SIZE = 1_000
MAX_LAG = 40
DATA_PATH = Path(__file__).resolve().parent.parent / "AirPassengers.csv"


def sample_acf(values, max_lag):
    """Tính ACF mẫu từ lag 1 đến max_lag, với mẫu số chung cho mọi lag."""
    centered = values - values.mean()
    # Phần tử giữa là tổng bình phương độ lệch. Chia cho nó để ACF(0) = 1.
    correlation = np.correlate(centered, centered, mode="full")
    lag_zero = len(centered) - 1
    return correlation[lag_zero + 1 : lag_zero + max_lag + 1] / correlation[lag_zero]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Lưu biểu đồ vào file thay vì mở cửa sổ.")
    args = parser.parse_args()

    if args.output is not None:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Cố định seed để cả nhóm tái lập được cùng một mẫu nhiễu trắng.
    rng = np.random.default_rng(SEED)
    white_noise = rng.normal(loc=0, scale=1, size=NOISE_SIZE)
    with DATA_PATH.open(encoding="utf-8-sig", newline="") as csv_file:
        passengers = np.array([float(row["value"]) for row in csv.DictReader(csv_file)])

    lags = np.arange(1, MAX_LAG + 1)
    figure, axes = plt.subplots(
        2, 1, sharex=True, figsize=(7.4, 4.1), layout="constrained"
    )

    series = (("White noise mô phỏng", white_noise), ("AirPassengers", passengers))
    for axis, (name, values) in zip(axes, series):
        acf = sample_acf(values, MAX_LAG)
        # Dải xấp xỉ 95% cho từng lag khi giả sử chuỗi là nhiễu trắng.
        bound = 1.96 / np.sqrt(len(values))
        outside = np.abs(acf) > bound
        outside_lags = lags[outside]

        print(f"{name} (n={len(values)})")
        print(f"  Ngưỡng tham chiếu 95%: ±{bound:.4f}")
        print(f"  Trong dải: {(~outside).sum()}/{MAX_LAG}")
        print(f"  Ngoài dải: {outside.sum()}/{MAX_LAG}, lag {outside_lags.tolist()}")
        for lag in (1, *range(12, MAX_LAG, 12), MAX_LAG):
            print(f"  ACF({lag}) = {acf[lag - 1]:.4f}")

        axis.axhspan(-bound, bound, color="#dce8f1")
        for limit in (-bound, bound):
            axis.axhline(limit, color="#52728a", linewidth=0.9, linestyle="--")
        axis.axhline(0, color="#55616b", linewidth=0.8)
        axis.vlines(lags, 0, acf, colors="#245877", linewidth=1.2)
        axis.scatter(lags, acf, color="#245877", s=13, zorder=3)
        axis.scatter(
            outside_lags, acf[outside], color="#a54322", marker="D", s=16,
            zorder=4,
        )
        axis.set_title(f"{name} (n = {len(values)})", loc="left", fontsize=11, weight="bold")
        axis.set_title(f"Dải 95%: ±{bound:.4f}", loc="right", fontsize=10)
        axis.set_ylabel("ACF")
        axis.spines[["top", "right"]].set_visible(False)

    # Phóng to trục đứng của mẫu nhiễu để thấy rõ các hệ số nhỏ quanh 0.
    axes[0].set_yticks([-0.1, -0.05, 0, 0.05, 0.1])
    axes[1].set_yticks([0, 0.25, 0.5, 0.75, 1])
    axes[0].tick_params(labelbottom=True)
    axes[-1].set_xticks([1, *range(4, MAX_LAG + 1, 4)])
    axes[-1].set_xlabel("Độ trễ (lag)")
    axes[-1].set_xlim(0.4, MAX_LAG + 0.6)

    if args.output is None:
        plt.show()
    else:
        figure.savefig(args.output, dpi=220)
        print(f"Đã lưu biểu đồ tại {args.output}")
    plt.close(figure)


if __name__ == "__main__":
    main()
