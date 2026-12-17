# Phân tích và thiết kế: đối soát chuyến và thanh toán

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `reconcile` | `trips`: `list[str]` mã chuyến (có thể lặp); `payments`: `list[tuple[str, int]]` cặp (mã chuyến, số tiền) | `dict` đúng ba khóa `"chua_thanh_toan"`, `"khong_co_chuyen"`, `"thanh_toan_trung"`; mỗi giá trị là `list[str]` mã đã chuẩn hóa, không lặp, theo thứ tự xuất hiện lần đầu | Bẫy 1: chuyến gửi lại chỉ tính một lần, không bị báo trùng. Bẫy 2: mã có 2 hay nhiều thanh toán xuất hiện một lần trong `thanh_toan_trung`; nếu không có chuyến thì nằm cả trong `khong_co_chuyen`. Bẫy 3: `"cx0003 "` và `"CX0003"` là một mã. Bẫy 4: `trips` rỗng thì `chua_thanh_toan` rỗng; `payments` rỗng thì hai danh sách còn lại rỗng. Bẫy 5: tra cứu trên `dict`, trung bình O(1) |
| `report` | `result`: `dict` do `reconcile` trả về | `list[str]` gồm ba dòng dạng `"<Tên mục> (<số mã>): <các mã cách nhau bởi ', '>"`, đúng thứ tự ba khóa | Bẫy 4: danh sách rỗng thì ghi `(0): không có`. Bẫy 1, 2, 3: dùng nguyên danh sách đã chuẩn hóa và không lặp. Bẫy 5: thời gian tỉ lệ với số mã cần in |

## 2. Chạy tay reconcile của kịch bản

`trips = ["CX0001", "CX0002", "cx0003 ", "CX0004", "CX0002", "CX0005"]`

`payments`: CX0001, CX0003, CX0009, cx0001, CX0005, CX0001, CX0009

| Bước | Cấu trúc phụ 1: `trip_codes` (dict) | Cấu trúc phụ 2: `payment_counts` (dict) | Cấu trúc phụ 3: ba list kết quả |
|---|---|---|---|
| Sau khi duyệt xong `trips` | `{CX0001, CX0002, CX0003, CX0004, CX0005}` (giá trị đều là `None`) | `{}` | chưa tạo |
| Sau khi duyệt xong `payments` | không đổi | `{CX0001: 3, CX0003: 1, CX0009: 2, CX0005: 1}` | chưa tạo |
| Sau khi lọc | không đổi | không đổi | `chua_thanh_toan = [CX0002, CX0004]`; `khong_co_chuyen = [CX0009]`; `thanh_toan_trung = [CX0001, CX0009]` |

## 3. Thiết kế cấu trúc phụ

| Cấu trúc | Lưu gì | Vai trò |
|---|---|---|
| `trip_codes` (`dict`) | khóa: mã chuyến đã chuẩn hóa; giá trị: `None` | Bỏ chuyến gửi lại, giữ thứ tự xuất hiện lần đầu trong `trips`, tra "có chuyến không" trung bình O(1) |
| `payment_counts` (`dict`) | khóa: mã đã chuẩn hóa; giá trị: số lần thanh toán | Giữ thứ tự xuất hiện lần đầu trong `payments`, tra "có thanh toán không" trung bình O(1), phát hiện trùng khi số lần từ 2 trở lên |
| ba `list` kết quả | các mã thỏa điều kiện | Được lọc từ hai `dict` trên nên giữ đúng thứ tự và không lặp |

`dict` của Python (từ 3.7) giữ thứ tự chèn khóa, nên một cấu trúc làm được cả hai việc: tra nhanh và giữ thứ tự. Chỉ dùng `set` thì mất thứ tự, chỉ dùng `list` thì tra chậm.

## 4. Vì sao không dùng list(set(...))

`set` không giữ thứ tự xuất hiện. Thứ tự duyệt phụ thuộc giá trị băm, và với chuỗi thì giá trị băm có thể khác nhau giữa các lần chạy chương trình.

Ví dụ: thứ tự đúng của `chua_thanh_toan` là `["CX0002", "CX0004"]`, nhưng khi chạy với `PYTHONHASHSEED=4`, `list(set(["CX0002", "CX0004"]))` cho `["CX0004", "CX0002"]`. Nhóm tài xế sẽ xử lý CX0004 trước CX0002, sai thứ tự thời gian.

## 5. Chi phí nếu tra trên list

Với `in` trên list, mỗi lần tra phải so sánh lần lượt từng phần tử. Trong dữ liệu ngày lớn:

- 199.000 chuyến có thanh toán: chuyến thứ k trong nhóm này tìm thấy sau k phép so sánh, tổng 199.000 × 199.001 / 2 ≈ 1,98 × 10¹⁰.
- 1.000 chuyến không có thanh toán: phải duyệt hết list, tổng 1.000 × 200.000 = 2 × 10⁸.

Tổng khoảng **2 × 10¹⁰ phép so sánh** (20 tỷ), không thể xong trong 2 giây. Dùng `dict` chỉ cần khoảng 200.000 lần tra.

## 6. Bộ dữ liệu thử

Trong bảng, "CTT" là `chua_thanh_toan`, "KCC" là `khong_co_chuyen`, "TTT" là `thanh_toan_trung`.

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Bẫy 1: `trips = ["CX1","CX2","CX1","CX1"]`, `payments = [("CX1",10)]` | CTT `["CX2"]`, KCC `[]`, TTT `[]` | CTT `["CX2"]`, KCC `[]`, TTT `[]` |
| Bẫy 2: `trips = ["CX1"]`, `payments` theo thứ tự CX1, CX8, CX1, CX8, CX1 | CTT `[]`, KCC `["CX8"]`, TTT `["CX1","CX8"]` | CTT `[]`, KCC `["CX8"]`, TTT `["CX1","CX8"]` |
| Bẫy 3: `trips = [" cx0003 "]`, `payments = [("CX0003",48000)]` | CTT `[]`, KCC `[]`, TTT `[]` | CTT `[]`, KCC `[]`, TTT `[]` |
| Bẫy 4: `trips = []`, `payments = []` | ba danh sách rỗng, ba dòng báo cáo ghi `(0): không có` | ba danh sách rỗng, ba dòng báo cáo ghi `(0): không có` |
| Bẫy 4: `trips = []`, `payments = [("CX7",1)]` | CTT `[]`, KCC `["CX7"]`, TTT `[]` | CTT `[]`, KCC `["CX7"]`, TTT `[]` |
| Bẫy 4: `trips = ["CX7","CX6"]`, `payments = []` | CTT `["CX7","CX6"]`, KCC `[]`, TTT `[]` | CTT `["CX7","CX6"]`, KCC `[]`, TTT `[]` |
| Bẫy 5: 200.000 chuyến `CX000000`–`CX199999`, 200.000 thanh toán `CX001000`–`CX200999` | CTT 1000 mã (`CX000000`–`CX000999`), KCC 1000 mã (`CX200000`–`CX200999`), TTT 0 mã, dưới 2 giây | CTT 1000 mã (`CX000000`–`CX000999`), KCC 1000 mã (`CX200000`–`CX200999`), TTT 0 mã, khoảng 0,17 giây |
| Thứ tự: `trips = ["CX9","CX3"]`, `payments` theo thứ tự CX5, CX2 | CTT `["CX9","CX3"]`, KCC `["CX5","CX2"]`, TTT `[]` | CTT `["CX9","CX3"]`, KCC `["CX5","CX2"]`, TTT `[]` |

## 7. Độ phức tạp

Gọi n là số phần tử của `trips`, m là số phần tử của `payments`, k là tổng số mã trong ba danh sách kết quả. Độ dài mỗi mã coi là hằng số.

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `normalize` | O(1): xử lý một mã có độ dài giới hạn | O(1) |
| `reconcile` | O(n + m) trung bình: duyệt mỗi đầu vào một lần, mỗi lần chèn hoặc tra `dict` trung bình O(1), sau đó duyệt hai `dict` | O(n + m): hai `dict` và ba `list` kết quả |
| `report` | O(k): `join` đi qua mỗi mã một lần | O(k): các chuỗi báo cáo |
