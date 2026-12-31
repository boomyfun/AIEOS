---
id: REQ-027
version: v1
title: Xem mình đã có cuốn sách nào chưa, trước khi mua
---

# 1. Ý của người nhờ

"Tôi hay mua trùng sách. Trên máy tôi có một tệp chữ, mỗi dòng ghi tên một cuốn sách tôi đang có. Trước khi mua, tôi muốn gõ vài chữ trong tên sách để biết mình đã có cuốn nào có những chữ ấy chưa, và nó nằm ở dòng mấy. Tôi cũng muốn biết cả tệp có bao nhiêu cuốn, và tên nào bị ghi hai lần. Chỉ đọc thôi, đừng sửa gì trong tệp của tôi."

Khi được hỏi ai dùng và dùng ở đâu, người đó trả lời: "Một mình tôi, trên máy của tôi, không cần mạng."

Khi được hỏi muốn dùng thế nào, người đó trả lời: "Gõ một câu lệnh ngắn là được."

Khi được hỏi lúc nào hai cái tên là một cuốn, người đó trả lời: "Chữ hoa hay chữ thường, thừa vài dấu cách thì vẫn là một cuốn. Thiếu dấu hay khác chữ thì là cuốn khác."

# 2. Khi việc xong, những điều sau là đúng

Các ví dụ dưới đây cùng dùng một tệp tên `sach.txt`, có sáu dòng (dòng 4 để trống, dòng 3 có dấu cách thừa ở đầu, cuối và giữa chữ):

```
1: Dế Mèn Phiêu Lưu Ký
2: Số đỏ
3:   dế  MÈN phiêu lưu ký 
4:
5: Tắt đèn
6: So do
```

**P1. Tìm theo vài chữ.** Người dùng gõ `sach tim sach.txt mèn` và thấy mọi cuốn có chữ "mèn" trong tên, mỗi cuốn một dòng, theo thứ tự dòng trong tệp:
```
dòng 1: Dế Mèn Phiêu Lưu Ký
dòng 3:   dế  MÈN phiêu lưu ký 
```
Tên được hiện đúng như đã ghi trong tệp. Số dòng là số dòng thật trong tệp, tính từ 1, kể cả dòng để trống.

**P2. Chữ hoa, chữ thường và dấu cách khi tìm.** Gõ `sach tim sach.txt   DẾ  mèn ` cho kết quả giống hệt P1: chữ hoa hay thường không khác nhau, dấu cách thừa ở đầu, ở cuối và giữa các chữ không tính. Chữ gõ phải có mặt trong tên theo đúng thứ tự đã gõ; nó có thể nằm giữa một chữ, không cần là cả chữ.

**P3. Thiếu dấu là khác.** Gõ `sach tim sach.txt do` chỉ thấy `dòng 6: So do`, không thấy "Số đỏ" ở dòng 2.

**P4. Không có cuốn nào khớp.** Gõ `sach tim sach.txt Harry` thì thấy đúng một dòng: `Chưa có cuốn nào có những chữ đó.`

**P5. Không gõ chữ nào để tìm.** Gõ `sach tim sach.txt` (không có chữ nào sau tên tệp, hoặc chỉ có dấu cách) thì thấy đúng một dòng: `Bạn chưa gõ chữ nào để tìm.`

**P6. Đếm số cuốn.** Gõ `sach dem sach.txt` thì thấy `Có 5 cuốn.` Dòng trống và dòng chỉ có dấu cách không tính. Cuốn bị ghi hai lần được tính hai lần. Dòng cuối cùng được tính dù không có chỗ xuống dòng sau nó.

**P7. Tên bị ghi nhiều lần.** Gõ `sach trung sach.txt` thì thấy mỗi tên bị ghi từ hai lần trở lên một dòng, theo thứ tự lần ghi đầu tiên trong tệp, gồm tên như ghi ở lần đầu và số dòng của mọi lần ghi:
```
Dế Mèn Phiêu Lưu Ký — dòng 1, 3
```
"Cùng một tên" theo đúng cách ở P2 và P3.

**P8. Không có tên nào bị ghi nhiều lần.** Nếu không tên nào bị ghi từ hai lần, `sach trung` thấy đúng một dòng: `Không có tên nào bị ghi hai lần.`

**P9. Tệp trống.** Nếu tệp không có dòng nào, hoặc chỉ có dòng trống, thì `sach dem` cho `Có 0 cuốn.`, `sach trung` cho dòng ở P8, và `sach tim` cho dòng ở P4 (hoặc ở P5 nếu chưa gõ chữ nào).

**P10. Không thấy tệp, hoặc không đọc được.** Nếu tên tệp không có trên máy, người dùng thấy `Không tìm thấy tệp: <tên đã gõ>.` Nếu tệp có nhưng không mở đọc được, hoặc có chỗ không đọc được thành chữ, hoặc tên đó là một thư mục, người dùng thấy `Không đọc được tệp: <tên đã gõ>.` Cả hai trường hợp chỉ có một dòng đó, không có kết quả nào khác.

**P11. Gõ sai cách.** Nếu người dùng không gõ gì sau `sach`, gõ một việc không có (không phải `tim`, `dem`, `trung`), quên tên tệp, hoặc gõ thừa sau `dem` hay `trung`, thì chỉ thấy:
```
Cách dùng:
  sach tim <tệp> <chữ trong tên sách>
  sach dem <tệp>
  sach trung <tệp>
```
Tên tệp có dấu cách thì đặt giữa hai dấu nháy kép.

**P12. Không sửa gì.** Dù kết quả là gì, kể cả khi có lỗi, hoặc người dùng dừng giữa chừng, tệp của họ vẫn y nguyên từng chữ, từng dòng; và việc này không tạo thêm tệp nào, không ghi lại gì trên máy của họ. Ví dụ: sau mọi lần gõ ở P1 đến P11, mở `sach.txt` ra thì vẫn thấy sáu dòng như trên.

**P13. Không cần mạng.** Việc này chạy hoàn toàn trên máy người dùng và không gửi hay nhận gì qua mạng. Ví dụ: rút dây mạng, mọi ví dụ ở trên vẫn cho kết quả y như cũ.

**P14. Dừng giữa chừng.** Nếu người dùng dừng lúc kết quả đang hiện, có thể họ chỉ thấy một phần kết quả; tệp thì vẫn y nguyên như ở P12.

# 3. Việc này không làm

- Không sửa, xoá, gộp hay sắp lại gì trong tệp của người dùng, và không bỏ tên bị ghi trùng đi (đã hứa ở P12).
- Không gửi hay nhận gì qua mạng (đã hứa ở P13).
- Không coi hai tên thiếu dấu hay khác chữ là một cuốn.
- Không đoán tên gần giống, không sửa lỗi chính tả.
- Không tìm theo tác giả, năm hay giá; chỉ có tên sách, như người dùng ghi.
- Không khuyên nên mua hay không mua; chỉ cho thấy những gì có trong tệp.
- Mỗi lần gõ chỉ làm với một tệp.

# 4. Những điều đã chọn thay người dùng

Người nhờ không nói các điều sau; mỗi dòng ghi điều đã chọn và điều khác có thể đã chọn.

- Gõ thế nào: ba việc riêng, `sach tim <tệp> <chữ>`, `sach dem <tệp>`, `sach trung <tệp>`; có thể đã chọn một việc cho ra cả ba, hoặc đặt tên khác.
- Tên việc viết không dấu (`tim`, `dem`, `trung`) cho dễ gõ; có thể đã chọn có dấu.
- Tên tệp do người dùng gõ mỗi lần, đứng ngay sau tên việc; có thể đã chọn một tệp cố định ở một chỗ định sẵn.
- Tên tệp có dấu cách thì đặt giữa dấu nháy kép; có thể đã chọn cách khác.
- Chữ để tìm là mọi thứ gõ sau tên tệp; nhiều chữ cách nhau dấu cách được hiểu là một cụm; có thể đã chọn cuốn nào có đủ các chữ, theo thứ tự nào cũng được.
- Chữ gõ phải nằm trong tên theo đúng thứ tự đã gõ, và được nằm giữa một chữ (P2); có thể đã chọn chỉ khớp cả chữ, hoặc chỉ khớp từ đầu tên.
- Hiểu "thừa dấu cách" là dấu cách ở đầu, ở cuối và nhiều dấu cách liền nhau trong tên, và dấu tab được coi như dấu cách; có thể đã chọn chỉ bỏ dấu cách ở hai đầu, hoặc không coi tab như dấu cách.
- Hai chữ nhìn giống hệt nhau thì coi như một, dù trong máy được ghi theo cách nào; có thể đã chọn coi từng kiểu ghi là khác nhau.
- Chữ "Đ" hoa và "đ" thường được coi như một, như mọi chữ hoa và thường khác; có thể đã chọn coi là khác.
- Dòng trống và dòng chỉ có dấu cách không phải là cuốn, nhưng vẫn chiếm một số dòng (P1, P6); có thể đã chọn không tính chúng vào số dòng, hoặc báo lỗi.
- Số dòng tính từ 1.
- `tim` cho mọi cuốn khớp, theo thứ tự dòng, không giới hạn số lượng; có thể đã chọn chỉ cho cuốn đầu tiên, hoặc chỉ cho tối đa một số cuốn.
- Hiện đúng cả dòng như đã ghi (kể cả dấu cách thừa); có thể đã chọn hiện gọn lại.
- Dòng kết quả của `tim` có dạng `dòng <số>: <tên>`; có thể đã chọn dạng khác (số ở cuối, nhiều cột).
- `tim` không in thêm tổng số cuốn khớp; có thể đã chọn in thêm.
- Số cuốn là số dòng có chữ, kể cả cuốn ghi trùng (P6); có thể đã chọn đếm mỗi tên một lần, hoặc cho cả hai số.
- `trung` hiện tên như ghi ở lần đầu, kèm số dòng của mọi lần, theo thứ tự lần ghi đầu (P7); có thể đã chọn hiện cả dòng từng lần, hoặc sắp theo chữ cái, hoặc chỉ hiện số lần.
- Tên ghi ba lần trở lên cũng là một dòng ở `trung`, không phải nhiều dòng.
- Lời nhắn tiếng Việt có dấu, đúng từng chữ như đã viết ở P4, P5, P8, P10, P11; có thể đã chọn lời khác, hoặc tiếng Anh.
- Khi tệp trống không có lời nhắn riêng; các việc cho kết quả "không có" như ở P9; có thể đã chọn nói rõ "tệp trống".
- Khi tệp không thấy hoặc không đọc được, chỉ một dòng, không kèm lý do chi tiết (P10); có thể đã chọn nói rõ vì sao (không có quyền, là thư mục, chữ hỏng).
- Một tệp có chỗ không đọc được thành chữ thì không cho kết quả một phần nào (P10); có thể đã chọn bỏ qua dòng hỏng và vẫn làm tiếp.
- Gõ sai cách thì chỉ hiện bản hướng dẫn ở P11, không kèm lời giải thích lỗi nào; có thể đã chọn nói rõ gõ sai ở đâu.
- Không giới hạn cố ý số dòng của tệp hay độ dài của tên; tệp rất lớn có thể chậm; có thể đã chọn đặt giới hạn và báo khi vượt.
- Khi dừng giữa chừng thì chỉ có phần đã hiện (P14); có thể đã chọn không hiện gì cho đến khi xong.
- Chỉ trên máy của người dùng, không hứa gì về máy khác hay máy nhiều người cùng dùng.
- Việc này không viết ra tệp nào, kể cả để nhớ lần trước (P12); có thể đã chọn nhớ những lần tìm.

# 5. Điều chỉ người nhờ mới có thể đưa

- Tệp danh sách sách của họ: chỉ họ có nó và biết nó nằm ở đâu trên máy.
