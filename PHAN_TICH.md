# Phân tích và thiết kế: nhập lô mã đơn Ahamove

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem các mã đã nhập | Không có | Mỗi dòng `<stt>. <mã>`, cuối cùng `Có <n> mã` | Không có |
| 2. Kiểm tra lô | Chuỗi các mã cách nhau bởi dấu phẩy | `Lô <n> mã: không có mã lặp` hoặc `Lô <n> mã: mã thứ <j> lặp lại mã thứ <i> (<mã>)` | Bẫy 1: `ah000201` và `AH000201` là một mã. Bẫy 2: báo lần lặp gặp đầu tiên. Bẫy 4: `Lỗi: Lô không có mã nào`, `Lỗi: Mã đơn không hợp lệ: <chuỗi đã nhập>` |
| 3. Nhập lô | Chuỗi các mã cách nhau bởi dấu phẩy | `Đã nhập <a> mã, bỏ <b> mã trùng`; nếu `b > 0` in thêm `Mã bị bỏ: ...` | Bẫy 3: mã lặp trong lô chỉ thêm một lần, mã đã có bị bỏ, giữ đúng thứ tự gặp. Bẫy 4: báo lỗi và không nhập mã nào. Bẫy 5: 200.000 mã trong 2 giây |
| 4. Tra một mã | Chuỗi một mã | `Mã <mã> ở vị trí <i>` hoặc `Chưa có mã <mã>` | Bẫy 1: chuẩn hóa trước khi tra. Mã sai: `Lỗi: Mã đơn không hợp lệ: <chuỗi đã nhập>`. Bẫy 5: không duyệt list |
| 5. Thoát | Không có | `Hệ thống có <n> mã. Tạm biệt!` | Không có |
| Menu | Chuỗi lựa chọn | Thực hiện chức năng 1 đến 5 | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```
stock     <- make_stock()
known     <- tập các mã trong stock
positions <- từ điển mã -> số thứ tự (từ 1)

lặp:
    in menu, đọc lựa chọn
    nếu "1": in stock và số mã
    nếu "2": codes <- parse_batch(chuỗi nhập)
             kết quả <- first_duplicate(codes), in thông báo
    nếu "3": codes <- parse_batch(chuỗi nhập)
             nhớ old_size <- độ dài stock
             import_batch(stock, known, codes)
             ghi vị trí các mã từ old_size trở đi vào positions
             in số mã đã nhập, số mã bị bỏ
    nếu "4": position_of(positions, chuỗi nhập), in thông báo
    nếu "5": thoát vòng lặp
    khác:    in "Lựa chọn không hợp lệ..."
    nếu có ValueError: in "Lỗi: <thông báo>", quay lại menu
in "Hệ thống có <n> mã. Tạm biệt!"
```

`parse_batch` chuẩn hóa **toàn bộ** lô trước khi trả về. Vì vậy lô có một mã sai sẽ bị báo lỗi trước khi `import_batch` được gọi, không mã nào được nhập.

## 3. Các bước, lưu đồ của first_duplicate; chạy tay

**Các bước**

- B1: Tạo từ điển rỗng `first_seen` (mã -> vị trí gặp lần đầu).
- B2: Lấy mã tiếp theo và vị trí của nó (từ 1). Nếu đã hết mã thì sang B5.
- B3: Nếu mã đã có trong `first_seen`: trả về `(first_seen[mã], vị trí)` và dừng.
- B4: Ghi `first_seen[mã] = vị trí`, quay lại B2.
- B5: Trả về `None`.

**Lưu đồ**

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[first_seen = từ điển rỗng]
    B --> C{Còn mã chưa duyệt?}
    C -- Không --> N([Trả None])
    C -- Có --> D[Lấy mã và vị trí]
    D --> E{Mã có trong first_seen?}
    E -- Có --> F([Trả vị trí lần đầu, vị trí lặp])
    E -- Không --> G[first_seen ghi mã = vị trí]
    G --> C
```

**Chạy tay** với lô `201, 202, 203, 202, 201` (viết tắt ba chữ số cuối của mã):

| Mã thứ | Mã | Đã gặp chưa? | Từ điển sau bước |
|---|---|---|---|
| 1 | 201 | Chưa | {201: 1} |
| 2 | 202 | Chưa | {201: 1, 202: 2} |
| 3 | 203 | Chưa | {201: 1, 202: 2, 203: 3} |
| 4 | 202 | Rồi, ở vị trí 2 | Không đổi, trả về (2, 4) |

Mã thứ 5 không được duyệt vì hàm đã dừng ở mã thứ 4. Kết quả: mã thứ 4 lặp lại mã thứ 2.

## 4. Ba cấu trúc dữ liệu song song

| Cấu trúc | Câu hỏi nó trả lời | Khi nào cập nhật |
|---|---|---|
| list `stock` | Hệ thống có những mã nào, theo thứ tự nhập? Có bao nhiêu mã? | Khi `import_batch` thêm một mã mới (thêm vào cuối) |
| tập `known` | Mã này đã có chưa? | Cùng lúc với `stock`, ngay trong vòng lặp của `import_batch` |
| từ điển `positions` | Mã này ở vị trí thứ mấy? | Sau mỗi lần nhập lô, chỉ ghi thêm các mã mới |

- List giữ được thứ tự nhưng muốn tìm một mã phải duyệt lần lượt.
- Tập và từ điển tra bằng bảng băm, trung bình O(1), nên bù cho điểm chậm đó.
- `known` phải cập nhật ngay sau mỗi mã để bắt được mã lặp trong chính lô đang nhập.
- Khóa của `positions` cũng cho biết mã đã có hay chưa. Bài vẫn tách `known` để giữ đúng tham số của `import_batch` theo đề.
- Kiểm tra lô và tra mã không thay đổi cấu trúc nào.

## 5. Số phép so và Big-O

Bản cũ so từng mã với mọi mã đứng trước. Với lô n mã không lặp, số phép so là:

0 + 1 + ... + (n - 1) = n(n - 1) / 2

Với n = 200.000: 200.000 × 199.999 / 2 = **19.999.900.000** phép so (gần 20 tỷ).

Ký hiệu: b là số mã trong lô, n là số mã đã có trong hệ thống.

| Thao tác | Cách cũ | Cách mới (trung bình) |
|---|---|---|
| Kiểm tra lô | O(b²) | O(b) |
| Nhập lô (tra trong list) | O(b × (n + b)) | O(b) |
| Tra một mã | O(n) | O(1) |

Đổi lại, cách mới tốn thêm bộ nhớ: O(b) cho từ điển khi kiểm tra lô, O(n) cho `known` và `positions`.
