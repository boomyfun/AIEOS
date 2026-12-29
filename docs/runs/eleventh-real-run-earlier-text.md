# The earlier text of the eleventh real run, and what its reviews found

- **This text was refused.** Three reviews read it in the tenth real run and all three refused it (docs/runs/tenth-real-run-result.md).
- It is a trial. It is no agreed concept, nobody has approved it, and what it describes is not built.
- The person in it and the person's words are made up by the AI model that does the self-build. They are no words of the owner of AIEOS.
- It stands here so that one drafting task can mend it. It has no authority over that task: the task's contract has.

## The refused text

It is kept as the session of TASK-379 wrote it, not one letter changed, between the two lines of marks.

````text
---
id: REQ-023
version: v1
title: Sổ ghi sách cho hàng xóm mượn
---

# Ý tưởng

> "Tôi hay cho hàng xóm mượn sách rồi quên mất ai đang giữ cuốn nào. Tôi muốn ghi lại mỗi lần cho mượn: tên sách, ai mượn, ngày nào. Khi sách được trả thì tôi báo là đã trả. Lúc nào tôi hỏi cũng phải cho tôi biết những cuốn nào chưa về, cuốn mượn lâu nhất đứng đầu. Nếu tôi ghi thiếu gì thì nhắc tôi, đừng tự điền thay tôi."

Người đó trả lời hai câu hỏi đầu như sau:

> "Chỉ mình tôi dùng, trên máy của tôi. Không cần mạng."

> "Gõ một câu lệnh ngắn cũng được."

Người đó không nói thêm gì khác.

# Khi việc xong thì những điều sau là đúng

Ba câu ngắn dùng được: `mượn`, `trả` và `chưa về`. Mọi ví dụ dưới đây là những gì người đó gõ và những gì người đó thấy ngay sau đó.

**P1. Ghi một lần cho mượn.** Câu `mượn` có ba phần, cách nhau bằng dấu chấm phẩy: tên sách, người mượn, ngày mượn viết dạng ngày/tháng/năm.
Ví dụ: gõ `mượn Dế Mèn phiêu lưu ký; bác Hai; 12/03/2026` thì thấy: `Đã ghi: Dế Mèn phiêu lưu ký — bác Hai mượn ngày 12/03/2026.`

**P2. Thiếu phần nào thì nhắc phần đó, và chưa ghi gì.** Thiếu tên sách, thiếu người mượn hoặc thiếu ngày, một phần hay nhiều phần, đều được nhắc, mỗi phần thiếu được kể tên. Một phần chỉ có khoảng trắng cũng tính là thiếu.
Ví dụ: gõ `mượn Dế Mèn phiêu lưu ký; bác Hai` thì thấy: `Thiếu: ngày mượn. Chưa ghi gì.` Gõ `mượn Dế Mèn phiêu lưu ký` thì thấy: `Thiếu: người mượn, ngày mượn. Chưa ghi gì.`

**P3. Phần ghi sai thì báo là sai, và chưa ghi gì.** Sai gồm: ngày không có thật, ngày chưa tới, ngày không viết đúng dạng ngày/tháng/năm, và câu có nhiều hơn ba phần.
Ví dụ: gõ `mượn Tắt đèn; cô Lan; 31/02/2026` thì thấy: `Ngày 31/02/2026 không có thật. Chưa ghi gì.` Gõ `mượn Tắt đèn; cô Lan; hôm qua` thì thấy: `Ngày phải viết dạng ngày/tháng/năm, ví dụ 12/03/2026. Chưa ghi gì.` Gõ một ngày sau hôm nay thì thấy: `Ngày 05/01/2030 chưa tới. Chưa ghi gì.` Gõ `mượn Tắt đèn; cô Lan; cô Mai; 12/03/2026` thì thấy: `Có nhiều hơn ba phần. Chưa ghi gì.`

**P4. Cuốn đang cho mượn chưa về thì không ghi cho mượn lần nữa.**
Ví dụ: bác Hai đang giữ Dế Mèn phiêu lưu ký. Gõ `mượn Dế Mèn phiêu lưu ký; cô Lan; 20/04/2026` thì thấy: `Dế Mèn phiêu lưu ký đang do bác Hai giữ từ 12/03/2026. Chưa ghi gì.`

**P5. Báo đã trả.** Câu `trả` chỉ cần tên sách.
Ví dụ: gõ `trả Dế Mèn phiêu lưu ký` thì thấy: `Đã ghi trả: Dế Mèn phiêu lưu ký (bác Hai).` Sau đó cuốn này không còn nằm trong danh sách chưa về, và có thể ghi cho mượn lại.

**P6. Báo trả mà sai thì báo là sai, và chưa ghi gì.** Sai gồm: không nêu tên sách, hoặc cuốn đó không đang cho mượn (chưa từng ghi, hoặc đã trả rồi).
Ví dụ: gõ `trả` thì thấy: `Thiếu: tên sách. Chưa ghi gì.` Gõ `trả Truyện Kiều` khi cuốn đó không đang cho mượn thì thấy: `Không có cuốn Truyện Kiều đang cho mượn. Chưa ghi gì.`

**P7. Hỏi những cuốn chưa về.** Danh sách xếp theo ngày mượn, cuốn mượn lâu nhất ở đầu. Hai cuốn cùng ngày thì cuốn ghi trước đứng trước. Mỗi dòng có số thứ tự, tên sách, người mượn, ngày mượn.
Ví dụ: gõ `chưa về` thì thấy:
`Chưa về (2 cuốn):`
`1. Dế Mèn phiêu lưu ký — bác Hai — 12/03/2026`
`2. Tắt đèn — cô Lan — 20/04/2026`

**P8. Hỏi mà không có cuốn nào chưa về thì được báo là không có.** Việc này đúng cả khi chưa ghi gì bao giờ, và khi mọi cuốn đã trả.
Ví dụ: gõ `chưa về` thì thấy: `Không có cuốn nào chưa về.`

**P9. Những gì đã ghi thì còn mãi.** Người đó tắt máy, bật lại hôm sau, hỏi `chưa về` thì thấy đúng danh sách như trước khi tắt. Một dòng đã được báo `Đã ghi` thì không mất, kể cả khi máy tắt đột ngột ngay sau đó. Cuốn đã trả không hiện trong danh sách chưa về nhưng vẫn còn trong sổ.
Ví dụ: ghi cho mượn Tắt đèn, tắt máy bằng cách rút điện, bật lại, gõ `chưa về` thì vẫn thấy Tắt đèn trong danh sách.

**P10. Chỉ mình người đó dùng, trên máy của người đó, không cần mạng.** Việc này luôn đúng: không có gì được gửi ra ngoài máy, và không có điều nào ở trên cần mạng.
Ví dụ: người đó ngắt mạng rồi gõ `mượn`, `trả` và `chưa về`; cả ba vẫn làm đúng như ở trên.

**P11. Không bao giờ tự điền hay tự sửa thay người đó.** Khi thiếu hoặc sai, không có gì được ghi, kể cả ghi một phần, kể cả ghi theo đoán, kể cả đổi ngày thành hôm nay.
Ví dụ: gõ `mượn Tắt đèn; cô Lan` rồi gõ `chưa về` thì Tắt đèn không có trong danh sách.

**P12. Câu không hiểu hoặc để trống thì được chỉ lại cách dùng.**
Ví dụ: gõ một câu trống, hoặc gõ `xin chào`, thì thấy:
`Không hiểu. Có ba câu:`
`mượn <tên sách>; <người mượn>; <ngày/tháng/năm>`
`trả <tên sách>`
`chưa về`

**P13. Sổ ghi bị hỏng hoặc không đọc được thì báo, và không đổi gì.**
Ví dụ: sổ bị hỏng, gõ `chưa về` thì thấy: `Không đọc được sổ ghi. Chưa thay đổi gì.` Sổ cũ vẫn nằm nguyên, không bị ghi đè bằng sổ trống.

# Việc này không làm

- Không sửa và không xóa một dòng đã ghi. Ghi nhầm thì chưa có cách sửa trong việc này.
- Không nhắc người mượn trả sách, không gửi tin cho ai.
- Không dùng trên máy khác, không dùng chung giữa nhiều người, không đồng bộ giữa các máy.
- Không có sổ các cuốn sách còn ở nhà, không cho biết cuốn nào đang ở nhà.
- Không ghi ngày trả, không tính ngày quá hạn, không phạt.
- Không xem lại những cuốn đã trả; chúng chỉ còn trong sổ.
- Không sao lưu sổ sang nơi khác.

# Những điều đã chọn thay cho người đó

- C1. Dùng ba câu ngắn tên `mượn`, `trả`, `chưa về`; có thể chọn tên khác hoặc dùng một câu duy nhất.
- C2. Câu `mượn` đặt ba phần theo thứ tự tên sách, người mượn, ngày; có thể chọn thứ tự khác, hoặc hỏi từng phần một.
- C3. Các phần cách nhau bằng dấu chấm phẩy, nên tên sách và tên người không được chứa dấu chấm phẩy; có thể dùng dấu cách khác, hoặc để dấu ngoặc kép.
- C4. Ngày viết dạng ngày/tháng/năm, ngày và tháng một hoặc hai chữ số, năm bốn chữ số; có thể dùng dạng năm-tháng-ngày, hoặc chữ như "hôm qua".
- C5. Ngày mượn bắt buộc phải có; không lấy hôm nay làm ngày mặc định, vì người đó dặn đừng tự điền.
- C6. Ngày chưa tới (sau hôm nay) bị từ chối; có thể cho phép.
- C7. Ngày không có thật (như 31/02) bị từ chối; có thể đoán lại thành ngày cuối tháng.
- C8. Một phần chỉ có khoảng trắng tính là thiếu.
- C9. Khi thiếu nhiều phần, báo hết trong một lần, theo thứ tự tên sách, người mượn, ngày; có thể báo từng phần một.
- C10. Khi thiếu hoặc sai, không ghi gì, không ghi một phần; có thể ghi phần đã có rồi hỏi tiếp.
- C11. Khi câu có nhiều hơn ba phần, từ chối cả câu; có thể gộp phần thừa vào tên sách.
- C12. Chữ hoa chữ thường và khoảng trắng thừa ở đầu, cuối, giữa tên sách không làm thành hai cuốn khác nhau; dấu tiếng Việt thì có, "Tắt đèn" và "Tat den" là hai cuốn khác nhau. Tên được ghi và hiện đúng như lần gõ đầu tiên.
- C13. Tên sách và tên người không bị giới hạn độ dài; có thể đặt giới hạn.
- C14. Mỗi tên sách chỉ có một cuốn đang cho mượn tại một lúc; cuốn đang cho mượn thì không ghi cho mượn tiếp; có thể cho nhiều cuốn cùng tên.
- C15. Câu `trả` chỉ cần tên sách, không cần tên người; có thể đòi cả hai.
- C16. Không ghi ngày trả; có thể ghi ngày hôm nay hoặc hỏi người đó.
- C17. Ghi đã trả thì cuốn đó có thể cho mượn lại ngay; sổ giữ cả những lần mượn cũ nhưng không hiện chúng; có thể xóa lần cũ khi đã trả.
- C18. Danh sách chưa về xếp theo ngày mượn, cũ nhất đứng đầu; cùng ngày thì cuốn ghi trước đứng trước; có thể xếp theo tên.
- C19. Mỗi dòng của danh sách có số thứ tự, tên sách, người mượn, ngày mượn, cách nhau bằng dấu gạch dài; dòng đầu ghi số cuốn; có thể thêm số ngày đã mượn.
- C20. Danh sách hiện đủ mọi cuốn chưa về trong một lần, không chia trang và không có giới hạn.
- C21. Các thông báo có đúng lời như trong các ví dụ ở trên, kể cả `Đã ghi:`, `Đã ghi trả:`, `Chưa ghi gì.`, `Thiếu:`, `Không hiểu.`, `Không đọc được sổ ghi.`; có thể dùng lời khác.
- C22. Mỗi lần có chuyện sai hay thiếu, thông báo nói cả điều sai và việc chưa ghi gì; thông báo nào cũng nói rõ việc đã làm hay chưa làm.
- C23. Khi gõ một câu trống hoặc câu không hiểu, hiện cách dùng của cả ba câu, theo đúng lời ở ví dụ P12; có thể chỉ báo là không hiểu.
- C24. Câu không hiểu không làm thay đổi sổ.
- C25. Khi sổ hỏng, không ghi đè bằng sổ trống, và mọi câu đều báo như ở P13 (kể cả `mượn` và `trả`); có thể tự lập sổ mới.
- C26. Dòng nào đã được báo `Đã ghi` thì giữ được kể cả khi máy tắt đột ngột; có thể chấp nhận mất dòng cuối.
- C27. Danh sách chưa về khi chưa ghi gì bao giờ và khi mọi cuốn đã trả đều cho cùng một lời `Không có cuốn nào chưa về.`; có thể tách ra hai lời.
- C28. Việc này không cho sửa hay xóa dòng ghi nhầm; có thể thêm câu sửa hoặc xóa.
- C29. Việc này không nhắc, không gửi tin, không dùng chung nhiều máy, không sao lưu, không ghi ngày trả, không tính quá hạn, không xem lại cuốn đã trả; mỗi điều trong phần "không làm" là một lựa chọn có thể làm khác.
- C30. Tên người mượn ghi đúng như đã gõ, như một lời duy nhất; hai cách gọi cùng một người ("bác Hai" và "Bác Hai") được xem là một người chỉ khi chỉ khác chữ hoa chữ thường và khoảng trắng; không có danh sách người mượn riêng.
````

## What the reviews found in it

Three reviewers read the text above, none seeing another's answer. What follows is what at least one of them named as a fault. P1, C1 and so on are the names in the text above. The numbers are only for looking a
finding up. No finding says how to mend it: that is left open.

What is wrong, empty or missing:
1. Nothing says what the person sees when an entry cannot be saved, for example because the machine has no room left. P9
   promises that a confirmed entry is kept, and P13 names only a ledger that is damaged or cannot be read.
2. Nothing says what is shown when one sentence has a part missing and another part wrong.
3. Nothing says what is shown for extra parts after the name of the book in a return.
4. Nothing says what is shown for extra words after `chưa về`.
5. A ledger that has disappeared would look like one in which nothing was ever written.
6. Four promises stand only in the list of choices and have no point: capitals and extra spaces do not make two books (C12);
   a name may have any length (C13); the list always shows every book (C20); a sentence that is not understood changes
   nothing (C24).

The points:
7. P9 says more than one thing. One of them, that returned books stay in the ledger, has no example, and the person cannot
   check it, since the text says that they cannot be looked at.
8. The example of P10 shows that the sentences work without a network. It does not show that nothing is sent.

The list of choices:
9. No line says that the answer to a return shows the name of the borrower.
10. No line says that the refusal of P4 shows who holds the book and since when.
11. No line says that the message for a badly written date shows a sample date.
12. No line says where the ledger is kept.
13. No line says how the program is started, and what is seen when it is started in a wrong way.
14. No line says what is shown when saving fails.
15. C8, C12, C20, C22, C24 and C30 do not say what else could have been chosen; one reviewer found a hint of it in C20 and
    C30. C5 only hints at it.
16. C29 gathers about seven choices in one line, does not say what the other choice would be, and leaves out the missing list
    of the books at home.
17. C21 speaks of the wording of the messages and not of what they show or hold back.

The words:
18. "đồng bộ", "ghi đè" and "mặc định" are words of the trade, or lean towards them.
19. C30 is hard to understand, and its rule changes nothing that the person would see.
20. C12 packs three rules into one line.
21. Thirty lines of choices are long for so small an idea, and some of them say again what another line, or the part on what
    the work does not do, has said.

Agreement:
22. C22 says that every message tells whether the thing was done or not. The message of P12 does not, and C23 fixes that
    message as it is.
23. P11 says that nothing the person wrote is ever corrected. C12 says that a name is shown as it was first typed, also when
    it is typed in another way later. One reviewer calls this a contradiction, another a tension.
