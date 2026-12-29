"""Chương trình menu dòng lệnh nhập lô mã đơn Ahamove. Chạy: python main.py"""
from nhap_lo import make_stock, normalize, parse_batch, first_duplicate, import_batch, position_of


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== AHAMOVE - NHẬP LÔ MÃ ĐƠN =====")
    print("1. Xem các mã đã nhập")
    print("2. Kiểm tra lô")
    print("3. Nhập lô")
    print("4. Tra một mã")
    print("5. Thoát")


def show_stock(stock):
    """Chức năng 1: in các mã đã nhập theo thứ tự."""
    for number, code in enumerate(stock, 1):
        print(f"{number}. {code}")
    print(f"Có {len(stock)} mã")


def check_batch():
    """Chức năng 2: báo lần lặp đầu tiên trong lô, không nhập vào hệ thống."""
    codes = parse_batch(input("Các mã (cách nhau bởi dấu phẩy): "))
    result = first_duplicate(codes)
    if result is None:
        print(f"Lô {len(codes)} mã: không có mã lặp")
    else:
        first, repeat = result
        print(f"Lô {len(codes)} mã: mã thứ {repeat} lặp lại mã thứ {first} ({codes[first - 1]})")


def add_batch(stock, known, positions):
    """Chức năng 3: nhập lô, sau đó ghi vị trí của các mã mới vào positions."""
    codes = parse_batch(input("Các mã (cách nhau bởi dấu phẩy): "))
    old_size = len(stock)
    added, skipped = import_batch(stock, known, codes)
    # Chỉ duyệt phần vừa thêm, không dựng lại cả từ điển
    for index in range(old_size, len(stock)):
        positions[stock[index]] = index + 1
    print(f"Đã nhập {added} mã, bỏ {len(skipped)} mã trùng")
    if skipped:
        print("Mã bị bỏ: " + ", ".join(skipped))


def find_code(positions):
    """Chức năng 4: tra vị trí một mã bằng từ điển."""
    text = input("Mã cần tra: ")
    position = position_of(positions, text)
    code = normalize(text)
    if position is None:
        print(f"Chưa có mã {code}")
    else:
        print(f"Mã {code} ở vị trí {position}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>". Giữ tập known và từ điển positions song song với list stock."""
    stock = make_stock()
    known = set(stock)
    positions = {code: number for number, code in enumerate(stock, 1)}

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                show_stock(stock)
            elif choice == "2":
                check_batch()
            elif choice == "3":
                add_batch(stock, known, positions)
            elif choice == "4":
                find_code(positions)
            elif choice == "5":
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except (EOFError, KeyboardInterrupt):
            # Hết dữ liệu nhập hoặc bấm Ctrl+C: thoát êm
            print()
            break

    print(f"Hệ thống có {len(stock)} mã. Tạm biệt!")


if __name__ == "__main__":
    main()
