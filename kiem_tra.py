"""Kiểm tra 8 mục của check_in.py và main.py. Chạy: python kiem_tra.py"""

import subprocess
import sys
from pathlib import Path

from check_in import (make_passengers, format_passenger, normalize_code,
                      parse_count, first_k, last_k, check_in,
                      linear_search, early_stop_search, baggage_stats)

CODE_ERROR = "Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số"


def check_sample_data():
    a, b = make_passengers(), make_passengers()
    assert a == b and a is not b and a[0] is not b[0], "phải trả bản sao"
    codes = [p[0] for p in a]
    assert codes == sorted(codes) and len(codes) == 6
    assert format_passenger(a[0]) == "AB123 | Nguyễn Minh An | 15 kg"


def check_view_and_trap4_count():
    p = make_passengers()
    assert [x[0] for x in first_k(p, 2)] == ["AB123", "BK207"]
    assert [x[0] for x in last_k(p, 2)] == ["HV518", "QT609"]
    assert first_k(p, 99) == p and last_k(p, 99) == p
    assert parse_count(" 3 ") == 3
    for bad in ["0", "-1", "abc", "", "2.5", "３"]:
        try:
            parse_count(bad)
            raise AssertionError(f"chấp nhận k={bad!r}")
        except ValueError as err:
            assert str(err) == "Số hành khách phải là số nguyên dương"


def check_trap1_code_format():
    assert normalize_code(" dn452 ") == "DN452"
    for bad in ["A1234", "AB12", "ABC12", "AB1234", "", "ĐN452", "AB１２３"]:
        try:
            normalize_code(bad)
            raise AssertionError(f"chấp nhận mã {bad!r}")
        except ValueError as err:
            assert str(err) == CODE_ERROR


def check_check_in_normal():
    p = make_passengers()
    assert check_in(p, "ef100", "  Võ Thị Em ", " 12 ") == 5
    assert p[4] == ["EF100", "Võ Thị Em", 12] and len(p) == 7
    codes = [x[0] for x in p]
    assert codes == sorted(codes)


def check_trap2_check_in_errors():
    cases = [
        (("DN452", "Ai Đó", "10"), "Mã DN452 đã check-in"),
        (("dn452", "Ai Đó", "10"), "Mã DN452 đã check-in"),
        (("EF100", "   ", "10"), "Họ tên không được để trống"),
        (("EF100", "Ai Đó", "41"), "Hành lý phải là số nguyên từ 0 đến 40"),
        (("EF100", "Ai Đó", "-1"), "Hành lý phải là số nguyên từ 0 đến 40"),
        (("EF100", "Ai Đó", "12.5"), "Hành lý phải là số nguyên từ 0 đến 40"),
        (("EF100", "Ai Đó", "abc"), "Hành lý phải là số nguyên từ 0 đến 40"),
        (("A1234", "Ai Đó", "10"), CODE_ERROR),
    ]
    for args, message in cases:
        p = make_passengers()
        try:
            check_in(p, *args)
            raise AssertionError(f"chấp nhận {args}")
        except ValueError as err:
            assert str(err) == message, (args, str(err))
        assert p == make_passengers(), "danh sách phải giữ nguyên"


def check_trap3_insert_both_ends():
    p = make_passengers()
    assert check_in(p, "AA000", "Đầu Tiên", "0") == 1
    assert check_in(p, "ZZ999", "Cuối Cùng", "40") == 8
    assert p[0][0] == "AA000" and p[-1][0] == "ZZ999"
    assert check_in([], "MN001", "Một Mình", "5") == 1


def check_search_comparisons():
    p = make_passengers()
    # (mã, kết quả tuần tự, kết quả dừng sớm) — khớp bảng trong PHAN_TICH.md
    table = [("DN452", (3, 4), (3, 4)), ("CA000", (-1, 6), (-1, 3)),
             ("AA000", (-1, 6), (-1, 1)), ("ZZ999", (-1, 6), (-1, 6))]
    for code, linear, early in table:
        assert linear_search(p, code) == linear, code
        assert early_stop_search(p, code) == early, code
    assert linear_search([], "AB123") == (-1, 0)
    assert early_stop_search([], "AB123") == (-1, 0)


def check_stats_and_main():
    assert baggage_stats(make_passengers()) == (115, 2)
    assert baggage_stats([]) == (0, 0)
    keys = ["1", "2", "3",            # 3 người đầu
            "1", "3", "99",           # k > n
            "1", "2", "0",            # k sai
            "1", "9",                 # menu phụ sai
            "1", "1",                 # toàn bộ
            "3", "1", "DN452", "3", "2", "DN452", "3", "2", "CA000",
            "3", "2", "A1234",        # mã sai
            "3", "7",                 # menu phụ tìm sai
            "2", "AB12",              # bẫy 1 ở check-in
            "2", "DN452", "X", "10",  # mã trùng
            "2", "EF100", "", "10",   # tên trống
            "2", "EF100", "Võ Em", "50",
            "2", "aa000", "Đầu Tiên", "5",
            "2", "ZZ999", "Cuối Cùng", "40",
            "4", "abc", "", "5"]
    out = subprocess.run([sys.executable, "main.py"], input="\n".join(keys) + "\n",
                         capture_output=True, text=True, encoding="utf-8",
                         cwd=Path(__file__).parent, timeout=10).stdout
    expected = [
        "===== VIETJET VJ123 - QUẦY CHECK-IN =====",
        "1. AB123 | Nguyễn Minh An | 15 kg\n2. BK207 | Trần Thu Bình | 23 kg\n"
        "3. CK310 | Lê Hoàng Cường | 7 kg\n\n",
        "6. QT609 | Quách Thị Thảo | 18 kg",
        "Lỗi: Số hành khách phải là số nguyên dương",
        "Lựa chọn không hợp lệ.",
        "Tổng: 6 hành khách",
        "Tìm tuần tự: DN452 | Phạm Ngọc Dung | 20 kg (so sánh 4 mã).",
        "Tìm có dừng sớm: DN452 | Phạm Ngọc Dung | 20 kg (so sánh 4 mã).",
        "Tìm có dừng sớm: không có CA000 (so sánh 3 mã).",
        "Lỗi: " + CODE_ERROR,
        "Lỗi: Mã DN452 đã check-in",
        "Lỗi: Họ tên không được để trống",
        "Lỗi: Hành lý phải là số nguyên từ 0 đến 40",
        "Đã check-in AA000 ở vị trí 1/7.",
        "Đã check-in ZZ999 ở vị trí 8/8.",
        "Tổng hành lý: 160 kg. Vượt 20 kg: 3 hành khách.",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
        "Đóng quầy check-in. Chúc chuyến bay tốt đẹp!",
    ]
    for text in expected:
        assert text in out, f"thiếu: {text!r}"
    assert out.count("Lựa chọn không hợp lệ.") == 2
    assert out.count("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.") == 2
    assert out.count("Lỗi: " + CODE_ERROR) == 2


CHECKS = [check_sample_data, check_view_and_trap4_count, check_trap1_code_format,
          check_check_in_normal, check_trap2_check_in_errors,
          check_trap3_insert_both_ends, check_search_comparisons,
          check_stats_and_main]

if __name__ == "__main__":
    passed = 0
    for i, check in enumerate(CHECKS, 1):
        try:
            check()
            passed += 1
            print(f"[{i}] ĐẠT   {check.__name__}")
        except Exception as err:  # in lỗi rồi chạy tiếp mục sau
            print(f"[{i}] TRƯỢT {check.__name__}: {err!r}")
    print(f"Kết quả: {passed}/{len(CHECKS)}")
