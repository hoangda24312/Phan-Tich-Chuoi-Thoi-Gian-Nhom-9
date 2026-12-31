# Phan-Tich-Chuoi-Thoi-Gian-Nhom-9
Chỗ chia sẻ những kiến thức đã học được trên lớp hoặc tự học:
https://docs.google.com/document/d/18NoQz5UDSsIc8aewIe6wEOtwmPMFEIJZiLkcSx4Z6jk/edit?usp=sharing

Hàm tìm file, sau này cứ dùng cái này:

```python
def get_data_path(filename):
    current = Path.cwd().resolve()
    # Dò từ thư mục hiện tại ngược dần lên các thư mục cha
    for parent in [current, *current.parents]:
        target = parent / filename
        if target.exists():
            return target
    raise FileNotFoundError(f"Không tìm thấy file {filename} ở các thư mục cha!")
```

cách sử dụng:
DATA_PATH = get_data_path("AirPassengers.csv"), sau này làm các bài lab khác thì cứ DATA_PATH = get_data_path("test2.csv"), 
