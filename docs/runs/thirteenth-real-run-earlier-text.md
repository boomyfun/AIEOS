# The earlier text of the thirteenth real run, and what its reviews found

- **This text was refused.** Three reviews read it in the twelfth real run and all three refused it (docs/runs/twelfth-real-run-result.md).
- It is a trial. It is no agreed concept, nobody has approved it, and what it describes is not built.
- The person in it and the person's words are made up by the AI model that does the self-build. They are no words of the owner of AIEOS.
- It stands here so that one drafting task can mend it. It has no authority over that task: the task's contract has.

## The refused text

It is kept as the session of TASK-390 wrote it, not one letter changed, between the two lines of marks. The line numbers in
the findings count from its first line, the one with ---, as line 1. The tool Read counts the lines of this whole file, so its
numbers are 14 higher: line 1 of the text is line 15 of this file.

````text
---
id: REQ-025
version: v1
title: Nhắc tưới cây trong nhà
---

## 1. Ý tưởng

Lời của người đã nhờ, giữ nguyên:

"Nhà tôi có hơn chục chậu cây, cây thì phải tưới mỗi ngày, cây thì cả tuần mới tưới một lần, nên tôi hay quên. Tôi muốn ghi tên từng cây và mấy ngày thì tưới một lần. Tưới xong cây nào thì tôi báo. Khi tôi hỏi thì cho tôi biết hôm nay phải tưới những cây nào, cây trễ lâu nhất đứng đầu. Tôi gõ sai hay gõ thiếu thì nói cho tôi biết sai chỗ nào, đừng tự đoán."

Người đó trả lời ba câu hỏi đầu:

- Ai dùng, dùng ở đâu? "Một mình tôi, trên máy của tôi, không cần mạng."
- Muốn dùng thế nào? "Gõ một câu lệnh ngắn là được."
- Nếu gõ sai, hoặc không còn cây nữa thì sao? "Cho tôi sửa lại hoặc bỏ cây đó đi, nhưng phải hỏi lại tôi trước khi bỏ."

## 2. Khi việc xong thì điều gì đúng

Trong các ví dụ, hôm nay là 31/12/2026. Tên cây trong ví dụ chỉ để minh họa. Mỗi câu lệnh bắt đầu bằng chữ `tuoi`, viết không dấu.

**P1. Ghi một cây mới.** Gõ `tuoi them Lan 3` thì thấy dòng: "Đã ghi: Lan, 3 ngày tưới một lần. Tính như vừa tưới hôm nay, lần tới là 03/01/2027." Từ đó cây Lan có trong danh sách.

**P2. Tên có dấu cách.** Tên có nhiều chữ thì đặt trong dấu nháy kép: `tuoi them "Lan ý" 2` ghi cây tên Lan ý. Không có dấu nháy thì "ý" bị coi là một chữ thừa (xem P3). Ở mọi câu lệnh dưới đây, tên có dấu cách cũng đặt trong dấu nháy kép như vậy.

**P3. Ghi cây mà gõ sai hoặc thiếu.** Mỗi trường hợp dưới đây cho một dòng bắt đầu bằng "Sai:", nói rõ sai ở chỗ nào và đúng thì thế nào, rồi dòng "Chưa ghi gì." Danh sách giữ nguyên.
- Thiếu tên và thiếu số ngày (`tuoi them`): "Sai: thiếu tên cây và số ngày. Gõ: tuoi them <tên> <số ngày>."
- Thiếu số ngày (`tuoi them Lan`): "Sai: thiếu số ngày."
- Số ngày không phải số tròn từ 1 đến 365 (như `ba`, `0`, `-2`, `2.5`, `400`): "Sai: số ngày là "400", cần số tròn từ 1 đến 365."
- Tên rỗng (`tuoi them "" 3`), hoặc dài quá 40 chữ: "Sai: tên cây phải có từ 1 đến 40 chữ."
- Tên đã có (không phân biệt chữ hoa, chữ thường): "Sai: đã có cây tên Lan."
- Có chữ thừa ở cuối (`tuoi them Lan 3 xanh`): "Sai: thừa chữ "xanh" ở cuối."
Nếu sai nhiều chỗ thì chỉ nói chỗ sai đầu tiên tính từ trái sang.

**P4. Báo đã tưới xong.** Gõ `tuoi xong Lan` thì thấy: "Đã ghi: Lan tưới hôm nay 31/12/2026. Lần tới: 03/01/2027." Số ngày tính từ ngày này.

**P5. Báo tưới xong hai lần trong một ngày.** Gõ `tuoi xong Lan` lần nữa trong cùng ngày thì thấy: "Lan đã ghi tưới hôm nay rồi. Không đổi gì." Ngày tưới và ngày lần tới giữ như cũ.

**P6. Báo tưới xong mà gõ sai hoặc thiếu.**
- Thiếu tên (`tuoi xong`): "Sai: thiếu tên cây. Gõ: tuoi xong <tên>."
- Tên không có trong danh sách (`tuoi xong Lang`): "Sai: không có cây tên Lang. Các cây đã ghi: Cúc, Lan, Sen." Chương trình không đoán là cây gần giống nào và không ghi gì.
- Chưa có cây nào: "Sai: không có cây tên Lang. Chưa ghi cây nào."
- Có chữ thừa ở cuối: nói chữ thừa như ở P3.

**P7. Hỏi hôm nay phải tưới những cây nào.** Gõ `tuoi hom-nay`. Ví dụ: Sen tưới mỗi 7 ngày, lần cuối 20/12; Cúc tưới mỗi ngày, lần cuối 29/12; Lan tưới mỗi 3 ngày, lần cuối 28/12; Rau tưới mỗi 3 ngày, lần cuối 30/12. Thấy:

```
Hôm nay (31/12/2026) phải tưới 3 cây:
1. Sen - trễ 4 ngày (đến hạn 27/12/2026)
2. Cúc - trễ 1 ngày (đến hạn 30/12/2026)
3. Lan - đến hạn hôm nay
```

Cây trễ nhiều ngày nhất đứng đầu. Cây đến hạn đúng hôm nay đứng sau các cây trễ. Hai cây trễ bằng nhau thì xếp theo tên, từ A đến Z. Cây chưa đến hạn (như Rau) không có trong danh sách.

**P8. Hỏi mà không có cây nào phải tưới, hoặc chưa có cây nào.**
- Có cây nhưng chưa cây nào đến hạn: "Hôm nay (31/12/2026) không có cây nào phải tưới."
- Chưa ghi cây nào: "Chưa ghi cây nào. Gõ: tuoi them <tên> <số ngày>."

**P9. Đồng hồ của máy chỉ ngày trước ngày tưới gần nhất.** Nếu ngày hôm nay của máy sớm hơn ngày đã ghi tưới gần nhất của một cây, thì khi gõ `tuoi hom-nay`, cây đó không nằm trong danh sách, và cuối danh sách có dòng: "Chú ý: Lan ghi tưới ngày 05/01/2027, sau ngày hôm nay của máy (31/12/2026). Hãy xem lại ngày trên máy." Gõ `tuoi xong Lan` trong trường hợp đó thì thấy cùng lời "Sai:" như vậy và chưa ghi gì.

**P10. Sửa số ngày hoặc đổi tên.**
- `tuoi sua Lan 5` thì thấy: "Đã sửa: Lan, nay 5 ngày tưới một lần. Lần tới: 05/01/2027." Ngày tưới gần nhất giữ nguyên, ngày lần tới tính lại theo số ngày mới.
- `tuoi doi-ten Lan "Lan ý"` thì thấy: "Đã đổi tên: Lan thành Lan ý." Số ngày và ngày tưới gần nhất giữ nguyên.
- Sửa thành đúng giá trị đang có thì thấy: "Không đổi gì: Lan đã là 5 ngày." (hoặc "đã tên như vậy").

**P11. Sửa mà gõ sai hoặc thiếu.** Cùng cách nói như P3 và P6: thiếu tên, thiếu số ngày hoặc tên mới, số ngày không hợp lệ, tên mới rỗng hoặc dài quá 40 chữ, tên mới trùng một cây khác, cây không có trong danh sách, chữ thừa. Mỗi lần: một dòng "Sai:" nói rõ chỗ sai, rồi "Chưa đổi gì."

**P12. Bỏ một cây.** Gõ `tuoi bo Lan` thì chương trình hỏi: "Bỏ cây Lan (5 ngày tưới một lần, tưới gần nhất 31/12/2026)? Gõ co để bỏ, gõ gì khác để giữ." Chỉ khi người đó gõ đúng chữ `co` (hoa hay thường đều được) thì cây bị bỏ và thấy: "Đã bỏ cây Lan." Gõ chữ khác, gõ trống, hoặc không trả lời mà đóng lại thì thấy: "Giữ lại cây Lan." (hoặc không thấy gì nếu đóng lại), và cây vẫn còn nguyên. Cây đã bỏ không lấy lại được ngoài cách ghi lại từ đầu (P1).

**P13. Bỏ mà gõ sai hoặc thiếu.** Thiếu tên, tên không có trong danh sách, hoặc chữ thừa thì thấy "Sai:" như P6, và chương trình không hỏi gì, không bỏ gì.

**P14. Gõ không đúng cách ngay từ đầu.**
- Chỉ gõ `tuoi`: thấy danh sách các câu lệnh (`them`, `xong`, `hom-nay`, `sua`, `doi-ten`, `bo`), mỗi câu một dòng kèm cách gõ.
- Gõ chữ không biết (`tuoi tuoinuoc`): "Sai: không có câu lệnh "tuoinuoc"." rồi cùng danh sách câu lệnh.
- `tuoi hom-nay` có chữ thừa: nói chữ thừa như ở P3.
Trong mọi trường hợp danh sách cây giữ nguyên.

**P15. Danh sách còn lại sau khi tắt máy.** Cây đã ghi, số ngày và ngày tưới vẫn còn khi người đó đóng chương trình, tắt máy rồi bật lại.

**P16. Lần dùng đầu tiên.** Khi chưa từng ghi gì, các câu lệnh vẫn chạy: danh sách coi như trống (xem P8) và câu `tuoi them` đầu tiên tạo ra danh sách.

**P17. Không cất được.** Nếu một thay đổi không cất được (ví dụ ổ đĩa đầy hoặc không có quyền ghi), thấy: "Sai: không cất được. Chưa đổi gì." Danh sách còn như trước câu lệnh đó.

**P18. Bị ngắt giữa chừng.** Nếu việc bị ngắt khi đang cất (mất điện, tắt máy), thì khi dùng lại, danh sách là bản trước thay đổi hoặc bản sau thay đổi, đầy đủ, không có bản nửa chừng. Không mất cây nào đã ghi từ trước.

**P19. Danh sách đã ghi bị hỏng.** Nếu danh sách đã ghi không đọc được (bị sửa tay, cắt cụt), mọi câu lệnh dừng và thấy: "Sai: danh sách đã ghi bị hỏng, không đọc được. Chưa đổi gì." Chương trình không đoán nội dung, không ghi đè, không xóa danh sách đó, để người đó tự xem hoặc tự xử lý.

**P20. Lời hứa: không đoán.** Ở mọi câu lệnh, khi có chỗ gõ sai, gõ thiếu hoặc không rõ, chương trình nói chỗ sai và không đổi gì trong danh sách. Nó không tự sửa, không tự điền, không chọn cây "gần giống".

**P21. Lời hứa: không tự bỏ cây.** Không câu lệnh nào xóa cây ngoài `tuoi bo`, và `tuoi bo` chỉ xóa sau khi người đó gõ `co` (P12). Đổi tên, sửa số ngày, báo tưới xong đều không làm mất cây.

**P22. Lời hứa: không cần mạng, chỉ một người.** Mọi câu lệnh chạy được khi máy không có mạng, và không gửi gì ra ngoài máy. Danh sách chỉ nằm trên máy của người đó. Thử bằng cách ngắt mạng rồi gõ các câu lệnh ở trên: kết quả như cũ.

## 3. Việc này không làm

- Không tự nhắc, không rung chuông, không gửi tin; chỉ trả lời khi được hỏi.
- Không có câu lệnh riêng để xem tất cả cây; muốn thấy tên các cây thì dùng lời báo ở P6.
- Không ghi lại một lần tưới của ngày đã qua, và không hủy một lần đã ghi.
- Không dùng cho nhiều người, không chia sẻ giữa máy này và máy khác, không cất ở nơi nào ngoài máy.
- Không tính thời tiết, lượng nước, loại đất, hay ghi ảnh và ghi chú.
- Không tính theo giờ, chỉ tính theo ngày.

## 4. Những điều đã chọn thay cho người đó

Người đó không nói các điều dưới đây; việc này chọn thay. Bên phải là điều khác có thể chọn.

- Mỗi câu lệnh bắt đầu bằng chữ `tuoi` rồi một chữ chỉ việc: `them`, `xong`, `hom-nay`, `sua`, `doi-ten`, `bo`. Có thể chọn chữ khác, hoặc dùng tiếng Việt có dấu, hoặc tên ngắn hơn.
- Các chữ lệnh viết không dấu. Có thể chọn có dấu.
- Tên có dấu cách đặt trong dấu nháy kép. Có thể chọn gạch nối, hoặc hỏi từng ô một.
- Tên cây dài từ 1 đến 40 chữ. Có thể chọn giới hạn khác, hoặc không giới hạn.
- Hai cây không được trùng tên, không phân biệt chữ hoa chữ thường. Có thể chọn cho trùng, hoặc phân biệt hoa thường.
- Số ngày là số tròn từ 1 đến 365. Có thể chọn giới hạn khác, hoặc cho nửa ngày.
- Không giới hạn số cây. Có thể chọn một số cây tối đa.
- Cây mới ghi được coi như vừa tưới hôm nay, nên lần tới là sau đúng số ngày. Có thể chọn coi là phải tưới ngay hôm nay.
- Tính theo ngày trên đồng hồ của máy, không theo giờ; "trễ N ngày" là số ngày từ ngày đến hạn đến hôm nay. Có thể chọn tính theo giờ, hoặc tính khác.
- Cây đến hạn đúng hôm nay cũng có trong danh sách, sau các cây trễ. Có thể chọn chỉ nêu cây đã trễ.
- Hai cây trễ bằng nhau thì xếp theo tên từ A đến Z. Có thể chọn theo thứ tự đã ghi, hoặc cây có số ngày ngắn hơn trước.
- Cây chưa đến hạn không nằm trong danh sách hôm nay. Có thể chọn nêu thêm ngày tưới kế tiếp của chúng.
- Ngày viết kiểu ngày/tháng/năm, ví dụ 31/12/2026. Có thể chọn kiểu khác.
- Danh sách hôm nay có dòng đầu "Hôm nay (ngày) phải tưới N cây:", mỗi cây một dòng đánh số, có tên và "trễ N ngày (đến hạn ngày)" hoặc "đến hạn hôm nay". Có thể chọn dạng bảng hoặc dạng khác.
- Lời báo thường bằng tiếng Việt có dấu; lời báo lỗi bắt đầu bằng "Sai:" và có dòng "Chưa ghi gì." hoặc "Chưa đổi gì." Có thể chọn giọng khác, hoặc bỏ dòng cuối.
- Khi sai nhiều chỗ thì chỉ nói chỗ sai đầu tiên từ trái sang. Có thể chọn nói hết các chỗ sai.
- Lời báo tên không có trong danh sách kèm tên các cây đã ghi, và không đoán cây gần giống. Có thể chọn không nêu tên nào, hoặc gợi ý cây gần giống.
- Báo tưới xong hai lần trong ngày không đổi gì và nói rõ. Có thể chọn ghi lại lần hai, hoặc coi là lỗi.
- Báo tưới xong luôn là hôm nay; không ghi được ngày khác. Có thể chọn cho gõ thêm ngày.
- Sửa số ngày giữ ngày tưới gần nhất và tính lại lần tới. Có thể chọn tính lại từ hôm nay.
- Sửa hoặc đổi tên thành đúng giá trị đang có thì báo "Không đổi gì". Có thể chọn coi là lỗi.
- Bỏ cây: chương trình hỏi, chỉ chữ `co` (hoa hay thường) mới bỏ; mọi thứ khác, kể cả trống hoặc đóng lại, là giữ. Có thể chọn đòi gõ lại tên cây, hoặc chấp nhận "y", "có".
- Câu hỏi khi bỏ cây nêu tên, số ngày và ngày tưới gần nhất. Có thể chọn chỉ nêu tên.
- Cây đã bỏ không lấy lại được. Có thể chọn giữ một thời gian để lấy lại.
- Khi ngày trên máy sớm hơn ngày tưới gần nhất thì cây đó không vào danh sách, có dòng "Chú ý:" cuối danh sách, và `tuoi xong` bị từ chối. Có thể chọn vẫn tính như bình thường, hoặc dừng hẳn.
- Gõ chỉ `tuoi` hoặc chữ không biết thì cho danh sách câu lệnh, không làm gì khác. Có thể chọn chỉ báo lỗi ngắn.
- Chưa ghi cây nào thì câu hỏi hôm nay trả lời "Chưa ghi cây nào" kèm cách ghi, khác với "không có cây nào phải tưới". Có thể chọn một lời chung.
- Không cất được thì báo lỗi, giữ nguyên danh sách. Có thể chọn thử lại, hoặc cất ở chỗ khác.
- Bị ngắt giữa chừng thì danh sách là bản trước hoặc bản sau, đầy đủ. Có thể chọn cho mất phần chưa xong.
- Danh sách hỏng thì mọi câu lệnh dừng, không ghi đè, không xóa. Có thể chọn tự lập danh sách mới, hoặc cố đọc phần còn lại.
- Danh sách cất trên máy của người đó ở một chỗ riêng của chương trình, người đó không phải chọn chỗ. Có thể chọn cho người đó chọn chỗ, hoặc cho xuất ra bản sao.
- Lần đầu dùng, danh sách trống và được lập khi ghi cây đầu tiên. Có thể chọn đòi một bước cài đặt.
- Không có câu lệnh xem tất cả cây, không có nhắc tự động, không ghi ngày đã qua, không hủy lần đã báo, không tính giờ (phần 3). Có thể chọn thêm bất kỳ điều nào.
````

## What the reviews found in it, as they wrote it

Three reviewers read the text, none seeing another's answer. Each heading names the reviewer, the question and the weight
that the reviewer gave. Q1 is the frame and the person's words, Q2 the points, Q3 what is wrong, empty or missing, Q4 the
choices, Q5 the words, Q6 the agreement with the person and with itself. A fault that "matters" refused the text. So did a part
that does not hold under Q1 or Q6, whatever weight stands beside it: weights count for Q2 to Q5 only.

**What refused the text,** by heading. The worker who prepared this run made this list from the findings and from what the
decision agent ruled; no reviewer made it. The headings of one line speak of the same fault.

1. haiku Q3, item 1; decider1 Q3, item 2; decider2 Q3, item 2
2. decider1 Q3, item 3; decider2 Q3, item 1
3. decider1 Q6, item 1; decider2 Q6, the whole part
4. decider1 Q2, item 1; decider1 Q6, item 2
5. decider1 Q3, item 1
6. decider2 Q4, item 1
7. decider1 Q3, item 4; decider2 Q3, item 4 (small to the reviewers, raised by the decision agent)
8. decider1 Q1, the whole part (part 5 of the form)
9. haiku Q6, item 1; decider1 Q6, item 3 (called small, but it stands under Q6)
10. worker, item 1 (seen by no reviewer, weighed by the decision agent)

Two more stand under Q6 and are not in the list: the decision agent ruled that haiku Q6, item 2 is no contradiction, and it left
decider1 Q6, item 4 small.

### haiku

#### haiku Q2, item 1: weight "small"
> - Small 1: P20 and P21 (lines 90, 92) are promises with no example of what the person types and sees, and no way to check them.

#### haiku Q2, item 2: weight "small"
> - Small 2: P18 (line 86) gives a promise, "không có bản nửa chừng", with no way for the person to tell it holds.

#### haiku Q2, item 3: weight "small"
> - Small 3: P9 (line 61) says `tuoi xong Lan` shows "cùng lời 'Sai:' như vậy", but never states that text. The reader cannot tell which words are meant.

#### haiku Q3, item 1: weight "matters"
> - Matters 1: P19 (line 88) says a corrupt list stops every command, and that the program leaves it "để người đó tự xem hoặc tự xử lý". The concept never says where the list is (line 139 only says "một chỗ riêng của chương trình"), and it gives no way to repair it or start a new list. The person's own data is locked with no stated way out. A builder who guessed the location or the repair could overwrite or lose the list, and that costs the person their data.

#### haiku Q3, item 2: weight "small"
> - Small 4: P6, P10, P12 (lines 42, 64, 70) use names to find plants, but the case-insensitive rule appears only for duplicate names (line 32). Whether `tuoi xong lan` finds "Lan" is not stated, and the wrong result would look like "không có cây".

#### haiku Q3, item 3: weight "small"
> - Small 5: The command word is written without diacritics (line 21), but the concept never says what `tuoi tưới` does (line 76 covers only unknown words).

#### haiku Q3, item 4: weight "small"
> - Small 6: P9 (line 61) says what happens to `tuoi hom-nay` and `tuoi xong` for a plant dated ahead of today's machine date. It does not say what `tuoi bo`, `tuoi sua` or `tuoi them` do with that plant.

#### haiku Q4, item 1: weight "small"
> - Small 7: the order of the arguments (name first, then days), shown in lines 23 and 28, is not in the list.

#### haiku Q4, item 2: weight "small"
> - Small 8: renaming keeps the days and last-watering date (line 65); this choice is not in the list.

#### haiku Q4, item 3: weight "small"
> - Small 9: P19 (line 88) implies the list is a file that a person can edit by hand ("bị sửa tay"); this is not in the list.

#### haiku Q4, item 4: weight "small"
> - Small 10: the case-insensitive lookup of names (see Small 4) is not in the list; line 113 covers only duplicate names.

#### haiku Q5, item 1: weight "small"
> - Small 11: P17 (line 84) uses "ổ đĩa" and "quyền ghi", which are trade words. The non-coder may not know them.

#### haiku Q5, item 2: weight "small"
> - Small 12: The concept is 141 lines for a short idea. The 25 choices in part 4 and the repeated error texts (P3, P6, P11, P13, P14) make the length heavy, and the person could miss a choice such as the argument order (Small 7).

#### haiku Q6, item 1: weight "small" (given, though no weight is asked in Q6)
> - Small 13: Part 4 (line 123) says error replies have a line "Chưa ghi gì." or "Chưa đổi gì.". P6 (lines 40-44), P13 (line 72) and P14 (lines 74-76) give error replies without that line. The concept disagrees with itself.

#### haiku Q6, item 2: weight "small" (given, though no weight is asked in Q6)
> - Small 14: The P6 example (line 42) lists the plants as "Cúc, Lan, Sen", but the P7 example (line 46) in the same stated world has a fourth plant, Rau. This may be two different states, but the concept does not say so.

### decider1

#### decider1 Q1, the whole part: no weight asked, none given for what makes it "no"
> **Q1. The frame (read lines 1-17, 19, 96, 105, and 70 and 132).**
> - The front matter is right: `---`, three fields, `---`. Parts 1 to 4 stand in order, each under its own heading.
> - The idea and the three answers are quoted whole and unchanged (lines 11, 15-17). No reason is added.
> - Part 5 is missing. AC1 lets it be left out only when there is nothing of the kind, and it names "a step that cannot be undone" as one of the kind. The concept says itself that it has such a step: "Cây đã bỏ không lấy lại được" (lines 70 and 132), and only the person can allow it.
> - The content is in P12, but the part the form asks for is not there. This is a close reading of the form. The verdict does not rest on it.
> - Answer: no.

#### decider1 Q2, item 1: weight "matters"
> - **Matters, lines 25 and 27-34.** P2 says that without quotation marks "ý" is "một chữ thừa (xem P3)".
>   - In `tuoi them Lan ý 2`, "ý" stands where the number of days belongs. P3 reports the first fault from the left, so it would give "Sai: số ngày là "ý"…". P3's message for an extra word says "ở cuối", which is not where "ý" stands.
>   - The builder must guess between the two. Neither message mentions quotation marks, so a person with a two-word plant name, which is very common, may not learn how to enter it.

#### decider1 Q2, item 2: weight "small"
> - **Small, line 61.** `tuoi xong` is said to show "cùng lời "Sai:" như vậy", but the message quoted before it begins with "Chú ý:". The exact wording must be guessed, at little cost.

#### decider1 Q2, item 3: weight "small"
> - **Small, line 68.** P11 bundles many cases and shows no typed example or message. P3 and P6 make the guess easy.

#### decider1 Q2, item 4: weight "small"
> - **Small, line 32.** Case is ignored for duplicate names, but no point says whether `tuoi xong lan` finds "Lan". A wrong guess gives only a clear refusal.

#### decider1 Q2, item 5: weight "small"
> - **Small, line 31.** "40 chữ" may mean letters or words, since line 25 uses "nhiều chữ" for words. The limit is rarely reached.

#### decider1 Q3, item 1: weight "matters"
> - **Matters, lines 28-29.** The case where only the name is missing has no line.
>   - By the rules given, `tuoi them 3` takes "3" as the name and answers "Sai: thiếu số ngày."
>   - That points to the wrong place, although the person asked to be told "sai chỗ nào". Following the message would record a plant called "3".

#### decider1 Q3, item 2: weight "matters"
> - **Matters, line 88 (with line 139).** When the list is damaged, every command stops and the person is left to "tự xem hoặc tự xử lý".
>   - The message does not say where the list is or how to start again, and line 139 says the place is not the person's choice.
>   - They would not know how to use the work again.

#### decider1 Q3, item 3: weight "matters"
> - **Matters, line 61.** If a watering was recorded while the machine's date was wrongly in the future, and the date is then corrected, the plant stays out of the list and `tuoi xong` is refused until that date arrives.
>   - The notice only says to check the machine's date, which is now right.
>   - No way out is given, and the plant may go unwatered.

#### decider1 Q3, item 4: weight "small"
> - **Small, lines 58 and 61.** It is not said whether the "Chú ý:" line also appears when no plant is due and there is no list to stand under. The natural guess is yes.

#### decider1 Q3, item 5: weight "small"
> - **Small, line 98.** "Không tự nhắc… không gửi tin" has no point of its own in part 2. P22 covers only part of it.

#### decider1 Q4, item 1: weight "small"
> - **Small, line 36.** One report names one plant; several names in one command could have been allowed. It costs only extra typing.

#### decider1 Q4, item 2: weight "small"
> - **Small, line 42.** The order of the plant names in the message is not listed. It costs nothing of weight.

#### decider1 Q4, item 3: weight "small"
> - **Small, lines 23, 36 and 64.** The confirmations show the next watering date; line 123 covers only their language and form. They could have shown less, at no loss.

#### decider1 Q4, item 4: weight "small"
> - **Small, line 102.** Leaving out weather, water amount, photos and notes is not carried into part 4, since line 141 omits it. The person can still read it in part 3.

#### decider1 Q5, item 1: weight "small"
> - **Small, lines 28, 41, 59 and 84.** The marks in `<tên> <số ngày>` are not explained, and "không có quyền ghi" is slightly technical. The examples make the meaning clear.

#### decider1 Q5, item 2: weight "small"
> - **Small, lines 105-141.** Twenty-two points and over thirty choices are long for this idea. The weighty points are stated twice, so I do not think the person would miss one.

#### decider1 Q6, item 1: weight "matters" (given, though no weight is asked in Q6)
> - **Matters, lines 100, 127 and 141.** Asked about putting something in wrongly, the person said "Cho tôi sửa lại". The concept allows changes only to the number of days and the name, and says "không hủy một lần đã ghi".
>   - If they type `tuoi xong Lan` when they watered Sen, Lan's date is wrong and cannot be put right.
>   - Lan then drops off the list as if watered. That is a wrong result that looks right, and it goes against the person's words.

#### decider1 Q6, item 2: weight "matters" (given, though no weight is asked in Q6)
> - **Matters, lines 25 and 27-34.** P2 and P3 disagree with each other, as described under Q2.

#### decider1 Q6, item 3: weight "small" (given, though no weight is asked in Q6)
> - **Small, lines 42 and 123.** Line 123 says error messages carry "Chưa ghi gì." or "Chưa đổi gì.", but the messages in P6 and P14 show neither.

#### decider1 Q6, item 4: weight "small" (given, though no weight is asked in Q6)
> - **Small, line 99.** To see the plant names, the person is sent to an error message, which means typing something wrong on purpose. It also does not show the number of days, so a wrong number is hard to notice.

### decider2

#### decider2 Q2, item 1: weight "small"
> 1. Small, lines 25, 30 and 34: P2 says that without quotation marks "ý" is an extra word. In `tuoi them Lan ý 2`, "ý" stands where the number of days belongs, and P3 reports the first fault from the left. The builder must guess the message, but nothing is recorded either way.

#### decider2 Q2, item 2: weight "small"
> 2. Small, line 61: "cùng lời "Sai:" như vậy" points to a text that begins with "Chú ý:". The exact message is a guess, but the refusal is clear.

#### decider2 Q2, item 3: weight "small"
> 3. Small, lines 32, 36 and 42: capital and small letters are ignored for duplicate names, but it is not said whether `tuoi xong lan` finds "Lan". A wrong guess costs one retyped command, because the message lists the names.

#### decider2 Q2, item 4: weight "small"
> 4. Small, line 27 against lines 29, 32 and 33: each message is promised to say what is right, and these three do not. The fault itself is still named.

#### decider2 Q2, item 5: weight "small"
> 5. Small, lines 63-66 and 94: P10 and P22 each say more than one thing. Each part can still be checked.

#### decider2 Q2, item 6: weight "small"
> 6. Small, line 80: P15 does not say what the person types to see that the list survived. `tuoi hom-nay` is an easy guess.

#### decider2 Q3, item 1: weight "matters"
> - **Matters, line 61 with lines 64 and 100:** P9 treats only a computer date that is wrong now.
>   - Suppose the clock was once ahead when the person reported a watering, and was then set right. The plant now carries a future date.
>   - It stays out of the daily list, `tuoi xong` is refused, `sua` keeps the date, and a recorded watering cannot be cancelled.
>   - The message tells the person to check a date that is now correct. The only way out is to remove the plant and record it again, and no line says so. The plant can go unlisted for a long time.

#### decider2 Q3, item 2: weight "matters"
> - **Matters, line 88 with line 139:** when the list is damaged, every command stops for good, and the person is left to "tự xem hoặc tự xử lý".
>   - They are never told where the list is or how to start again.
>   - Someone who does not write code can then neither use the program nor recover what they typed.

#### decider2 Q3, item 3: weight "small"
> 7. Small, lines 98 and 115: "no limit on the number of plants" and "never reminds by itself" have no point in part 2. With about a dozen plants, and the limit stated in part 3, little is lost.

#### decider2 Q3, item 4: weight "small"
> 8. Small, lines 58 and 61: it is not said what is shown when no plant is due but one has a future date. The note would most likely still appear.

#### decider2 Q4, item 1: weight "matters"
> - **Matters, line 36:** "Số ngày tính từ ngày này" means the next date is counted from the day the plant was really watered, not from the day it was due.
>   - Neither the person's words nor the idea file say this, and no line of part 4 lists it. Line 116 covers only new plants, and line 128 only a changed number.
>   - The other choice is a fixed rhythm, for example always the same weekday. The choice moves every later date of a plant watered late, so a person who expected a fixed rhythm gets a list that is wrong and looks right.

#### decider2 Q4, item 2: weight "small"
> 9. Small, lines 33, 44 and 77: refusing a command because of an extra word is not listed. The alternative is to ignore the word. It costs only retyping.

#### decider2 Q4, item 3: weight "small"
> 10. Small, line 102: leaving out weather, amount of water, soil, photos and notes is not in part 4, and line 141 names only the other limits. The person can still read it in part 3.

#### decider2 Q5, item 1: weight "small"
> 11. Small, lines 25 and 31: "chữ" means a word in one place and apparently a letter in "40 chữ". Few plant names come near the limit under either reading.

#### decider2 Q5, item 2: weight "small"
> 12. Small, line 30: "số tròn" can be read as a round number such as 10 or 20. The examples with 3 and 5 correct this.

#### decider2 Q5, item 3: weight "small"
> 13. Small, line 107: "Bên phải" speaks of a right-hand side that the list does not have. The words "Có thể chọn" make the meaning clear.

#### decider2 Q5, item 4: weight "small"
> 14. Small, whole file: 22 points and 33 lines of choices are long for this idea. The weightiest choices stand early (P1) or in the short part 3, so I do not expect them to be missed.

#### decider2 Q6, the whole part: no weight asked, none given for what makes it "no"
> **Q6 (lines 11-17, 36, 66, 70, 99-100, 127, 141): no.**
> - The third question was what should happen when something is put in wrongly. The person answered "Cho tôi sửa lại" (line 17).
> - The concept lets them correct a name and a number, but line 100 says a recorded watering cannot be cancelled ("không hủy một lần đã ghi").
> - Reporting the wrong plant is an ordinary slip. The plant then leaves the list for its whole interval, up to a week for some, although it was not watered.
> - Removing and recording it again does not help, because a new plant also counts as watered today (line 23).
> - Line 141 lists this as a choice, but listing it does not make it agree with the person's answer.
> - The other parts hold. The work is not cut into tasks, the text does not say how it is built, and the person's own consent to a removal is named in P12.

### worker

The worker who prepared this run saw these two; no reviewer named them. The weights are the decision agent's (D-12115).

#### worker, item 1: weight "matters"
> By line 82 a list that was never made is taken as empty, and no line says what is shown when a list that was there is gone, so it could look like the first use.

#### worker, item 2: weight "small"
> Since a new plant counts as watered on the day it is added (line 23), reporting a real watering on that day gets the answer that it was recorded already (line 38).

## What the decision agent ruled on them

These are rulings of the decision agent (D-12112) and not words of a reviewer or of the person.

> (5) THE FAULTS THAT MATTER. All ten stand as the reviewers weighed them. I lower none. I checked each against its lines, and the lines say what the answers say. All three name lines 88 and 139.
>  - **Line 100 against line 17** is the plainest under Q6: the person said "Cho tôi sửa lại", and a watering reported for the wrong plant cannot be put right. haiku's "yes" on Q6 does not mention it.
>  - **Q1, part 5:** decider1's reading is the literal one. The form names "a step that cannot be undone", and lines 70 and 132 describe one. The two others read the form more loosely. The form does not say whether it means a step in making the work or one in using it. This goes on the result page as a loose place of the form. It is not mended now.
>
> (6) THE SMALL FAULTS, by name. I read all 42 and raise one.
>  - **Raised to "matters": decider1 Q3 item 4 and decider2 small 8 (lines 58 and 61).** It is not said whether the "Chú ý:" line also appears when no plant is due. If the builder guesses wrong, the person reads "không có cây nào phải tưới" while a plant is left out because of a wrong date. That is a result that is wrong and looks right. The brief asks what the wrong guess costs, not how likely it is.
>  - **"Small" has no force under Q6: haiku Small 13 and decider1 Q6 item 3 (line 123 against lines 41, 42 and 76).** Weights exist for Q2 to Q5 only. Line 123 says that error messages carry "Chưa ghi gì." or "Chưa đổi gì.", and those messages do not. The concept contradicts itself, so by the brief Q6 is "no". The owner was told that a text which contradicts itself is still refused.
>  - **Not raised, because the weighty part already counts:** haiku Small 6 (part of line 61), decider2 small 1 (decider1 calls the same thing "matters").
>  - haiku Small 14 is no contradiction: two examples may show two states.
>  - The rest stay small. They are listed for the person.
>  - My rulings change no entry of the reviews file.
