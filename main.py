"""Vietjet Check-in CLI - chương trình menu. Chạy: python main.py"""

from check_in import (make_passengers, format_passenger, normalize_code,
                      parse_count, first_k, last_k, check_in,
                      linear_search, early_stop_search, baggage_stats)

MENU = """===== VIETJET VJ123 - QUẦY CHECK-IN =====
1. Xem danh sách hành khách
2. Check-in hành khách
3. Tra cứu mã đặt chỗ
4. Thống kê hành lý
5. Thoát"""


def print_rows(rows, start_position):
    """In từng hành khách kèm số thứ tự thật trong danh sách."""
    for offset, passenger in enumerate(rows):
        print(f"{start_position + offset}. {format_passenger(passenger)}")


def view_list(passengers):
    """Chức năng 1: xem toàn bộ / k người đầu / k người cuối."""
    print("1. Toàn bộ  2. k người đầu  3. k người cuối")
    choice = input("Chọn cách xem: ").strip()
    if choice == "1":
        print_rows(passengers, 1)
        print(f"Tổng: {len(passengers)} hành khách")
    elif choice in ("2", "3"):
        k = parse_count(input("Số hành khách: "))
        if choice == "2":
            print_rows(first_k(passengers, k), 1)
        else:
            rows = last_k(passengers, k)
            print_rows(rows, len(passengers) - len(rows) + 1)
    else:
        print("Lựa chọn không hợp lệ.")


def add_passenger(passengers):
    """Chức năng 2: check-in và chèn đúng vị trí."""
    code = normalize_code(input("Mã đặt chỗ: "))  # báo lỗi mã sớm, khỏi hỏi tiếp
    name = input("Họ tên: ")
    baggage = input("Hành lý ký gửi (kg): ")
    position = check_in(passengers, code, name, baggage)
    print(f"Đã check-in {code} ở vị trí {position}/{len(passengers)}.")


def search(passengers):
    """Chức năng 3: tìm tuần tự hoặc tìm có dừng sớm."""
    print("1. Tìm tuần tự  2. Tìm có dừng sớm")
    choice = input("Chọn cách tìm: ").strip()
    if choice == "1":
        label, finder = "Tìm tuần tự", linear_search
    elif choice == "2":
        label, finder = "Tìm có dừng sớm", early_stop_search
    else:
        print("Lựa chọn không hợp lệ.")
        return
    code = normalize_code(input("Mã đặt chỗ: "))
    index, comparisons = finder(passengers, code)
    result = format_passenger(passengers[index]) if index >= 0 else f"không có {code}"
    print(f"{label}: {result} (so sánh {comparisons} mã).")


def show_stats(passengers):
    """Chức năng 4: tổng kg và số khách vượt 20 kg."""
    total_kg, heavy_count = baggage_stats(passengers)
    print(f"Tổng hành lý: {total_kg} kg. Vượt 20 kg: {heavy_count} hành khách.")


def main():
    passengers = make_passengers()
    actions = {"1": view_list, "2": add_passenger, "3": search, "4": show_stats}
    while True:
        print(MENU)
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "5":
                print("Đóng quầy check-in. Chúc chuyến bay tốt đẹp!")
                break
            if choice in actions:
                actions[choice](passengers)
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except EOFError:  # hết input (vd. chạy bằng pipe) thì đóng quầy luôn
            print("\nĐóng quầy check-in. Chúc chuyến bay tốt đẹp!")
            break
        print()


if __name__ == "__main__":
    main()
