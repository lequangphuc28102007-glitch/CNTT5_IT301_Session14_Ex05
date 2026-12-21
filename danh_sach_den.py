import timeit


def make_blacklist():
    """Có sẵn. Danh sách tài khoản cảnh báo mẫu (có số viết kèm dấu cách, dấu gạch)."""
    return ["1903 5566 7788", "0071000123456", "108-869-123-456", "19035566778899", "123456789", "9704 1234 5678"]


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn."""
    return f"{amount:,}".replace(",", ".")


def normalize_account(text):
    """Bỏ dấu cách, dấu gạch; hợp lệ khi gồm 9 đến 14 chữ số."""
    cleaned = text.replace(" ", "").replace("-", "")
    if not cleaned.isdigit() or not (9 <= len(cleaned) <= 14):
        raise ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")
    return cleaned


def build_index(accounts):
    """Set các số tài khoản đã chuẩn hóa (tạo một lần, tra nhiều lần)."""
    return {normalize_account(acc) for acc in accounts}


def check_transfer(index, account_text, amount_text):
    """Dòng kết quả kiểm tra một giao dịch."""
    account = normalize_account(account_text)
    raw_amount = amount_text.strip()
    if not raw_amount.isdigit():
        raise ValueError("Số tiền phải là số nguyên từ 10000 trở lên")
    amount = int(raw_amount)
    if amount < 10000:
        raise ValueError("Số tiền phải là số nguyên từ 10000 trở lên")

    if account in index:
        return f"CHẶN: tài khoản {account} nằm trong danh sách cảnh báo"
    return f"Cho phép chuyển {money(amount)}đ tới {account}"


def add_to_blacklist(index, account_text):
    """Thêm tài khoản cảnh báo; trả số đã chuẩn hóa."""
    account = normalize_account(account_text)
    if account in index:
        raise ValueError("Tài khoản đã có trong danh sách cảnh báo")
    index.add(account)
    return account


def screen_batch(index, batch_text):
    """Kiểm tra một lô số tài khoản cách nhau dấu phẩy; trả (số bị chặn, tổng số, list số bị chặn theo thứ tự)."""
    parts = batch_text.split(",")
    blocked = []
    for part in parts:
        account = normalize_account(part)
        if account in index:
            blocked.append(account)
    return (len(blocked), len(parts), blocked)


def bench(sizes, queries=2000):
    """Mỗi n: (n, ms tra queries lần bằng `in` trên list, ms tra bằng `in` trên set). Dữ liệu dựng ngoài phần tính giờ."""
    results = []
    for n in sizes:
        data_list = [f"{100000000 + i}" for i in range(n)]
        data_set = set(data_list)
        # Tạo danh sách truy vấn xen kẽ số không tồn tại và số nằm ở cuối danh sách
        test_queries = [f"{900000000 + i}" for i in range(queries)]

        list_ms = timeit.timeit(
            lambda: [q in data_list for q in test_queries],
            number=1
        ) * 1000

        set_ms = timeit.timeit(
            lambda: [q in data_set for q in test_queries],
            number=1
        ) * 1000

        results.append((n, round(list_ms, 2), round(set_ms, 2)))
    return results