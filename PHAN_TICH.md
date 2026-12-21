# Phân tích và thiết kế: tài khoản cảnh báo VietinBank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Kiểm tra giao dịch** | `account_text` (`str`), `amount_text` (`str`) | - Bị chặn: `CHẶN: tài khoản <số> nằm trong danh sách cảnh báo`<br>- Hợp lệ: `Cho phép chuyển <tiền>đ tới <số>` | - Sai tài khoản (ít hơn 9, hơn 14 số, có chữ, rỗng): `Lỗi: Số tài khoản phải gồm 9 đến 14 chữ số`<br>- Sai tiền (< 10000, âm, thập phân, chữ, rỗng): `Lỗi: Số tiền phải là số nguyên từ 10000 trở lên` |
| **2. Thêm tài khoản cảnh báo** | `account_text` (`str`) | `Đã thêm <số>. Danh sách có <n> tài khoản.` | - Sai định dạng: `Lỗi: Số tài khoản phải gồm 9 đến 14 chữ số`<br>- Trùng tài khoản (dù viết khác dấu cách/gạch): `Lỗi: Tài khoản đã có trong danh sách cảnh báo` |
| **3. Kiểm tra một lô** | `batch_text` (`str`): các số cách nhau dấu `,` | `Chặn <k>/<tổng>: <số1>, <số2>, ...` (giữ thứ tự nhập; rỗng thì `không có`) | - Có phần tử rỗng (`,,`) hoặc sai định dạng: `Lỗi: Số tài khoản phải gồm 9 đến 14 chữ số` |
| **4. Đo list và set** | Không nhập (dùng `SIZES = (10000, 20000, 40000)`, `queries = 2000`) | Bảng `n | list (ms) | set (ms)` cho từng kích thước | Dữ liệu dựng ngoài phần tính giờ để chỉ đo đúng chi phí `in` |
| **5. Thoát** | `choice` (`str`): `"5"` | `Đã đóng công cụ kiểm tra. Tạm biệt!` | Nhập ngoài `1`–`5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `index = build_index(make_blacklist())` để chuẩn hóa toàn bộ số tài khoản mẫu và lưu vào `set`.
2. Vòng lặp `while True`:
   - In menu bằng `show_menu()`, đọc `choice`.
   - `choice == "1"`: nhập tài khoản và số tiền → gọi `check_transfer(index, account_text, amount_text)` trong `try...except ValueError`.
   - `choice == "2"`: nhập tài khoản → gọi `add_to_blacklist(index, account_text)` trong `try...except ValueError`.
   - `choice == "3"`: nhập chuỗi lô → gọi `screen_batch(index, batch_text)` trong `try...except ValueError` rồi in kết quả.
   - `choice == "4"`: gọi `bench(SIZES, queries=2000)` và in bảng kết quả.
   - `choice == "5"`: in lời chào tạm biệt và `break`.
   - Khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Số đo trên máy của bạn

*(Số đo tham chiếu trên Python 3.13 từ đề bài; bạn chạy chức năng `4` trên máy để cập nhật số thực tế của mình)*

| n | list (ms) | set (ms) | Tỉ lệ list khi n gấp đôi |
|---|---|---|---|
| 10000 | 170.2 | 0.22 | — |
| 20000 | 310.7 | 0.28 | ~1.83x |
| 40000 | 664.5 | 0.24 | ~2.14x |

## 4. Big-O của in trên list và set

- **Toán tử `in` trên `list`**: **$O(n)$** — phải duyệt tuần tự từng phần tử từ đầu đến cuối danh sách. Khi tra $q$ số trên danh sách $n$ số, tổng chi phí là **$O(q \cdot n)$**.
- **Toán tử `in` trên `set`**: **$O(1)$** trung bình — dùng bảng băm (hash table) để truy cập trực tiếp. Khi tra $q$ số trên danh sách $n$ số, tổng chi phí là **$O(q)$**, gần như không phụ thuộc vào $n$.

## 5. Kết luận gửi ban quản lý

Khi quy mô danh sách cảnh báo tăng gấp đôi (từ 10.000 lên 20.000 rồi 40.000 tài khoản), thời gian tra cứu bằng `list` cũng tăng tuyến tính gần gấp đôi mỗi lần (từ 170.2 ms lên 664.5 ms cho 2.000 lượt tra). Trong khi đó, `set` giữ thời gian gần như không đổi quanh mức **0.22–0.28 ms** (nhanh hơn hàng nghìn lần). Với hàng trăm nghìn tài khoản cảnh báo và hàng triệu giao dịch mỗi ngày trên VietinBank iPay, việc chuyển đổi sang `set` là bắt buộc để đảm bảo kiểm tra tức thời và tránh nghẽn hệ thống.
