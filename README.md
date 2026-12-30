# Bài tập thực hành 2 - Bài 3: Sai phân & Kiểm định lại

**Nguồn dữ liệu sử dụng:** `AirPassengers.csv` (144 quan sát tháng từ 1949 đến 1960).

---

## 1. Trình tự thực hiện

1. **Sai phân bậc 1 ($d = 1$):**
   $$\Delta Y_t = Y_t - Y_{t-1}$$
2. **Vẽ lại đồ thị chuỗi sau sai phân:**
   So sánh trực quan giữa chuỗi gốc và chuỗi sau sai phân bậc 1.
3. **Kiểm định ADF lần 2:**
   Thực hiện kiểm định nghiệm đơn vị (Augmented Dickey-Fuller) trên chuỗi sau sai phân bậc 1.

---

## 2. Kết quả kiểm định ADF

| Chuỗi dữ liệu | ADF Statistic | p-value | Ngưỡng 1% | Ngưỡng 5% | Ngưỡng 10% | Kết luận tính dừng |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Chuỗi gốc** ($d = 0$) | **+0.8154** | **0.9919** | -3.4817 | -2.8840 | -2.5788 | **Không dừng** ($p \gg 0.05$) |
| **Sai phân bậc 1** ($d = 1$) | **-2.8293** | **0.0542** | -3.4817 | -2.8840 | -2.5788 | **Đã dừng ở mức 10%** ($p \approx 0.054$, sát ngưỡng 5%) |
| **Sai phân bậc 2** ($d = 2$) *(mở rộng)* | **-16.3842** | **$2.73 \times 10^{-29}$** | -3.4817 | -2.8840 | -2.5788 | **Dừng hoàn toàn** ($p \ll 0.01$) |

---

## 3. Biểu đồ trực quan hóa

### Biểu đồ 1: So sánh chuỗi gốc và chuỗi sau sai phân bậc 1
![So sánh chuỗi gốc và sai phân bậc 1](figures/01_so_sanh_chuoi_goc_va_sai_phan_bac_1.png)

- **Chuỗi gốc:** Có xu hướng tăng trưởng rõ rệt qua 12 năm, không thể dự báo trực tiếp bằng các mô hình dừng.
- **Chuỗi sau sai phân bậc 1:** Xu hướng tăng dài hạn đã bị triệt tiêu hoàn toàn, giá trị dao động cân bằng xung quanh trục 0.

### Biểu đồ 2: Kiểm tra Rolling Mean và Rolling Std sau sai phân bậc 1
![Rolling Mean và Rolling Std sau sai phân bậc 1](figures/02_rolling_stats_sau_sai_phan_bac_1.png)

- `Rolling Mean (window=12)` dao động ổn định quanh mức 0 (thỏa mãn tính dừng về trung bình).
- `Rolling Std` có xu hướng tăng nhẹ do tính chất mùa vụ nhân (multiplicative seasonality) của dữ liệu hàng không.

---

## 4. Trả lời chi tiết 2 câu hỏi trong đề bài

### Câu hỏi 1: Sau sai phân, chuỗi đã dừng chưa?
- **Trả lời:** **Chuỗi đã đạt được tính dừng về mặt xu hướng (trend-stationary / mean-stationary).**
  - **Về mặt định lượng (ADF test):** Giá trị ADF Statistic giảm mạnh từ `+0.8154` xuống `-2.8293`, tương ứng $p\text{-value} = 0.0542$. Ở mức ý nghĩa $\alpha = 0.10$ (10%), ta **bác bỏ $H_0$** và kết luận chuỗi đã dừng. Ở mức $\alpha = 0.05$ (5%), p-value nằm ngay sát ngưỡng phê chuẩn ($0.054 \approx 0.05$).
  - **Về mặt trực quan:** Trung bình trượt (`Rolling Mean`) đã phẳng hoàn toàn quanh mức 0.
  - **Lưu ý chuyên sâu cho nhóm:** Sở dĩ $p$-value chưa nhỏ hơn $0.01$ là do chuỗi `AirPassengers` còn chứa **thành phần mùa vụ 12 tháng** (seasonality) và phương sai mở rộng dần theo thời gian (mùa vụ dạng nhân). Khi xây dựng mô hình đầy đủ, ta sẽ dùng **SARIMA** với sai phân mùa vụ ($D=1, s=12$) hoặc áp dụng biến đổi **Log** ($\ln(Y_t)$) trước khi lấy sai phân.

### Câu hỏi 2: Giá trị d trong ARIMA là bao nhiêu?
- **Trả lời:** **Giá trị $d$ phù hợp nhất trong ARIMA là $d = 1$.**
  - **Lý do chọn $d = 1$:**
    1. Sai phân bậc 1 đã loại bỏ hoàn toàn xu hướng tăng tuyến tính của chuỗi gốc và đưa ADF Statistic về sát ngưỡng dừng 5% (thỏa mãn dừng ở mức 10%).
    2. Nếu chọn $d = 2$, kiểm định ADF tuy cho $p \approx 0$ nhưng sẽ gây ra hiện tượng **quá sai phân (over-differencing)**, làm tăng phương sai nhân tạo của phần dư và phá vỡ cấu trúc tự tương quan.
    3. Đối với chuỗi có mùa vụ như `AirPassengers`, cấu hình tối ưu của lớp mô hình ARIMA/SARIMA luôn là **$d = 1$** (kết hợp với $D = 1$ nếu là SARIMA).
