---
id: REQ-026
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

Trong các ví dụ, hôm nay là 31/12/2026. Tên cây và số ngày trong ví dụ chỉ để minh họa. Mỗi câu lệnh bắt đầu bằng chữ `tuoi`, rồi một chữ chỉ việc, viết không dấu. Phần đặt trong dấu < > là chỗ người đó gõ vào, không gõ dấu < >. Mọi lời báo sai bắt đầu bằng "Sai:", nói rõ sai ở chỗ nào, rồi đến dòng "Chưa đổi gì."; dưới đây chỉ ghi dòng "Sai:". Khi sai nhiều chỗ thì chỉ nói chỗ sai đầu tiên, tính từ trái sang.

**P1. Ghi một cây mới.** Gõ `tuoi them 3 Lan` thì thấy: "Đã ghi: Lan, 3 ngày tưới một lần. Cây mới phải tưới ngay hôm nay (31/12/2026)." Từ đó cây Lan có trong danh sách. Số ngày gõ trước, tên gõ sau.

**P2. Tên cây.** Tên là mọi chữ đứng sau số ngày, có nhiều chữ cũng không cần dấu nháy: `tuoi them 2 Lan ý` ghi cây tên "Lan ý". Tên dài từ 1 đến 40 chữ cái, chữ số hoặc dấu cách cộng lại; không có dấu /. Dấu cách thừa ở đầu và cuối bị bỏ, nhiều dấu cách liền nhau coi là một. Khi tìm cây theo tên ở mọi câu lệnh, chữ hoa và chữ thường coi như nhau (`tuoi xong lan` tìm ra cây "Lan"), nhưng có dấu và không dấu là khác nhau (Lan khác Lân). Lời báo luôn viết tên đúng như lúc ghi.

**P3. Ghi cây mà gõ sai hoặc thiếu.** Các trường hợp và dòng "Sai:":
- `tuoi them`: "Sai: thiếu số ngày và tên cây. Gõ: tuoi them <số ngày> <tên>."
- `tuoi them 3`: "Sai: thiếu tên cây. Gõ: tuoi them <số ngày> <tên>."
- `tuoi them Lan 3` (đảo thứ tự): "Sai: số ngày là "Lan", cần một số nguyên từ 1 đến 365. Gõ: tuoi them <số ngày> <tên>."
- Số ngày là `ba`, `0`, `-2`, `2.5` hay `400`: cùng cách nói, ví dụ "Sai: số ngày là "400", cần một số nguyên từ 1 đến 365. Gõ: tuoi them <số ngày> <tên>."
- Tên dài quá: "Sai: tên cây dài 47 chữ, tối đa 40 (tính cả dấu cách)."
- Tên có dấu /: "Sai: tên cây không được có dấu /."
- Tên đã có (hoa thường coi như nhau): "Sai: đã có cây tên Lan."
Không ghi gì, danh sách giữ nguyên.

**P4. Báo đã tưới xong.** Gõ `tuoi xong Lan` thì thấy: "Đã ghi: Lan tưới hôm nay 31/12/2026. Lần tới: 03/01/2027." Lần tới tính từ ngày tưới thật, không tính từ ngày đến hạn. Báo luôn là cho hôm nay. Cây mới chưa báo lần nào thì lần đầu báo cũng ghi như vậy.

**P5. Báo tưới xong hai lần trong một ngày.** Gõ `tuoi xong Lan` lần nữa trong cùng ngày thì thấy: "Lan đã ghi tưới hôm nay rồi. Không đổi gì." Ngày tưới và ngày lần tới giữ như cũ.

**P6. Sửa lại một lần báo nhầm.** Báo nhầm cây (gõ `tuoi xong Lan` mà thật ra tưới Sen) thì gõ `tuoi lui Lan`. Thấy: "Đã lui: Lan về lần tưới trước, 28/12/2026. Lần tới: 31/12/2026." Nếu trước đó chưa báo lần nào thì thấy: "Đã lui: Lan về chưa tưới lần nào. Lần tới: 29/12/2026." (đó là ngày ghi cây). Chỉ lui được một lần báo, là lần gần nhất; lần báo cũ hơn không lấy lại được. Lui xong, lần ghi bị lui không còn.

**P7. Lui mà gõ sai hoặc không có gì để lui.** Thiếu tên, hoặc tên không có trong danh sách: lời "Sai:" như P13. Cây chưa có lần báo nào, hoặc đã lui rồi: "Sai: không có lần báo nào của Lan để lui."

**P8. Hỏi hôm nay phải tưới những cây nào.** Gõ `tuoi hom-nay`. Ví dụ: Sen tưới mỗi 7 ngày, lần cuối 20/12; Cúc mỗi ngày, lần cuối 29/12; Lan mỗi 3 ngày, lần cuối 28/12; Rau mỗi 3 ngày, lần cuối 30/12. Thấy:

```
Hôm nay (31/12/2026) phải tưới 3 cây:
1. Sen - trễ 4 ngày (đến hạn 27/12/2026)
2. Cúc - trễ 1 ngày (đến hạn 30/12/2026)
3. Lan - đến hạn hôm nay
```

Cây trễ nhiều ngày nhất đứng đầu; cây đến hạn đúng hôm nay đứng sau các cây trễ; hai cây trễ bằng nhau thì xếp theo tên, từ A đến Z. Cây chưa đến hạn (như Rau) không có trong danh sách. Cây mới ghi mà chưa báo lần nào thì đến hạn từ ngày ghi, nên nếu chưa báo thì mỗi ngày trôi qua trễ thêm một ngày.

**P9. Hỏi mà không có cây nào phải tưới, hoặc chưa có cây nào.**
- Có cây nhưng chưa cây nào đến hạn: "Hôm nay (31/12/2026) không có cây nào phải tưới."
- Chưa ghi cây nào: "Chưa ghi cây nào. Gõ: tuoi them <số ngày> <tên>."

**P10. Đồng hồ của máy chỉ ngày trước ngày tưới đã ghi.** Nếu ngày của máy sớm hơn ngày tưới gần nhất của một cây (ví dụ máy từng chạy sai ngày lúc báo), thì cây đó không có trong danh sách hôm nay, và cuối câu trả lời của `tuoi hom-nay` có dòng: "Chú ý: Lan ghi tưới ngày 05/01/2027, sau ngày hôm nay của máy (31/12/2026)." Dòng này hiện cả khi không có cây nào phải tưới (sau dòng của P9). Gõ `tuoi xong Lan` lúc đó thì thấy: "Sai: Lan đã ghi tưới ngày 05/01/2027, sau ngày hôm nay của máy (31/12/2026). Nếu ngày trên máy sai thì sửa ngày máy. Nếu lần báo đó nhầm thì gõ: tuoi lui Lan." Các câu lệnh khác (`them`, `sua`, `doi-ten`, `bo`, `lui`, `tat-ca`) chạy như thường với cây đó.

**P11. Sửa số ngày hoặc đổi tên.**
- `tuoi sua 5 Lan` thì thấy: "Đã sửa: Lan, nay 5 ngày tưới một lần. Lần tới: 05/01/2027." Ngày tưới gần nhất giữ nguyên, lần tới tính lại theo số ngày mới. Cây chưa báo lần nào thì lần tới vẫn là ngày ghi cây.
- `tuoi doi-ten Lan / Lan ý` thì thấy: "Đã đổi tên: Lan thành Lan ý." Số ngày và ngày tưới giữ nguyên. Chỉ đổi chữ hoa thành chữ thường hay ngược lại cũng được.
- Sửa thành đúng giá trị đang có thì thấy: "Không đổi gì: Lan đã là 5 ngày một lần." (hoặc "Không đổi gì: tên đã như vậy.")

**P12. Sửa mà gõ sai hoặc thiếu.**
- `tuoi sua`, `tuoi sua 5`, số ngày sai, tên không có: cùng lời như P3 và P13, với "Gõ: tuoi sua <số ngày> <tên>."
- `tuoi doi-ten`: "Sai: thiếu tên cũ và tên mới. Gõ: tuoi doi-ten <tên cũ> / <tên mới>."
- `tuoi doi-ten Lan`: "Sai: thiếu dấu / và tên mới. Gõ: tuoi doi-ten <tên cũ> / <tên mới>."
- `tuoi doi-ten / Lan`: "Sai: thiếu tên cũ." `tuoi doi-ten Lan /`: "Sai: thiếu tên mới."
- Hai dấu /: "Sai: có hai dấu /, chỉ được một."
- Tên mới sai (quá dài) hoặc trùng một cây khác: cùng lời như P3. Tên cũ không có: như P13.

**P13. Báo xong hoặc bỏ mà tên không đúng.**
- Thiếu tên (`tuoi xong`): "Sai: thiếu tên cây. Gõ: tuoi xong <tên>." (tương tự cho `bo`)
- Tên không có (`tuoi xong Lang`): "Sai: không có cây tên Lang. Các cây đã ghi: Cúc, Lan, Rau, Sen." Tên các cây xếp từ A đến Z. Chương trình không đoán là cây gần giống nào.
- Chưa có cây nào: "Sai: không có cây tên Lang. Chưa ghi cây nào."

**P14. Bỏ một cây.** Gõ `tuoi bo Lan` thì chương trình hỏi: "Bỏ cây Lan (5 ngày tưới một lần, tưới gần nhất 31/12/2026)? Gõ co để bỏ, gõ gì khác để giữ." Chỉ khi người đó gõ đúng chữ `co` (hoa hay thường đều được) thì cây bị bỏ và thấy: "Đã bỏ cây Lan." Gõ chữ khác, gõ trống, hoặc không trả lời mà đóng lại thì thấy: "Giữ lại cây Lan." (hoặc không thấy gì nếu đóng lại), và cây vẫn còn nguyên. Cây đã bỏ không lấy lại được ngoài cách ghi lại từ đầu bằng `tuoi them`. Khi tên sai thì không hỏi gì, không bỏ gì.

**P15. Xem tất cả các cây.** Gõ `tuoi tat-ca`. Ví dụ thấy:

```
Đã ghi 2 cây:
1. Lan - 3 ngày một lần - tưới gần nhất 28/12/2026 - lần tới 31/12/2026
2. Rau - 3 ngày một lần - chưa tưới lần nào - lần tới 31/12/2026
```

Các cây xếp theo tên từ A đến Z. Chưa có cây nào thì thấy lời như P9.

**P16. Gõ không đúng cách ngay từ đầu.**
- Chỉ gõ `tuoi`: thấy danh sách các câu lệnh (`them`, `xong`, `lui`, `hom-nay`, `tat-ca`, `sua`, `doi-ten`, `bo`, `lam-lai`), mỗi câu một dòng kèm cách gõ và một lời ngắn nói làm gì. Không có dòng "Sai:".
- Gõ chữ không biết, kể cả có dấu (`tuoi tuoinuoc`, `tuoi tưới`): "Sai: không có câu lệnh "tuoinuoc"." rồi cùng danh sách câu lệnh.
- `tuoi hom-nay`, `tuoi tat-ca` hay `tuoi lam-lai` mà có chữ thừa: "Sai: thừa chữ "xanh" sau hom-nay."
- Chữ chỉ việc viết hoa hay thường đều được (`tuoi XONG Lan`).
Danh sách cây giữ nguyên trong mọi trường hợp.

**P17. Danh sách còn lại sau khi tắt máy, và lần dùng đầu.** Cây đã ghi, số ngày, ngày tưới vẫn còn khi người đó đóng chương trình, tắt máy rồi bật lại; gõ `tuoi tat-ca` để thấy. Khi chưa từng ghi gì, các câu lệnh vẫn chạy: danh sách coi như trống và `tuoi them` đầu tiên lập ra danh sách.

**P18. Không cất được.** Nếu một thay đổi không cất được (máy không cho ghi vào chỗ cất, hoặc hết chỗ), thấy: "Sai: không cất được." Rồi "Chưa đổi gì." Danh sách còn như trước câu lệnh đó.

**P19. Bị ngắt giữa chừng.** Nếu việc cất bị ngắt (mất điện, tắt máy), thì khi dùng lại gõ `tuoi tat-ca` sẽ thấy danh sách như trước hoặc như sau câu lệnh đó, đầy đủ; không có cây nào mất đi hay còn nửa chừng.

**P20. Danh sách đã ghi bị hỏng.** Nếu danh sách không đọc được (bị sửa tay, cắt cụt), mọi câu lệnh cần đọc nó (`them`, `xong`, `lui`, `hom-nay`, `tat-ca`, `sua`, `doi-ten`, `bo`) dừng và thấy: "Sai: danh sách đã ghi bị hỏng, không đọc được. Nó nằm ở: <chỗ cất>. Muốn lập danh sách trống mới thì gõ: tuoi lam-lai." Rồi "Chưa đổi gì." (Câu lệnh gõ sai cách thì được báo chỗ sai trước, như P3 và P16; `tuoi` một mình và chữ không biết không cần đọc danh sách.) Gõ `tuoi lam-lai` thì chương trình hỏi: "Lập danh sách trống mới? Danh sách hỏng được giữ lại nguyên ở <chỗ khác>, không bị xóa. Gõ co để lập, gõ gì khác để thôi." Gõ `co` thì thấy: "Đã lập danh sách trống. Bản hỏng giữ ở: <chỗ khác>." Gõ chữ khác, trống, hoặc đóng lại thì không đổi gì. Gõ `tuoi lam-lai` khi danh sách không hỏng thì thấy: "Sai: danh sách không hỏng, không cần làm lại." Rồi "Chưa đổi gì."

**P21. Danh sách đã ghi biến mất.** Nếu người đó tự xóa danh sách, chương trình không biết là đã có trước, và coi như lần dùng đầu (P17): `tuoi hom-nay` thấy "Chưa ghi cây nào. Gõ: tuoi them <số ngày> <tên>." Đây là giới hạn đã biết, không có lời cảnh báo nào.

**P22. Lời hứa: không đoán.** Ở mọi câu lệnh, khi có chỗ gõ sai, gõ thiếu hoặc không rõ, chương trình nói chỗ sai và không đổi gì trong danh sách. Nó không tự sửa, không tự điền, không chọn cây "gần giống". Thử: gõ `tuoi xong Lang` khi có cây Lan thì chỉ thấy lời "Sai:" của P13, và `tuoi tat-ca` cho thấy danh sách y như trước.

**P23. Lời hứa: không tự bỏ cây.** Không câu lệnh nào xóa cây ngoài `tuoi bo`, và `tuoi bo` chỉ xóa sau khi người đó gõ `co` (P14). Đổi tên, sửa số ngày, báo tưới xong, lui và lập lại danh sách đều không làm mất cây nào đang đọc được. Thử: sau mỗi câu lệnh đó gõ `tuoi tat-ca`, số cây không đổi.

**P24. Lời hứa: chỉ trả lời khi được hỏi.** Chương trình không tự nhắc, không rung chuông, không gửi tin, không tự chạy khi người đó không gõ câu lệnh. Thử: để máy bật cả ngày không gõ gì thì không thấy gì hiện ra.

**P25. Lời hứa: không cần mạng, chỉ một người.** Mọi câu lệnh chạy được khi máy không có mạng, và không gửi gì ra ngoài máy. Danh sách chỉ nằm trên máy của người đó. Thử: ngắt mạng rồi gõ các câu lệnh ở trên, kết quả như cũ.

## 3. Việc này không làm

- Không tự nhắc, không rung chuông, không gửi tin; chỉ trả lời khi được hỏi (P24).
- Không ghi lại một lần tưới của ngày đã qua; báo xong luôn là cho hôm nay.
- Không lui được quá một lần báo.
- Không lấy lại được cây đã bỏ.
- Không biết khi người đó tự xóa danh sách (P21).
- Không dùng cho nhiều người, không chia sẻ giữa máy này và máy khác, không cất ở nơi nào ngoài máy (P25).
- Không tính thời tiết, lượng nước, loại đất, ảnh hay ghi chú.
- Không tính theo giờ, chỉ tính theo ngày.

## 4. Những điều đã chọn thay cho người đó

Người đó không nói các điều dưới đây; việc này chọn thay. Sau mỗi điều là điều khác có thể chọn.

- Mỗi câu lệnh bắt đầu bằng chữ `tuoi` rồi một chữ chỉ việc: `them`, `xong`, `lui`, `hom-nay`, `tat-ca`, `sua`, `doi-ten`, `bo`, `lam-lai`. Có thể chọn chữ khác, hoặc ít việc hơn, hoặc tiếng Việt có dấu.
- Chữ chỉ việc viết không dấu, hoa thường như nhau; chữ có dấu bị coi là chữ không biết. Có thể chọn nhận cả có dấu.
- Có thêm việc `lui` (sửa lần báo nhầm), `tat-ca` (xem tất cả cây) và `lam-lai` (lập danh sách trống khi hỏng); người đó chỉ nói "sửa lại" và "bỏ cây". Có thể chọn không thêm, hoặc thêm việc khác như cho gõ lại ngày tưới.
- Thứ tự gõ: số ngày trước, tên sau (`tuoi them 3 Lan`), để thiếu tên hay thiếu số ngày luôn nhận ra được. Có thể chọn tên trước, hoặc hỏi từng ô một.
- Tên là mọi chữ sau số ngày, không cần dấu nháy; riêng `doi-ten` dùng dấu / giữa tên cũ và tên mới, nên tên không được có dấu /. Có thể chọn dấu nháy kép, hoặc dấu khác.
- Tên dài từ 1 đến 40 chữ cái, chữ số hoặc dấu cách; dấu cách thừa ở đầu, cuối bị bỏ, nhiều dấu cách liền coi là một. Có thể chọn giới hạn khác, hoặc không giới hạn, hoặc giữ nguyên dấu cách.
- Hai cây không được trùng tên, hoa thường như nhau, có dấu khác không dấu. Có thể chọn cho trùng, phân biệt hoa thường, hoặc coi có dấu và không dấu là như nhau.
- Tìm cây theo tên cũng hoa thường như nhau; lời báo viết tên đúng như lúc ghi. Có thể chọn phân biệt hoa thường.
- Số ngày là số nguyên từ 1 đến 365, chỉ gõ chữ số. Có thể chọn giới hạn khác, hoặc cho nửa ngày.
- Không giới hạn số cây. Có thể chọn một số cây tối đa.
- Cây mới ghi chưa tưới lần nào, phải tưới ngay hôm đó, và nếu chưa báo thì mỗi ngày trễ thêm một ngày. Có thể chọn coi như vừa tưới hôm nay.
- Báo tưới xong luôn là hôm nay, một cây một lần gõ. Có thể chọn cho gõ thêm ngày, hoặc gõ nhiều cây một lần.
- Lần tới tính từ ngày tưới thật, không phải từ ngày đến hạn. Có thể chọn nhịp cố định theo ngày đến hạn.
- Tính theo ngày trên đồng hồ của máy, không theo giờ; "trễ N ngày" là số ngày từ ngày đến hạn đến hôm nay. Có thể chọn tính theo giờ.
- Cây đến hạn đúng hôm nay cũng có trong danh sách, sau các cây trễ. Có thể chọn chỉ nêu cây đã trễ.
- Hai cây trễ bằng nhau thì xếp theo tên từ A đến Z. Có thể chọn theo thứ tự đã ghi, hoặc cây có số ngày ngắn hơn trước.
- Cây chưa đến hạn không có trong danh sách hôm nay. Có thể chọn nêu thêm ngày tưới kế tiếp của chúng.
- Danh sách `hom-nay` có dòng đầu "Hôm nay (ngày) phải tưới N cây:", mỗi cây một dòng đánh số, có tên và "trễ N ngày (đến hạn ngày)" hoặc "đến hạn hôm nay". Có thể chọn dạng bảng hoặc dạng khác.
- Danh sách `tat-ca` xếp theo tên A đến Z, mỗi cây một dòng đánh số có tên, số ngày, ngày tưới gần nhất (hoặc "chưa tưới lần nào") và lần tới. Có thể chọn thứ tự khác, hoặc bớt hay thêm chỗ.
- Ngày viết kiểu ngày/tháng/năm, ví dụ 31/12/2026. Có thể chọn kiểu khác.
- Lời báo thường bằng tiếng Việt có dấu; lời báo sai bắt đầu bằng "Sai:" rồi dòng "Chưa đổi gì."; lời "không đổi gì" thì không có dòng "Sai:". Có thể chọn giọng khác, hoặc bỏ dòng cuối.
- Mọi lời báo sai kèm cách gõ đúng khi sai ở chỗ thiếu hay thứ tự, và nói sai ở chữ nào khi sai ở số ngày hay tên. Có thể chọn chỉ nói ngắn.
- Khi sai nhiều chỗ thì chỉ nói chỗ sai đầu tiên từ trái sang. Có thể chọn nói hết các chỗ sai.
- Sai cách gõ được báo trước khi đọc danh sách; danh sách hỏng chỉ được báo khi cách gõ đúng. Có thể chọn báo danh sách hỏng trước.
- Lời báo tên không có trong danh sách kèm tên các cây đã ghi, từ A đến Z, và không đoán cây gần giống. Có thể chọn không nêu tên nào, hoặc gợi ý cây gần giống.
- Chữ thừa sau câu lệnh không có tên (`hom-nay`, `tat-ca`, `lam-lai`) bị từ chối; với các câu lệnh có tên thì chữ đứng sau là một phần của tên. Có thể chọn bỏ qua chữ thừa.
- Báo tưới xong hai lần trong ngày không đổi gì và nói rõ. Có thể chọn ghi lại lần hai, hoặc coi là lỗi.
- `lui` chỉ lui một lần báo, không hỏi lại, và lần bị lui mất đi. Có thể chọn hỏi lại trước, hoặc cho lui nhiều lần.
- Sửa số ngày giữ ngày tưới gần nhất và tính lại lần tới. Có thể chọn tính lại từ hôm nay.
- Sửa hoặc đổi tên thành đúng giá trị đang có thì báo "Không đổi gì". Có thể chọn coi là lỗi.
- Bỏ cây: chương trình hỏi, chỉ chữ `co` (hoa hay thường) mới bỏ; mọi thứ khác, kể cả trống hoặc đóng lại, là giữ. Có thể chọn đòi gõ lại tên cây, hoặc nhận "y", "có".
- Câu hỏi khi bỏ cây nêu tên, số ngày và ngày tưới gần nhất. Có thể chọn chỉ nêu tên.
- Cây đã bỏ không lấy lại được. Có thể chọn giữ một thời gian để lấy lại.
- Khi ngày trên máy sớm hơn ngày tưới gần nhất thì cây đó không vào danh sách hôm nay, có dòng "Chú ý:" cuối câu trả lời (cả khi không có cây nào phải tưới), và `xong` bị từ chối; các câu lệnh khác chạy như thường. Có thể chọn vẫn tính như bình thường, hoặc dừng hẳn.
- Gõ chỉ `tuoi` thì cho danh sách câu lệnh và không coi là sai; gõ chữ không biết thì có lời "Sai:" rồi danh sách câu lệnh. Có thể chọn chỉ báo lỗi ngắn.
- Chưa ghi cây nào thì `hom-nay` và `tat-ca` trả lời "Chưa ghi cây nào" kèm cách ghi, khác với "không có cây nào phải tưới". Có thể chọn một lời chung.
- Không cất được thì báo lỗi, giữ nguyên danh sách, và các câu lệnh chỉ xem vẫn chạy. Có thể chọn thử lại, hoặc cất ở chỗ khác.
- Bị ngắt giữa chừng thì danh sách là bản trước hoặc bản sau, đầy đủ. Có thể chọn cho mất phần chưa xong.
- Danh sách hỏng thì các câu lệnh cần đọc nó dừng, nói chỗ cất, không ghi đè, không xóa; chỉ `lam-lai` sau khi người đó gõ `co` mới lập danh sách trống, và bản hỏng được giữ lại cạnh đó. Có thể chọn tự lập danh sách mới, hoặc cố đọc phần còn lại.
- Danh sách bị người đó tự xóa thì coi như lần dùng đầu, không cảnh báo. Có thể chọn giữ thêm một bản phụ để nhận ra.
- Danh sách cất trên máy của người đó ở một chỗ riêng của chương trình, người đó không phải chọn chỗ, nhưng lời báo hỏng cho biết chỗ. Có thể chọn cho người đó chọn chỗ, hoặc cho xuất ra bản sao.
- Lần đầu dùng, danh sách trống và được lập khi ghi cây đầu tiên. Có thể chọn đòi một bước cài đặt.
- Không có nhắc tự động, không ghi ngày đã qua, không tính giờ, không thời tiết, nước, đất, ảnh hay ghi chú (phần 3). Có thể chọn thêm bất kỳ điều nào.

## 5. Những điều chỉ người đó có thể cho phép

- Bỏ một cây (P14): cây đã bỏ không lấy lại được. Chỉ khi người đó tự gõ `co` thì cây mới bị bỏ.
- Lập danh sách trống mới khi danh sách bị hỏng (P20): chỉ khi người đó tự gõ `co`; bản hỏng vẫn được giữ lại.
