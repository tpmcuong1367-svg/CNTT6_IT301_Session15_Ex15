"""Đối soát cuối ngày giữa nhật ký chuyến đi và nhật ký thanh toán của Xanh SM."""


def normalize(code):
    """Có sẵn. Mã chuyến chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def reconcile(trips, payments):
    """Trả dict ba danh sách: "chua_thanh_toan", "khong_co_chuyen", "thanh_toan_trung"."""
    # dict vừa tra cứu trung bình O(1), vừa giữ thứ tự chèn (thứ tự xuất hiện lần đầu).
    trip_codes = {}
    for trip in trips:
        trip_codes[normalize(trip)] = None

    payment_counts = {}
    for code, _amount in payments:
        code = normalize(code)
        payment_counts[code] = payment_counts.get(code, 0) + 1

    # Mỗi danh sách duyệt một dict đúng một lần, kiểm tra "in" trên dict: tổng O(n + m).
    return {
        "chua_thanh_toan": [code for code in trip_codes if code not in payment_counts],
        "khong_co_chuyen": [code for code in payment_counts if code not in trip_codes],
        "thanh_toan_trung": [code for code, count in payment_counts.items() if count >= 2],
    }


def report(result):
    """Các dòng báo cáo đối soát (list chuỗi)."""
    sections = [
        ("Chưa thanh toán", "chua_thanh_toan"),
        ("Thanh toán không có chuyến", "khong_co_chuyen"),
        ("Thanh toán trùng", "thanh_toan_trung"),
    ]
    lines = []
    for title, key in sections:
        codes = result[key]
        # join nối cả danh sách một lần, tránh cộng chuỗi lặp lại.
        joined_codes = ", ".join(codes) or "không có"
        lines.append(f"{title} ({len(codes)}): {joined_codes}")
    return lines


if __name__ == "__main__":
    trips = ["CX0001", "CX0002", "cx0003 ", "CX0004", "CX0002", "CX0005"]
    payments = [("CX0001", 125000), ("CX0003", 48000), ("CX0009", 61000), ("cx0001", 125000),
                ("CX0005", 230000), ("CX0001", 125000), ("CX0009", 61000)]
    for line in report(reconcile(trips, payments)):
        print(line)
    big_trips = ["CX%06d" % i for i in range(200000)]
    big_payments = [("CX%06d" % i, 50000) for i in range(1000, 201000)]
    big = reconcile(big_trips, big_payments)
    print("Ngày lớn:", len(big["chua_thanh_toan"]), len(big["khong_co_chuyen"]), len(big["thanh_toan_trung"]))
