# The text of round 3 of the concept of the first small program, not accepted

- **This text is not accepted. It is refused.** One of three readers was in doubt that it misreads the person, and a doubt counts as a misreading. Its faults that matter: 8 by the count, 9 with the one that refuses it. In the same count the text of round 1 has 12, and 13 with the same one. (D-12152; docs/runs/sixteenth-real-run-result.md)
- What goes on is the text of round 1, together with its list: docs/proposals/INT-027-read-first.md.
- It is a trial. Nobody has approved it, and what it describes is not built and will not be built from it.
- The person in it and the person's words are made up by an AI model. They are no words of the owner of AIEOS.
- It was written by the session of TASK-395 as docs/proposals/INT-029-concept.md in a folder of its own. Its commit, 6e664c4542a188a6f048985eab499ca05668ef28, is not on GitHub. Its SHA-256 is 0792bccb6e7f0545cab16a2b34325a3bb78a33d414fa215a302b0626b60597bd. A later concept on main can get the number INT-029 again; it is then another one.

## The text

It is kept as the session wrote it, not one letter changed, between the two lines of marks. Its line numbers count from its first line, the one with ---, as line 1. In this file they are 13 higher.

````text
---
id: REQ-029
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

**P2. Chữ hoa, chữ thường và dấu cách khi tìm.** Gõ `sach tim sach.txt   DẾ  mèn ` cho kết quả giống hệt P1: chữ hoa hay thường không khác nhau, dấu cách thừa ở đầu, ở cuối và giữa các chữ không tính. Chữ gõ phải có mặt trong tên liền nhau, theo đúng thứ tự đã gõ; nó có thể nằm giữa một chữ, không cần là cả chữ. Ví dụ `sach tim sach.txt dế ký` không khớp dòng 1, vì giữa "Dế" và "Ký" còn có chữ khác; người dùng thấy dòng ở P4.

**P3. Thiếu dấu là khác.** Gõ `sach tim sach.txt do` chỉ thấy `dòng 6: So do`, không thấy "Số đỏ" ở dòng 2. Chữ gõ thiếu dấu cũng là chữ khác, y như khi so hai tên trong tệp; còn gõ `sach tim sach.txt đỏ` thì chỉ thấy `dòng 2: Số đỏ`.

**P4. Không có cuốn nào khớp.** Gõ `sach tim sach.txt Harry` thì thấy đúng một dòng: `Chưa có cuốn nào có cụm chữ đó (chữ thiếu dấu được coi là chữ khác).` Dòng này chỉ nói đúng điều đã kiểm: không có tên nào chứa cụm chữ đã gõ, liền nhau và theo thứ tự đó.

**P5. Không gõ chữ nào để tìm.** Gõ `sach tim sach.txt` (không có chữ nào sau tên tệp, hoặc chỉ có dấu cách) thì thấy đúng một dòng: `Bạn chưa gõ chữ nào để tìm.` Dòng này chỉ hiện khi tệp đã được đọc bình thường; nếu tệp không thấy hoặc không đọc được thì chỉ có lời nhắn ở P10.

**P6. Đếm số cuốn.** Gõ `sach dem sach.txt` thì thấy `Có 5 cuốn.` Dòng trống và dòng chỉ có dấu cách không tính. Cuốn bị ghi hai lần được tính hai lần. Dòng cuối cùng được tính dù không có chỗ xuống dòng sau nó.

**P7. Tên bị ghi nhiều lần.** Gõ `sach trung sach.txt` thì thấy mỗi tên bị ghi từ hai lần trở lên một dòng, theo thứ tự lần ghi đầu tiên trong tệp, gồm tên như ghi ở lần đầu và số dòng của mọi lần ghi:
```
Dế Mèn Phiêu Lưu Ký — dòng 1, 3
```
"Cùng một tên" theo đúng cách ở P2 và P3.

**P8. Không có tên nào bị ghi nhiều lần.** Nếu không tên nào bị ghi từ hai lần, `sach trung` thấy đúng một dòng: `Không có tên nào bị ghi hai lần.`

**P9. Tệp trống.** Nếu tệp không có dòng nào, hoặc chỉ có dòng trống, thì `sach dem` cho `Có 0 cuốn.`, `sach trung` cho dòng ở P8, và `sach tim` cho dòng ở P4 (hoặc ở P5 nếu chưa gõ chữ nào).

**P10. Không thấy tệp, hoặc không đọc được.** Nếu không thấy tệp ở chỗ đã nói ở P15, người dùng thấy `Không tìm thấy tệp: <tên đã gõ>.` Nếu tệp có nhưng không mở đọc được, hoặc không phải chữ lưu theo kiểu đã nói ở P16, hoặc có chỗ không đọc được thành chữ, hoặc tên đó là một thư mục, người dùng thấy `Không đọc được tệp: <tên đã gõ>.` Cả hai trường hợp chỉ có một dòng đó, không có kết quả nào khác, và lời nhắn này đến trước mọi lời nhắn khác ở P4, P5, P8 và P9.

**P11. Gõ sai cách.** Nếu người dùng không gõ gì sau `sach`, gõ một việc không có (không phải `tim`, `dem`, `trung`), gõ `tim`, `dem` hay `trung` mà sau đó không có gì, hoặc gõ thừa sau `dem` hay `trung`, thì chỉ thấy:
```
Cách dùng:
  sach tim <tệp> <chữ trong tên sách>
  sach dem <tệp>
  sach trung <tệp>
```
Tên tệp có dấu cách thì đặt giữa hai dấu nháy kép. Chữ để tìm có dấu `>`, `<`, `&`, `|` hay dấu nháy cũng nên đặt giữa hai dấu nháy kép (xem P17). Trong bản hướng dẫn, phần viết giữa `<` và `>` là chỗ để người dùng gõ vào, không gõ chính hai dấu đó. Bản hướng dẫn không tự nhắc điều này. Sau `tim`, chữ đứng ngay sau nó luôn được coi là tên tệp: gõ `sach tim mèn` thì `mèn` là tên tệp, và người dùng thấy lời nhắn ở P10, không phải bản hướng dẫn.

**P12. Không sửa gì.** Dù kết quả là gì, kể cả khi có lỗi, hoặc người dùng dừng giữa chừng, tệp của họ vẫn y nguyên từng chữ, từng dòng; và việc này không tạo thêm tệp nào, không tự ghi lại gì trên máy của họ (cửa sổ gõ lệnh có thể tự nhớ điều đã gõ; đó không phải việc của việc này). Lời hứa này là về việc này; điều cửa sổ gõ lệnh làm trước khi việc này chạy không nằm trong lời hứa, xem P17. Ví dụ: sau mọi lần gõ ở P1 đến P11, mở `sach.txt` ra thì vẫn thấy sáu dòng như trên.

**P13. Không cần mạng.** Việc này chạy hoàn toàn trên máy người dùng và không gửi hay nhận gì qua mạng. Ví dụ: rút dây mạng, mọi ví dụ ở trên vẫn cho kết quả y như cũ.

**P14. Dừng giữa chừng.** Nếu người dùng dừng lúc kết quả đang hiện, có thể họ chỉ thấy một phần kết quả; tệp thì vẫn y nguyên như ở P12.

**P15. Tệp được tìm ở đâu.** Tên tệp không ghi đủ chỗ thì được tìm ở thư mục mà người dùng đang đứng khi gõ, và không tìm ở đâu khác trên máy. Ví dụ: đang đứng ở thư mục có `sach.txt`, gõ `sach dem sach.txt` thì thấy `Có 5 cuốn.`; đứng ở thư mục khác, gõ y như vậy thì thấy `Không tìm thấy tệp: sach.txt.`; gõ đủ chỗ, như `sach dem "D:\Sách của tôi\sach.txt"`, thì thấy `Có 5 cuốn.` ở bất cứ thư mục nào (nếu tệp có ở đó).

**P16. Tệp lưu chữ theo kiểu nào thì đọc được.** Việc này đọc tệp lưu theo kiểu chữ Unicode (UTF-8), có hay không có dấu đánh dấu ở đầu tệp; dòng kết thúc theo kiểu nào cũng được. Tệp lưu theo kiểu khác, ví dụ kiểu cũ của các máy đời trước, thì không đọc, và người dùng thấy `Không đọc được tệp: <tên đã gõ>.` thay vì kết quả có chữ bị đọc sai. Ví dụ: `sach.txt` lưu theo kiểu cũ, gõ `sach dem sach.txt` thì thấy `Không đọc được tệp: sach.txt.`; lưu lại theo kiểu Unicode (UTF-8) thì thấy `Có 5 cuốn.`

**P17. Chữ để tìm có dấu đặc biệt.** Chữ để tìm có dấu `>`, `<`, `&`, `|` hay dấu nháy thì đặt giữa hai dấu nháy kép, cả cụm. Ví dụ: tệp `sach2.txt` có một dòng `Tom & Jerry`; gõ `sach tim sach2.txt "Tom & Jerry"` thì thấy `dòng 1: Tom & Jerry`. Nếu không đặt giữa dấu nháy kép thì cửa sổ gõ lệnh có thể làm việc khác ngay khi nhận lệnh, trước khi việc này chạy, và việc này không ngăn được: gõ `sach tim sach.txt So > sach.txt` thì cửa sổ ghi kết quả vào `sach.txt` và tệp danh sách bị ghi đè; gõ `sach tim sach.txt Tom & Jerry` thì tuỳ cửa sổ, lệnh bị cắt ở dấu `&` hoặc bị từ chối. Lời hứa không sửa gì là lời hứa của việc này sau khi nó bắt đầu chạy.

**P18. Gõ hai tên tệp.** Với `tim`, chữ ngay sau `tim` là tên tệp, mọi thứ sau đó là chữ để tìm, kể cả khi trông giống tên tệp thứ hai. Ví dụ: `sach tim sach.txt sach2.txt mèn` chỉ đọc `sach.txt` và tìm cụm `sach2.txt mèn`, nên người dùng thấy dòng ở P4. Với `dem` và `trung`, gõ thêm tên thứ hai thì thấy bản hướng dẫn ở P11.

**P19. Không đoán tên gần giống.** Chữ gần đúng mà không đúng thì không khớp. Ví dụ: `sach tim sach.txt Lưu Kỳ` không khớp dòng 1 ("Ký" khác "Kỳ"), người dùng thấy dòng ở P4; không có lời gợi ý nào như "có phải bạn muốn tìm ...".

# 3. Việc này không làm

- Không sửa, xoá, gộp hay sắp lại gì trong tệp của người dùng, và không bỏ tên bị ghi trùng đi (đã hứa ở P12).
- Không gửi hay nhận gì qua mạng (đã hứa ở P13).
- Không coi hai tên thiếu dấu hay khác chữ là một cuốn.
- Không đoán tên gần giống, không sửa lỗi chính tả: gõ chữ nào thì tìm đúng chữ đó.
- Không tìm theo tác giả, năm hay giá; chỉ có tên sách, như người dùng ghi.
- Không khuyên nên mua hay không mua; chỉ cho thấy những gì có trong tệp.
- Mỗi lần gõ chỉ làm với một tệp: tên thứ hai không được coi là tệp thứ hai.

# 4. Những điều đã chọn thay người dùng

Người nhờ không nói các điều sau; mỗi dòng ghi điều đã chọn và điều khác có thể đã chọn.

- Gõ thế nào: ba việc riêng, `sach tim <tệp> <chữ>`, `sach dem <tệp>`, `sach trung <tệp>`; có thể đã chọn một việc cho ra cả ba, hoặc đặt tên khác.
- Tên việc viết không dấu (`tim`, `dem`, `trung`) cho dễ gõ; có thể đã chọn có dấu.
- Tên tệp do người dùng gõ mỗi lần, đứng ngay sau tên việc, được tìm ở thư mục đang đứng hoặc ở chỗ đầy đủ đã gõ (P15); có thể đã chọn một tệp cố định ở một chỗ định sẵn, hoặc tìm cả ở những thư mục khác.
- Tên tệp có dấu cách thì đặt giữa dấu nháy kép; có thể đã chọn cách khác.
- Chữ để tìm là mọi thứ gõ sau tên tệp; nhiều chữ cách nhau dấu cách được hiểu là một cụm, phải nằm liền nhau trong tên; có thể đã chọn cuốn nào có đủ các chữ, ở chỗ nào và theo thứ tự nào cũng được.
- Chữ gõ phải nằm trong tên liền nhau theo đúng thứ tự đã gõ, và được nằm giữa một chữ (P2); có thể đã chọn chỉ khớp cả chữ, hoặc chỉ khớp từ đầu tên.
- Hiểu "thừa dấu cách" là dấu cách ở đầu, ở cuối và nhiều dấu cách liền nhau trong tên, và khoảng trống do phím Tab gõ ra được coi như dấu cách; có thể đã chọn chỉ bỏ dấu cách ở hai đầu, hoặc không coi tab như dấu cách.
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
- Khi tệp không thấy hoặc không đọc được, chỉ một dòng, không kèm lý do chi tiết, kể cả khi tệp lưu chữ theo kiểu không đọc được (P10, P16); có thể đã chọn nói rõ vì sao (không có quyền, là thư mục, chữ hỏng).
- Một tệp có chỗ không đọc được thành chữ, hoặc lưu theo kiểu khác kiểu ở P16, thì không cho kết quả một phần nào (P10); có thể đã chọn bỏ qua dòng hỏng và vẫn làm tiếp.
- Gõ sai cách thì chỉ hiện bản hướng dẫn ở P11, không kèm lời giải thích lỗi nào; có thể đã chọn nói rõ gõ sai ở đâu.
- Không giới hạn cố ý số dòng của tệp hay độ dài của tên; tệp rất lớn có thể chậm; có thể đã chọn đặt giới hạn và báo khi vượt.
- Khi dừng giữa chừng thì chỉ có phần đã hiện (P14); có thể đã chọn không hiện gì cho đến khi xong.
- Chỉ trên máy của người dùng, không hứa gì về máy khác hay máy nhiều người cùng dùng.
- Việc này không viết ra tệp nào, kể cả để nhớ lần trước (P12); có thể đã chọn nhớ những lần tìm.
- Chữ thiếu dấu khi gõ để tìm được coi là chữ khác, y như khi so tên trong tệp; có thể đã chọn tìm ra cả "Số đỏ" khi gõ `do`, hoặc chỉ gợi ý những tên gần giống.
- Lời nhắn khi không có cuốn nào khớp nói rõ là cụm chữ, kèm lời nhắc về dấu, trên một dòng; có thể đã chọn lời ngắn hơn, hoặc lời nhắc ở dòng riêng.
- Việc này đọc tệp lưu kiểu Unicode (UTF-8), có hay không có dấu đánh dấu ở đầu tệp, và dòng kết thúc kiểu nào cũng được; tệp lưu kiểu khác thì báo không đọc được; có thể đã chọn tự đoán kiểu lưu, hoặc chỉ nhận một kiểu duy nhất.
- Khi cả hai lời nhắn cùng đúng, lời "không thấy tệp" hoặc "không đọc được tệp" hiện trước; có thể đã chọn hiện bản hướng dẫn, hoặc lời về chữ để tìm trước.
- Sau `tim`, chữ đứng ngay sau là tên tệp, nên `sach tim mèn` được hiểu là tệp tên `mèn`; có thể đã chọn hiểu là chữ để tìm và hỏi thêm tên tệp, hoặc hiện bản hướng dẫn.
- Gõ thêm tên thứ hai sau tên tệp thì với `tim` nó thành chữ để tìm, với `dem` và `trung` là gõ thừa; có thể đã chọn báo rõ "chỉ một tệp" cho cả ba.
- Chữ để tìm có dấu đặc biệt (`>`, `<`, `&`, `|`, dấu nháy) phải đặt giữa dấu nháy kép, và việc này chỉ nói điều đó ở phần giải thích, không ở bản hướng dẫn; có thể đã chọn thêm vào bản hướng dẫn, hoặc cho người dùng gõ chữ để tìm sau khi việc đã chạy, không qua cửa sổ gõ lệnh.
- Việc này không ngăn được điều cửa sổ gõ lệnh làm với dấu đặc biệt trước khi nó chạy, kể cả ghi đè một tệp (P17); có thể đã chọn không nhận chữ để tìm qua dòng lệnh.
- Tên tệp trong lời nhắn ở P10 là đúng như đã gõ, không đổi thành chỗ đầy đủ; có thể đã chọn hiện chỗ đầy đủ nơi việc này đã tìm.
- Lời đếm có dạng `Có <số> cuốn.` kể cả khi số là 0 hoặc 1; có thể đã chọn dạng khác cho 0 và 1.
- Dòng của `trung` có dạng `<tên> — dòng <số>, <số>` với dấu gạch dài và dấu phẩy; có thể đã chọn dạng khác.
- Chữ gần đúng không khớp và không có lời gợi ý nào (P19); có thể đã chọn gợi ý tên gần giống.

# 5. Điều chỉ người nhờ mới có thể đưa

- Tệp danh sách sách của họ: chỉ họ có nó và biết nó nằm ở đâu trên máy.
- Đặt việc này lên máy của họ và cho nó chạy ở đó: chỉ họ mới có thể cho phép việc này trên máy của mình. Việc gỡ nó khỏi máy, tức là thôi không dùng nữa, cũng chỉ họ làm.
````
