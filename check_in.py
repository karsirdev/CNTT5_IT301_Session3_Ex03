"""Vietjet Check-in CLI - các hàm nghiệp vụ (không gọi input/print).

Mỗi hành khách là list [mã đặt chỗ, họ tên, hành lý (kg)];
danh sách luôn xếp tăng dần theo mã đặt chỗ.
"""

MIN_BAGGAGE = 0
MAX_BAGGAGE = 40
HEAVY_LIMIT = 20  # ngưỡng "vượt" để báo bộ phận xếp hàng hóa


# ---------- Có sẵn ----------
def make_passengers():
    """Có sẵn. Trả về bản sao 6 hành khách mẫu, đã xếp tăng dần theo mã."""
    return [
        ["AB123", "Nguyễn Minh An", 15],
        ["BK207", "Trần Thu Bình", 23],
        ["CK310", "Lê Hoàng Cường", 7],
        ["DN452", "Phạm Ngọc Dung", 20],
        ["HV518", "Hoàng Văn Hải", 32],
        ["QT609", "Quách Thị Thảo", 18],
    ]


def format_passenger(passenger):
    """Có sẵn. 'AB123 | Nguyễn Minh An | 15 kg'."""
    return f"{passenger[0]} | {passenger[1]} | {passenger[2]} kg"


# ---------- Cần viết ----------
def normalize_code(code):
    """Chuẩn hóa mã: bỏ khoảng trắng, viết hoa; kiểm tra 2 chữ cái + 3 chữ số.

    Sai định dạng -> ValueError("Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số").
    """
    code = str(code).strip().upper()
    # isascii: chặn chữ có dấu / chữ số Unicode như '１２'
    if (len(code) == 5 and code.isascii()
            and code[:2].isalpha() and code[2:].isdigit()):
        return code
    raise ValueError("Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số")


def parse_count(text):
    """Đọc k (số hành khách cần xem) từ chuỗi.

    Không phải số nguyên dương -> ValueError("Số hành khách phải là số nguyên dương").
    """
    text = str(text).strip()
    if text.isascii() and text.isdigit() and int(text) > 0:
        return int(text)
    raise ValueError("Số hành khách phải là số nguyên dương")


def first_k(passengers, k):
    """k người đầu (k > n thì trả tất cả)."""
    return passengers[:k]


def last_k(passengers, k):
    """k người cuối (k > n thì trả tất cả)."""
    return passengers[max(len(passengers) - k, 0):]


def check_in(passengers, code, name, baggage):
    """Chèn hành khách vào đúng vị trí để danh sách vẫn tăng dần theo mã.

    Trả về vị trí (đếm từ 1) của hành khách mới. Khi lỗi, ném ValueError
    và danh sách giữ nguyên:
      - mã sai định dạng: "Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số"
      - mã đã có:          "Mã <mã> đã check-in"
      - họ tên trống:      "Họ tên không được để trống"
      - hành lý sai:       "Hành lý phải là số nguyên từ 0 đến 40"
    """
    code = normalize_code(code)
    name = str(name).strip()
    if not name:
        raise ValueError("Họ tên không được để trống")
    baggage_text = str(baggage).strip()
    if not (baggage_text.isascii() and baggage_text.isdigit()
            and MIN_BAGGAGE <= int(baggage_text) <= MAX_BAGGAGE):
        raise ValueError("Hành lý phải là số nguyên từ 0 đến 40")

    # Tìm vị trí chèn: phần tử đầu tiên có mã >= mã mới
    index = 0
    while index < len(passengers) and passengers[index][0] < code:
        index += 1
    if index < len(passengers) and passengers[index][0] == code:
        raise ValueError(f"Mã {code} đã check-in")
    passengers.insert(index, [code, name, int(baggage_text)])
    return index + 1


def linear_search(passengers, code):
    """Tìm tuần tự. Trả về (chỉ số hoặc -1, số lần so sánh mã)."""
    comparisons = 0
    for index, passenger in enumerate(passengers):
        comparisons += 1
        if passenger[0] == code:
            return index, comparisons
    return -1, comparisons


def early_stop_search(passengers, code):
    """Tìm có dừng sớm: gặp mã lớn hơn thì dừng vì phía sau không thể có.

    Trả về (chỉ số hoặc -1, số lần so sánh mã); mỗi phần tử xét tính 1 lần.
    """
    comparisons = 0
    for index, passenger in enumerate(passengers):
        comparisons += 1
        if passenger[0] == code:
            return index, comparisons
        if passenger[0] > code:
            break
    return -1, comparisons


def baggage_stats(passengers):
    """Trả về (tổng kg, số hành khách vượt 20 kg). Bộ nhớ phụ O(1)."""
    total_kg = 0
    heavy_count = 0
    for passenger in passengers:
        total_kg += passenger[2]
        if passenger[2] > HEAVY_LIMIT:
            heavy_count += 1
    return total_kg, heavy_count
