# Phân tích & thiết kế — Vietjet Check-in CLI (VJ123)

Dữ liệu: list các hành khách `[mã, họ tên, kg]`, **luôn xếp tăng dần theo mã**. Gọi n là số hành khách.
Hàm nghiệp vụ (trong `check_in.py`) chỉ trả giá trị hoặc ném `ValueError(<thông báo>)`; `main.py` lo nhập/xuất và in thêm tiền tố `Lỗi: `.

## 1. Input / Output từng chức năng

### Chức năng 1 — Xem danh sách (`first_k`, `last_k`, `parse_count`)
| Trường hợp | Input | Output |
|---|---|---|
| Toàn bộ | `1` → `1` | n dòng `i. MÃ \| Tên \| kg kg` + `Tổng: <n> hành khách` |
| k người đầu | `1` → `2` → `3` | 3 dòng đầu, số thứ tự 1..3 |
| k người cuối | `1` → `3` → `2` | 2 dòng cuối, số thứ tự thật (5, 6) |
| k > n | `1` → `3` → `99` | in tất cả n người |
| Bẫy 4: k sai (`0`, `-1`, `abc`, `2.5`, rỗng) | | `Lỗi: Số hành khách phải là số nguyên dương` |
| Bẫy 4: menu phụ sai | `1` → `9` | `Lựa chọn không hợp lệ.` |

### Chức năng 2 — Check-in (`check_in`)
| Trường hợp | Input (mã, tên, kg) | Output |
|---|---|---|
| Thường | `EF100`, `Võ Thị Em`, `12` | `Đã check-in EF100 ở vị trí 5/7.` |
| Bẫy 1: mã sai | `A1234` / `AB12` | `Lỗi: Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số` (hỏi mã xong báo ngay) |
| Bẫy 2: mã trùng | `dn452`, … | `Lỗi: Mã DN452 đã check-in` |
| Bẫy 2: tên trống | `EF100`, `"   "`, `10` | `Lỗi: Họ tên không được để trống` |
| Bẫy 2: hành lý sai | `41`, `-1`, `12.5`, `abc` | `Lỗi: Hành lý phải là số nguyên từ 0 đến 40` |
| Bẫy 3: nhỏ nhất | `AA000`, …, `5` | `Đã check-in AA000 ở vị trí 1/7.` |
| Bẫy 3: lớn nhất | `ZZ999`, …, `40` | `Đã check-in ZZ999 ở vị trí <n>/<n>.` |

Mã gõ chữ thường vẫn hợp lệ (tự chuyển sang chữ hoa). Khi có lỗi, danh sách giữ nguyên vì mọi kiểm tra chạy **trước** khi chèn.

### Chức năng 3 — Tra cứu (`linear_search`, `early_stop_search`)
| Trường hợp | Output |
|---|---|
| Tìm thấy | `Tìm tuần tự: DN452 \| Phạm Ngọc Dung \| 20 kg (so sánh 4 mã).` |
| Không thấy | `Tìm có dừng sớm: không có CA000 (so sánh 3 mã).` |
| Bẫy 1: mã sai | `Lỗi: Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số` |
| Bẫy 4: menu phụ sai | `Lựa chọn không hợp lệ.` |

### Chức năng 4 — Thống kê (`baggage_stats`)
Output: `Tổng hành lý: <tổng> kg. Vượt 20 kg: <số> hành khách.` (dữ liệu mẫu: 115 kg, 2 hành khách). Danh sách rỗng cho ra 0 kg và 0 hành khách.

### Chức năng 5 — Thoát
`Đóng quầy check-in. Chúc chuyến bay tốt đẹp!`. Menu chính sai → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`

## 2. Luồng chương trình

```
passengers ← make_passengers()
lặp mãi:
    in MENU; đọc lựa chọn
    nếu "5": in lời chào, thoát
    nếu "1".."4": gọi hàm chức năng tương ứng
    ngược lại: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    bắt ValueError e → in "Lỗi: " + e     (không bao giờ dừng vì lỗi nhập)
    bắt EOFError     → in lời chào, thoát  (hết input khi chạy bằng pipe)
    in dòng trống
```

Check-in:
```
code ← chuẩn hóa + kiểm tra định dạng
kiểm tra tên khác rỗng; hành lý là số nguyên trong [0, 40]
i ← 0; khi i < n và mã[i] < code: i ← i + 1
nếu i < n và mã[i] == code: lỗi "đã check-in"
chèn tại i; trả về i + 1
```

## 3. Số lần so sánh — 6 hành khách mẫu

Mã: `AB123, BK207, CK310, DN452, HV518, QT609`. Mỗi phần tử xét tính 1 lần so sánh mã.

| Mã cần tìm | Tìm tuần tự | Tìm có dừng sớm | Ghi chú |
|---|---|---|---|
| `DN452` (có, vị trí 4) | 4 | 4 | Tìm thấy: hai cách bằng nhau |
| `CA000` (không có, nằm giữa) | 6 | 3 | Dừng ở CK310 > CA000 |
| `AA000` (không có, nhỏ hơn mọi mã) | 6 | **1** | Dừng ngay ở AB123 |
| `ZZ999` (không có, lớn hơn mọi mã) | 6 | 6 | Không có mã nào lớn hơn để dừng |

- **Dừng sớm có lợi** khi mã **không có** và nhỏ (nằm ở đầu hoặc giữa danh sách): trung bình tốn khoảng n/2 lần so sánh thay vì luôn tốn n.
- **Không có lợi** khi mã có trong danh sách (hai cách dừng ở cùng một chỗ) hoặc mã lớn hơn mọi mã (vẫn phải duyệt hết).
- **Big-O xấu nhất:** cả hai cách đều **O(n)**. Dừng sớm chỉ giảm hằng số hoặc trường hợp trung bình, không đổi bậc. (Muốn O(log n) phải dùng tìm nhị phân.)

## 4. Chi phí check-in giữ thứ tự

- Tìm vị trí: duyệt từ đầu tới mã đầu tiên ≥ mã mới, nên tốn tối đa n lần so sánh, tức **O(n)**.
- Chèn: `list.insert(i, …)` phải dời n − i phần tử về sau một ô, tối đa n lần dời, tức **O(n)**.
- Tổng số bước so sánh và dời luôn ≈ i + (n − i) = **n**, dù chèn ở đâu. Chèn ở đầu thì ít so sánh nhưng phải dời nhiều phần tử, chèn ở cuối thì ngược lại. Vì vậy check-in là **O(n)**.

## 5. Vì sao chức năng 4 chỉ cần bộ nhớ phụ O(1)

`baggage_stats` duyệt danh sách đúng một lần và chỉ giữ 2 biến đếm (`total_kg`, `heavy_count`), cùng biến lặp. Hàm không tạo list phụ (không lọc, không dùng list comprehension), nên bộ nhớ thêm không phụ thuộc n, tức **O(1)**. Thời gian là O(n).
