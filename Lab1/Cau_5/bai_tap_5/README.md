# Bài tập 5: Trực quan hóa dữ liệu chuỗi thời gian

**Nguồn dữ liệu chung:** `data/AirPassengers.csv`  
- Số quan sát: **144 tháng** liên tục (tần suất `MS`), từ `1949-01-01` đến `1960-12-01`
- Cột dữ liệu: `date` (thời gian), `value` (số lượng hành khách, đơn vị: nghìn người)
- Chất lượng dữ liệu: **0** giá trị thiếu, **0** ngày trùng lặp
- Thống kê mô tả: `min = 104`, `Q1 = 180`, `median = 265.5`, `mean = 280.30`, `Q3 = 360.5`, `max = 622`, `std = 119.97`

---

## Chạy lại mã nguồn

Từ thư mục gốc repository:

```bash
python bai_tap_5/bai5_truc_quan_hoa.py
```

Hoặc mở trực tiếp notebook `bai_tap_5/bai5_truc_quan_hoa.ipynb` bằng Jupyter / VS Code và chọn **Run All**.  
Thư viện cần dùng: `pandas`, `numpy`, `matplotlib`, `seaborn`.

---

## Kết quả theo đúng trình tự yêu cầu

### Bước 1: Vẽ line chart toàn bộ chuỗi

![Line chart toàn bộ chuỗi AirPassengers](figures/01_line_chart_toan_bo_chuoi.png)

- Chuỗi thể hiện **xu hướng tăng rõ rệt** qua 12 năm, đi từ **104** (tháng 11/1949) lên **622** (tháng 07/1960).
- Các dao động lên – xuống lặp lại đều đặn theo chu kỳ 12 tháng, và biên độ dao động ngày càng mở rộng khi mức nền tăng lên.

---

### Bước 2: Vẽ rolling mean (window=12) và rolling std

![Rolling Mean và Rolling Std với window=12](figures/02_rolling_mean_std_window12.png)

- **Rolling Mean (window=12)** tăng liên tục gần như tuyến tính từ **126.67** (`1949-12`) lên **476.17** (`1960-12`).
- **Rolling Std (window=12)** tăng mạnh từ **13.72** (`1949-12`) lên **77.74** (`1960-12`), đạt đỉnh cục bộ **84.62** tại `1960-09`.
- Vì cả trung bình trượt lẫn độ lệch chuẩn trượt đều thay đổi theo thời gian → chuỗi **không dừng (non-stationary)** cả về trung bình lẫn phương sai.

---

### Bước 3: Vẽ seasonal plot theo tháng

![Seasonal plot theo tháng](figures/03_seasonal_plot_theo_thang.png)

- Đường biểu diễn của từng năm xếp chồng từ thấp lên cao gần như tách biệt rõ ràng (1949 ở dưới cùng → 1960 ở trên cùng) và cùng chia sẻ một hình dạng mùa vụ thống nhất:
  - **Tăng mạnh từ tháng 5 → tháng 7/8** (cao điểm du lịch mùa hè).
  - **Giảm mạnh từ tháng 8 → tháng 11** (mùa thấp điểm).
  - **Phục hồi nhẹ vào tháng 12** (dịp lễ cuối năm).

---

### Bước 4: Vẽ heatmap seasonality (month × year)

![Heatmap seasonality month x year](figures/04_heatmap_seasonality_month_year.png)

- Màu sắc chuyển đậm dần **từ trái sang phải** (theo năm) → xác nhận xu hướng tăng trưởng dài hạn.
- Dải màu đậm nhất luôn tập trung ở **hàng Tháng 06 – Tháng 09**, đặc biệt **Tháng 07 và Tháng 08** → xác nhận mùa vụ mạnh và ổn định.
- Dải màu nhạt nhất nằm ở **Tháng 11, Tháng 01 và Tháng 02** ở hầu hết các năm.

---

### Bước 5: Kết luận

#### 1. Xu hướng chung (Trend)
- Tổng lượt hành khách tăng từ **1,520** nghìn (năm 1949) lên **5,714** nghìn (năm 1960), tương ứng tăng **+275.92%** (gấp **3.76 lần**), tốc độ tăng trưởng kép hàng năm (**CAGR**) khoảng **12.79%/năm**.
- Trung bình trượt 12 tháng tăng đều đặn từ **126.67** lên **476.17**.

#### 2. Các mùa vụ nổi bật (Seasonality)
- Chu kỳ mùa vụ **12 tháng** lặp lại cực kỳ rõ ràng và ổn định:
  - **Mùa cao điểm:** Tháng 6–9, đạt đỉnh tại **Tháng 7** (TB **351.33**, +25.34% so với TB chung) và **Tháng 8** (TB **351.08**, +25.25%). Cụ thể: 1949–1951 tháng 7 và 8 bằng nhau; tháng 7 cao nhất độc lập ở 4 năm (1954, 1955, 1956, 1960); tháng 8 cao nhất độc lập ở 5 năm (1952, 1953, 1957, 1958, 1959).
  - **Mùa thấp điểm:** **Tháng 11** (TB **232.83**, -16.93%, chạm đáy 6/12 năm), **Tháng 2** (TB **235.00**, -16.16%, 4/12 năm) và **Tháng 1** (TB **241.75**, -13.75%, 2/12 năm).
  - **Phục hồi nhẹ cuối năm:** Tháng 12 luôn cao hơn tháng 11 ở cả 12 năm.
- **Tính chất mùa vụ nhân (multiplicative):** Biên độ trong năm tăng hơn 5 lần (từ **44** năm 1949 lên **232** năm 1960), nhưng tỷ lệ `Max / Min` trong mỗi năm khá ổn định quanh **1.37 – 1.63**. Điều này gợi ý nên áp dụng phép biến đổi log (hoặc mô hình nhân) trước khi dự báo.

#### 3. Bất thường (Anomalies) nếu có
- Trên **chuỗi gốc**, không phát hiện ngoại lai cực đoan theo quy tắc thống kê chuẩn: **0 điểm** nằm ngoài ngưỡng IQR `[-90.75, 631.25]` và **0 điểm** có `|Z-score| > 3`.
- Tuy nhiên, khi soi **tốc độ tăng trưởng cùng kỳ năm trước (YoY%)** và heatmap, có một vài điểm chững lại / đột biến đáng chú ý:
  - **Đầu năm 1954 (giảm YoY duy nhất trong toàn bộ 12 năm):** `1954-02` (**188**, YoY `-4.08%`), `1954-03` (**235**, YoY `-0.42%`), `1954-04` (**227**, YoY `-3.40%`). Cả năm 1954 chỉ tăng `+6.19%` (thấp hơn nhiều so với mức TB `+12.94%`).
  - **Năm 1958 (tăng trưởng chững lại rõ rệt):** Tổng lượt khách năm 1958 chỉ tăng **`+3.42%`** so với 1957 (mức thấp nhất trong cả giai đoạn 1950–1960), ví dụ `1958-04` (348) và `1958-09` (404) đi ngang so với năm 1957, `1958-12` (337) gần như không tăng so với `1957-12` (336). Đường `Rolling Mean` cũng bị phẳng lại nhẹ trong năm 1958.
  - **Tăng vọt cục bộ:** `1951-05` (172, YoY **`+37.60%`**, `z = +3.55`) và `1953-04` (235, YoY **`+29.83%`**, `z = +2.43`).
  - **Đảo chiều đỉnh hè nhẹ:** Hai năm liên tiếp 1958–1959 đỉnh rơi vào tháng 8, nhưng năm 1960 đỉnh nhảy lại sang tháng 7 (622 > 606).
