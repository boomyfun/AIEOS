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
