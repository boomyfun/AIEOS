# The text of round 2 of the concept of the first small program, not accepted

- **This text is not accepted and not judged.** The round ended before any review, since its session changed a line that it was not to touch. Nobody knows whether this text is better or worse than that of round 1. No number of faults exists for it. (D-12147; docs/runs/fifteenth-real-run-result.md)
- What goes on is the text of round 1, together with its list: docs/proposals/INT-027-read-first.md.
- It is a trial. Nobody has approved it, and what it describes is not built and will not be built from it.
- The person in it and the person's words are made up by an AI model. They are no words of the owner of AIEOS.
- It was written by the session of TASK-394 as docs/proposals/INT-028-concept.md in a folder of its own. Its commit, 642f9164de1fcb0e25d2f94640f74c17fcedf70d, is not on GitHub. Its SHA-256 is d343a69478054545dc11537585b707766ab78a0c0f4d3923b5ee242e26bb5ab7. A later concept on main can get the number INT-028 again; it is then another one.

## The text

It is kept as the session wrote it, not one letter changed, between the two lines of marks. Its line numbers count from its first line, the one with ---, as line 1. In this file they are 13 higher.

````text
---
id: REQ-028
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

**P2. Chữ hoa, chữ thường và dấu cách khi tìm.** Gõ `sach tim sach.txt   DẾ  mèn ` cho kết quả giống hệt P1: chữ hoa hay thường không khác nhau, dấu cách thừa ở đầu, ở cuối và giữa các chữ không tính. Chữ gõ phải có mặt trong tên liền nhau, theo đúng thứ tự đã gõ; nó có thể nằm giữa một chữ, không cần là cả chữ.

**P3. Thiếu dấu là khác.** Gõ `sach tim sach.txt do` chỉ thấy `dòng 6: So do`, không thấy "Số đỏ" ở dòng 2. Khác chữ cũng là khác: gõ `sach tim sach.txt Tắt den` không thấy "Tắt đèn" ở dòng 5, mà thấy dòng ở P4. Vì vậy ai gõ không dấu mà không thấy cuốn mình tìm thì nên gõ lại có dấu; lời ở P4 nói rõ là tìm đúng dấu.

**P4. Không có cuốn nào khớp.** Gõ `sach tim sach.txt Harry` thì thấy đúng một dòng: `Không có cuốn nào có đúng cụm chữ đó, đúng dấu và đúng thứ tự đã gõ.`

Gõ `sach tim sach.txt mèn dế` cũng thấy đúng dòng này, dù tệp có cả "mèn" lẫn "dế" trong một tên: chữ gõ phải nằm liền nhau và theo đúng thứ tự (P2). Lời này chỉ nói về cụm chữ đã gõ, không nói rằng tệp không có cuốn nào gần giống.

**P5. Không gõ chữ nào để tìm.** Gõ `sach tim sach.txt` (không có chữ nào sau tên tệp, hoặc chỉ có dấu cách) thì thấy đúng một dòng: `Bạn chưa gõ chữ nào để tìm.` Điều này chỉ xảy ra khi tệp có và đọc được; nếu không thì P10 đến trước.

**P6. Đếm số cuốn.** Gõ `sach dem sach.txt` thì thấy `Có 5 cuốn.` Dòng trống và dòng chỉ có dấu cách không tính. Cuốn bị ghi hai lần được tính hai lần. Dòng cuối cùng được tính dù không có chỗ xuống dòng sau nó.

**P7. Tên bị ghi nhiều lần.** Gõ `sach trung sach.txt` thì thấy mỗi tên bị ghi từ hai lần trở lên một dòng, theo thứ tự lần ghi đầu tiên trong tệp, gồm tên như ghi ở lần đầu và số dòng của mọi lần ghi:
```
Dế Mèn Phiêu Lưu Ký — dòng 1, 3
```
"Cùng một tên" theo đúng cách ở P2 và P3.

**P8. Không có tên nào bị ghi nhiều lần.** Nếu không tên nào bị ghi từ hai lần, `sach trung` thấy đúng một dòng: `Không có tên nào bị ghi hai lần.`

**P9. Tệp trống.** Nếu tệp không có dòng nào, hoặc chỉ có dòng trống, thì `sach dem` cho `Có 0 cuốn.`, `sach trung` cho dòng ở P8, và `sach tim` cho dòng ở P4 (hoặc ở P5 nếu chưa gõ chữ nào).

**P10. Không thấy tệp, hoặc không đọc được.** Tên tệp là chữ đứng ngay sau tên việc (`tim`, `dem` hay `trung`), dù chữ đó có giống tên tệp hay không. Ví dụ: gõ `sach tim mèn phiêu` thì `mèn` được lấy làm tên tệp, nên thấy `Không tìm thấy tệp: mèn.` Nếu tên tệp không có trong thư mục người dùng đang ở khi gõ, hoặc không có ở nơi đã gõ (P15), người dùng thấy `Không tìm thấy tệp: <tên đã gõ>.` Nếu tệp có nhưng không mở đọc được, hoặc không đọc được thành chữ theo cách ở P16, hoặc tên đó là một thư mục, người dùng thấy `Không đọc được tệp: <tên đã gõ>.` Cả hai trường hợp chỉ có một dòng đó, không có kết quả nào khác, và dòng đó đến trước dòng ở P5 và P4.

**P11. Gõ sai cách.** Nếu người dùng không gõ gì sau `sach`, gõ một việc không có (không phải `tim`, `dem`, `trung`), không gõ gì sau tên việc (quên tên tệp), hoặc gõ thừa sau `dem` hay `trung`, thì chỉ thấy:
```
Cách dùng:
  sach tim <tệp> <chữ trong tên sách>
  sach dem <tệp>
  sach trung <tệp>
```
Tên tệp có dấu cách thì đặt giữa hai dấu nháy kép.
Chữ để tìm có các dấu `>`, `<`, `&`, `|` hay dấu nháy thì cũng đặt giữa hai dấu nháy kép (xem P17 và P18).

**P12. Không sửa gì.** Dù kết quả là gì, kể cả khi có lỗi, hoặc người dùng dừng giữa chừng, tệp của họ vẫn y nguyên từng chữ, từng dòng; và việc này không tạo thêm tệp nào, không ghi lại gì trên máy của họ. Ví dụ: sau mọi lần gõ ở P1 đến P11, mở `sach.txt` ra thì vẫn thấy sáu dòng như trên. Lời hứa này nói về chính việc này, không nói về cửa sổ gõ lệnh: trước khi việc này chạy, cửa sổ có thể làm khác (P18), và có thể nhớ lại những gì đã gõ.

**P13. Không cần mạng.** Việc này chạy hoàn toàn trên máy người dùng và không gửi hay nhận gì qua mạng. Ví dụ: rút dây mạng, mọi ví dụ ở trên vẫn cho kết quả y như cũ.

**P14. Dừng giữa chừng.** Nếu người dùng dừng lúc kết quả đang hiện, có thể họ chỉ thấy một phần kết quả; tệp thì vẫn y nguyên như ở P12.

**P15. Tệp nằm ở đâu.** Tên tệp được tìm trong thư mục mà người dùng đang ở khi gõ. Ví dụ: đang ở thư mục có `sach.txt`, gõ `sach tim sach.txt mèn` cho kết quả như P1. Tệp ở thư mục khác thì gõ cả nơi nó nằm, đặt giữa hai dấu nháy kép: `sach tim "Sách\sach.txt" mèn` (tệp `sach.txt` nằm trong thư mục `Sách`, ngay trong thư mục đang ở) cho kết quả y như P1; nơi nằm đầy đủ của tệp cũng được. Gõ `sach tim sach.txt mèn` khi đang ở thư mục khác, không có tệp đó, thì thấy `Không tìm thấy tệp: sach.txt.` (P10).

**P16. Kiểu lưu chữ đọc được.** Việc này đọc tệp lưu chữ theo kiểu tên UTF-8, kiểu lưu tiếng Việt thông dụng hiện nay; có hay không có dấu hiệu nhỏ ở đầu tệp đều được, và chỗ xuống dòng kiểu Windows hay kiểu khác đều như nhau. Ví dụ: sáu dòng ở trên, lưu theo kiểu UTF-8 nào, cũng cho kết quả y như P1. Tệp lưu theo kiểu khác mà có chữ không đọc được theo UTF-8 thì người dùng thấy `Không đọc được tệp: sach.txt.` (P10) và không thấy kết quả nào khác.

**P17. Chữ để tìm có dấu đặc biệt.** Chữ để tìm có dấu `>`, `<`, `&`, `|` hay dấu nháy thì đặt giữa hai dấu nháy kép; khi đó việc này nhận chữ đó nguyên vẹn. Ví dụ: gõ `sach tim sach.txt "Tom & Jerry"` thì việc này tìm cụm `Tom & Jerry`, không có cuốn nào như vậy nên thấy dòng ở P4, và `sach.txt` vẫn sáu dòng.

**P18. Chữ để tìm có dấu đặc biệt mà không đặt giữa nháy kép.** Cửa sổ gõ lệnh xử lý các dấu đó trước khi việc này chạy, nên việc này không cản được. Ví dụ: gõ `sach tim sach.txt So > sach.txt` thì không thấy gì và cửa sổ ghi đè lên `sach.txt`, làm mất danh sách; gõ `sach tim sach.txt 1 > 0` thì không thấy gì và cửa sổ làm ra một tệp mới tên `0`; gõ `sach tim sach.txt Tom & Jerry` thì tuỳ cửa sổ, lệnh bị cắt ở dấu `&` hoặc bị từ chối cả lệnh; dấu nháy mở mà không đóng thì tuỳ cửa sổ, hoặc báo lỗi, hoặc được đem đi tìm. Bản hướng dẫn ở P11 nhắc cách gõ để tránh điều này.

**P19. Một tệp mỗi lần.** Mỗi lần gõ chỉ làm với một tệp: chữ ngay sau tên việc là tên tệp, và với `tim` mọi chữ sau đó là chữ để tìm. Ví dụ: gõ `sach tim sach.txt khac.txt mèn` thì chỉ mở `sach.txt` và đem tìm cụm `khac.txt mèn`, nên thấy dòng ở P4, không có kết quả nào từ tệp thứ hai; gõ `sach dem sach.txt khac.txt` thì thấy bản hướng dẫn ở P11.

**P20. Không đoán tên gần giống.** Việc này chỉ cho cuốn có đúng cụm chữ đã gõ (P2, P3); không đoán, không sửa lỗi chính tả. Ví dụ: gõ `sach tim sach.txt Dế Mên` (gõ nhầm "Mên" thay vì "Mèn") thì thấy dòng ở P4, không thấy "Dế Mèn" ở dòng 1 và 3.

**P21. Chỉ có tên sách, không có lời khuyên.** Việc này chỉ tìm trong tên sách như người dùng ghi, và chỉ cho thấy những gì có trong tệp. Ví dụ: gõ `sach tim sach.txt Nam Cao` (tên một tác giả, không có trong tệp) thì thấy dòng ở P4. Mọi kết quả ở P1 đến P11 chỉ gồm tên, số dòng, số cuốn hay lời nhắn đã nêu, không có lời khuyên nên mua hay không mua.

# 3. Việc này không làm

- Không sửa, xoá, gộp hay sắp lại gì trong tệp của người dùng, và không bỏ tên bị ghi trùng đi (đã hứa ở P12).
- Không gửi hay nhận gì qua mạng (đã hứa ở P13).
- Không coi hai tên thiếu dấu hay khác chữ là một cuốn.
- Không đoán tên gần giống, không sửa lỗi chính tả (đã hứa ở P20).
- Không tìm theo tác giả, năm hay giá; chỉ có tên sách, như người dùng ghi.
- Không khuyên nên mua hay không mua; chỉ cho thấy những gì có trong tệp (đã hứa ở P21).
- Mỗi lần gõ chỉ làm với một tệp (đã hứa ở P19).

# 4. Những điều đã chọn thay người dùng

Người nhờ không nói các điều sau; mỗi dòng ghi điều đã chọn và điều khác có thể đã chọn.

- Gõ thế nào: lệnh tên `sach`, rồi một trong ba việc riêng, `sach tim <tệp> <chữ>`, `sach dem <tệp>`, `sach trung <tệp>`; có thể đã chọn một việc cho ra cả ba, hoặc đặt tên khác.
- Tên việc viết không dấu (`tim`, `dem`, `trung`) cho dễ gõ; có thể đã chọn có dấu.
- Tên tệp do người dùng gõ mỗi lần, đứng ngay sau tên việc, và được tìm trong thư mục người dùng đang ở khi gõ, hoặc ở nơi đã gõ đầy đủ (P15); có thể đã chọn một tệp cố định ở một chỗ định sẵn, hoặc tìm ở nhiều thư mục.
- Tên tệp có dấu cách thì đặt giữa dấu nháy kép; có thể đã chọn cách khác.
- Chữ để tìm là mọi thứ gõ sau tên tệp, đúng như đến tay việc này; nhiều chữ cách nhau dấu cách được hiểu là một cụm; chữ có dấu đặc biệt phải đặt giữa nháy kép (P17); có thể đã chọn cuốn nào có đủ các chữ, theo thứ tự nào cũng được.
- Chữ gõ phải nằm liền nhau trong tên theo đúng thứ tự đã gõ, và được nằm giữa một chữ (P2); có thể đã chọn chỉ khớp cả chữ, hoặc chỉ khớp từ đầu tên.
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
- Lời nhắn tiếng Việt có dấu, đúng từng chữ như đã viết ở P4, P5, P6, P8, P10, P11; có thể đã chọn lời khác, hoặc tiếng Anh.
- Khi tệp trống không có lời nhắn riêng; các việc cho kết quả "không có" như ở P9; có thể đã chọn nói rõ "tệp trống".
- Khi tệp không thấy hoặc không đọc được, chỉ một dòng, không kèm lý do chi tiết (P10); có thể đã chọn nói rõ vì sao (không có quyền, là thư mục, chữ hỏng).
- Việc này chỉ đọc tệp lưu chữ theo kiểu UTF-8, có hay không có dấu hiệu nhỏ ở đầu tệp, và coi chỗ xuống dòng kiểu Windows và kiểu khác như nhau (P16); tệp lưu kiểu khác, hoặc có chỗ không đọc được thành chữ, thì không cho kết quả một phần nào (P10); có thể đã chọn đoán kiểu lưu, nhận thêm các kiểu cũ, hoặc bỏ qua dòng hỏng và vẫn làm tiếp.
- Gõ sai cách thì chỉ hiện bản hướng dẫn ở P11, không kèm lời giải thích lỗi nào; có thể đã chọn nói rõ gõ sai ở đâu.
- Không giới hạn cố ý số dòng của tệp hay độ dài của tên; tệp rất lớn có thể chậm; có thể đã chọn đặt giới hạn và báo khi vượt.
- Khi dừng giữa chừng thì chỉ có phần đã hiện (P14); có thể đã chọn không hiện gì cho đến khi xong.
- Chỉ trên máy của người dùng, không hứa gì về máy khác hay máy nhiều người cùng dùng.
- Việc này không viết ra tệp nào, kể cả để nhớ lần trước (P12); có thể đã chọn nhớ những lần tìm.
- Nơi nằm của tệp gõ theo kiểu Windows, ví dụ `Sách\sach.txt` (P15); có thể đã chọn kiểu viết khác.
- Chữ ngay sau tên việc luôn được lấy làm tên tệp, dù có giống tên tệp hay không (P10); có thể đã chọn đoán xem đó có phải tên tệp, rồi hiện bản hướng dẫn nếu không phải.
- Khi có nhiều điều sai cùng lúc thì chỉ nói điều đến trước: gõ sai cách (P11), rồi tệp không thấy hoặc không đọc được (P10), rồi chưa gõ chữ nào để tìm (P5); có thể đã chọn thứ tự khác, hoặc nói hết các điều sai một lần.
- Lời ở P4 chỉ nói về cụm chữ đã gõ, đúng dấu và đúng thứ tự, và không nói tệp không có cuốn nào gần giống; có thể đã chọn lời ngắn hơn, hoặc nhắc thêm là có thể gõ thiếu dấu.
- Tìm đúng dấu (P3): gõ không dấu thì không thấy cuốn có dấu, và việc này không báo cuốn gần giống; có thể đã chọn coi chữ không dấu khớp với chữ có dấu, hoặc báo thêm các cuốn gần giống (P20).
- Chữ sau tên tệp thứ hai được tìm như chữ thường, không báo gõ sai (P19); có thể đã chọn báo gõ sai cách khi chữ đầu có vẻ là tên một tệp khác, hoặc làm với nhiều tệp.
- Việc này chỉ nhắc ở bản hướng dẫn cách gõ chữ có dấu đặc biệt, và không hứa cản được điều cửa sổ gõ lệnh làm trước khi nó chạy (P12, P18); có thể đã chọn nhận chữ để tìm theo cách khác, để người dùng khỏi phải nhớ dấu nháy kép.
- Bản hướng dẫn ở P11 có thêm một dòng về chữ để tìm có dấu đặc biệt (P11, P17); có thể đã chọn không nói gì ở đó.
- Hai kiểu cửa sổ gõ lệnh thường dùng trên máy Windows là nơi các dấu ở P18 đã được thử; việc này không hứa gì về cửa sổ khác; có thể đã chọn chỉ hứa cho một kiểu.
- Không có lời khuyên nào về việc mua (P21); có thể đã chọn thêm một dòng nhắc "bạn đã có cuốn này" khi có kết quả.

# 5. Điều chỉ người nhờ mới có thể đưa

- Tệp danh sách sách của họ: chỉ họ có nó và biết nó nằm ở đâu trên máy.
- Việc đặt việc này lên máy của họ và chạy nó ở đó: chỉ họ có thể cho phép việc này, và chỉ họ có thể gỡ nó khỏi máy khi không dùng nữa.
````
