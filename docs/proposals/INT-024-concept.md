---
id: REQ-024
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

Người đó dùng ba câu lệnh ngắn: `mượn`, `trả` và `chưa về`. Mỗi câu lệnh gõ trên một dòng. Mọi ví dụ dưới đây cho biết người đó gõ gì và thấy gì ngay sau đó. Mọi thông báo hiện ra từng dòng, và mỗi thông báo cho biết việc đã được làm hay chưa.

**P1. Ghi một lần cho mượn.** Câu `mượn` có ba phần cách nhau bằng dấu chấm phẩy: tên sách, người mượn, ngày mượn viết dạng ngày/tháng/năm.
Ví dụ: gõ `mượn Dế Mèn phiêu lưu ký; bác Hai; 12/03/2026` thì thấy: `Đã ghi: Dế Mèn phiêu lưu ký — bác Hai mượn ngày 12/03/2026.`

**P2. Thiếu phần nào thì nhắc phần đó, và chưa ghi gì.** Thiếu tên sách, người mượn hoặc ngày mượn, một phần hay nhiều phần, đều được nhắc, mỗi phần thiếu được kể tên, theo thứ tự tên sách, người mượn, ngày mượn. Một phần chỉ có khoảng trống cũng tính là thiếu.
Ví dụ: gõ `mượn Dế Mèn phiêu lưu ký; bác Hai` thì thấy: `Thiếu: ngày mượn.` rồi dòng `Chưa ghi gì.` Gõ `mượn Dế Mèn phiêu lưu ký` thì thấy: `Thiếu: người mượn, ngày mượn.` rồi `Chưa ghi gì.` Gõ chỉ `mượn` thì thấy: `Thiếu: tên sách, người mượn, ngày mượn.` rồi `Chưa ghi gì.`

**P3. Phần ghi sai thì báo là sai, và chưa ghi gì.** Sai gồm: ngày không có thật, ngày chưa tới (sau hôm nay theo đồng hồ của máy), ngày không viết đúng dạng ngày/tháng/năm, và câu `mượn` có nhiều hơn ba phần. Ngày của hôm nay thì đúng.
Ví dụ: gõ `mượn Tắt đèn; cô Lan; 31/02/2026` thì thấy: `Ngày 31/02/2026 không có thật.` rồi `Chưa ghi gì.` Gõ `mượn Tắt đèn; cô Lan; hôm qua` thì thấy: `Ngày phải viết dạng ngày/tháng/năm, ví dụ 12/03/2026.` rồi `Chưa ghi gì.` Gõ một ngày sau hôm nay, như `05/01/2030`, thì thấy: `Ngày 05/01/2030 chưa tới.` rồi `Chưa ghi gì.` Gõ `mượn Tắt đèn; cô Lan; cô Mai; 12/03/2026` thì thấy: `Có nhiều hơn ba phần.` rồi `Chưa ghi gì.`

**P4. Một câu vừa thiếu vừa sai thì báo cả hai.** Các chỗ thiếu được báo trước, các chỗ sai báo sau, mỗi điều một dòng, rồi mới tới dòng `Chưa ghi gì.`
Ví dụ: gõ `mượn ; cô Lan; 31/02/2026` thì thấy ba dòng: `Thiếu: tên sách.` rồi `Ngày 31/02/2026 không có thật.` rồi `Chưa ghi gì.`

**P5. Cuốn đang cho mượn mà chưa về thì không ghi cho mượn lần nữa.**
Ví dụ: bác Hai đang giữ Dế Mèn phiêu lưu ký. Gõ `mượn Dế Mèn phiêu lưu ký; cô Lan; 20/04/2026` thì thấy: `Dế Mèn phiêu lưu ký đang do bác Hai giữ từ 12/03/2026.` rồi `Chưa ghi gì.`

**P6. Báo đã trả.** Câu `trả` chỉ cần tên sách.
Ví dụ: gõ `trả Dế Mèn phiêu lưu ký` thì thấy: `Đã ghi trả: Dế Mèn phiêu lưu ký (bác Hai).` Sau đó cuốn này không còn trong danh sách chưa về.

**P7. Cuốn đã trả thì cho mượn lại được ngay, và lần trả sau chỉ nói tới lần mượn mới.**
Ví dụ: sau khi bác Hai trả, gõ `mượn Dế Mèn phiêu lưu ký; cô Lan; 20/04/2026` thì thấy: `Đã ghi: Dế Mèn phiêu lưu ký — cô Lan mượn ngày 20/04/2026.` Gõ `trả Dế Mèn phiêu lưu ký` thì thấy: `Đã ghi trả: Dế Mèn phiêu lưu ký (cô Lan).`

**P8. Báo trả mà sai thì báo là sai, và chưa ghi gì.** Sai gồm: không nêu tên sách, câu `trả` có thêm phần sau tên sách (sau dấu chấm phẩy), hoặc cuốn đó không đang cho mượn (chưa từng ghi, hoặc đã trả rồi).
Ví dụ: gõ `trả` thì thấy: `Thiếu: tên sách.` rồi `Chưa ghi gì.` Gõ `trả Truyện Kiều` khi cuốn đó không đang cho mượn thì thấy: `Không có cuốn Truyện Kiều đang cho mượn.` rồi `Chưa ghi gì.` Gõ `trả Tắt đèn; cô Lan` thì thấy: `Câu trả chỉ có một phần: tên sách.` rồi `Chưa ghi gì.`

**P9. Hỏi những cuốn chưa về.** Danh sách xếp theo ngày mượn, cuốn mượn lâu nhất ở đầu. Hai cuốn cùng ngày thì cuốn ghi trước đứng trước. Dòng đầu cho biết số cuốn. Mỗi dòng sau có số thứ tự, tên sách, người mượn, ngày mượn.
Ví dụ: gõ `chưa về` thì thấy:
`Chưa về (2 cuốn):`
`1. Dế Mèn phiêu lưu ký — bác Hai — 12/03/2026`
`2. Tắt đèn — cô Lan — 20/04/2026`

**P10. Danh sách luôn hiện đủ mọi cuốn chưa về.** Không bao giờ bỏ bớt, không chia trang, dù có rất nhiều cuốn.
Ví dụ: sau khi ghi cho mượn năm mươi cuốn, gõ `chưa về` thì thấy dòng đầu `Chưa về (50 cuốn):` và đủ năm mươi dòng đánh số từ 1 đến 50.

**P11. Hỏi mà không có cuốn nào chưa về thì được báo là không có.** Khi sổ có nhưng mọi cuốn đã trả, thấy: `Không có cuốn nào chưa về.` Khi chưa có sổ nào (chưa từng ghi gì, hoặc sổ đã biến mất), thấy một lời khác để người đó nhận ra: `Chưa có sổ ghi. Không có cuốn nào chưa về.`
Ví dụ: ngay lần đầu dùng, gõ `chưa về` thì thấy: `Chưa có sổ ghi. Không có cuốn nào chưa về.` Sau khi đã ghi và trả hết, gõ `chưa về` thì thấy: `Không có cuốn nào chưa về.`

**P12. Lần ghi đầu tiên lập sổ và cho người đó biết.** Nhờ vậy, nếu sau này sổ biến mất rồi lại có lời `Chưa có sổ ghi.`, người đó biết sổ cũ không còn.
Ví dụ: lần đầu gõ `mượn Tắt đèn; cô Lan; 20/04/2026` thì thấy hai dòng: `Đã lập sổ ghi mới.` rồi `Đã ghi: Tắt đèn — cô Lan mượn ngày 20/04/2026.` Những lần sau chỉ thấy dòng `Đã ghi:`.

**P13. Những gì đã ghi thì còn mãi.** Một dòng đã được báo `Đã ghi` hay `Đã ghi trả` thì không mất, kể cả khi máy tắt đột ngột ngay sau đó. Người đó tắt máy, bật lại hôm sau, hỏi `chưa về` thì thấy đúng danh sách như trước khi tắt.
Ví dụ: ghi cho mượn Tắt đèn, tắt máy bằng cách rút điện, bật lại, gõ `chưa về` thì vẫn thấy Tắt đèn trong danh sách.

**P14. Không ghi được thì báo, và chưa ghi gì.** Việc này xảy ra khi máy hết chỗ hoặc không cho ghi. Câu đó không để lại nửa chừng nào: hoặc ghi trọn, hoặc không ghi.
Ví dụ: máy hết chỗ, gõ `mượn Tắt đèn; cô Lan; 20/04/2026` thì thấy: `Không ghi được vào sổ.` rồi `Chưa ghi gì.` Sau khi có chỗ lại, gõ `chưa về` thì Tắt đèn không có trong danh sách.

**P15. Sổ hỏng hoặc không đọc được thì báo, và không đổi gì.** Cả ba câu `mượn`, `trả` và `chưa về` đều báo như vậy, và sổ cũ nằm nguyên.
Ví dụ: sổ bị hỏng, gõ `chưa về` thì thấy: `Không đọc được sổ ghi.` rồi `Sổ không đổi.` Gõ `mượn Tắt đèn; cô Lan; 20/04/2026` cũng thấy đúng hai dòng ấy, và không có sổ trống nào thay vào chỗ sổ cũ.

**P16. Tên sách hoa thường hay thừa khoảng trống thì vẫn là một cuốn.** Còn khác dấu tiếng Việt thì là cuốn khác. Điều này đúng ở mọi câu, nên cuốn đang cho mượn dưới tên viết hoa khác vẫn bị chặn ghi mượn thêm, và vẫn trả được. Tên hiện ra trong các thông báo và danh sách là tên như lúc ghi cho mượn.
Ví dụ: Tắt đèn đang cho cô Lan mượn. Gõ `trả  tắt  ĐÈN` thì thấy: `Đã ghi trả: Tắt đèn (cô Lan).` Còn gõ `trả Tat den` thì thấy: `Không có cuốn Tat den đang cho mượn.` rồi `Chưa ghi gì.`

**P17. Tên sách và tên người dài bao nhiêu cũng được ghi.** Không có giới hạn độ dài.
Ví dụ: gõ `mượn` với tên sách dài hai trăm chữ thì thấy `Đã ghi:` và tên đó đủ cả hai trăm chữ.

**P18. Không bao giờ tự điền hay tự sửa thay người đó.** Khi thiếu hoặc sai, không có gì được ghi, kể cả ghi một phần, ghi theo đoán, hoặc đổi ngày thành hôm nay.
Ví dụ: gõ `mượn Tắt đèn; cô Lan` rồi gõ `chưa về` thì Tắt đèn không có trong danh sách.

**P19. Câu không hiểu thì được chỉ lại cách dùng, và sổ không đổi.** Câu không hiểu gồm: câu để trống, câu mở đầu bằng chữ khác với ba câu lệnh. Chữ hoa chữ thường ở câu lệnh không quan trọng (`Trả` cũng là `trả`).
Ví dụ: gõ một câu trống, hoặc gõ `xin chào`, thì thấy:
`Không hiểu. Sổ không đổi. Có ba câu:`
`mượn <tên sách>; <người mượn>; <ngày/tháng/năm>`
`trả <tên sách>`
`chưa về`

**P20. Câu `chưa về` mà có thêm chữ phía sau thì báo là sai.**
Ví dụ: gõ `chưa về hôm nay` thì thấy: `Câu chưa về đứng một mình, không có gì theo sau.` rồi `Sổ không đổi.`

**P21. Mọi thứ nằm trên máy của người đó, không cần mạng, không gì được gửi đi.** Không điều nào ở trên cần mạng, và không có gì được gửi ra ngoài máy.
Ví dụ: người đó ngắt mạng rồi gõ `mượn`, `trả` và `chưa về`; cả ba vẫn làm đúng như ở trên. Người đó cũng có thể xem trong chỗ sổ được giữ (xem phần đã chọn) và thấy mọi thứ chỉ nằm trong một tệp trên máy mình, không có nơi nào khác.

# Việc này không làm

- Không sửa và không xóa một dòng đã ghi. Ghi nhầm thì chưa có cách sửa trong việc này.
- Không nhắc người mượn trả sách, không gửi tin cho ai.
- Không dùng trên máy khác, không dùng chung giữa nhiều người, không giữ cho hai máy cùng một sổ.
- Không có sổ các cuốn sách còn ở nhà, không cho biết cuốn nào đang ở nhà.
- Không ghi ngày trả, không tính ngày quá hạn, không phạt.
- Không cho xem lại những cuốn đã trả bằng câu lệnh nào.
- Không sao chép sổ sang nơi khác.
- Không nhận câu lệnh nào khác ngoài ba câu trên.

# Những điều đã chọn thay cho người đó

Mỗi dòng dưới đây là một điều người đó không nói mà việc này đã quyết. Sau dấu chấm phẩy là điều có thể chọn khác.

- C1. Ba câu lệnh tên `mượn`, `trả`, `chưa về`; có thể đặt tên khác, hoặc dùng một câu duy nhất rồi hỏi từng phần.
- C2. Mỗi câu lệnh gõ trên một dòng, chữ đầu là tên câu lệnh, phần còn lại theo sau; có thể hỏi từng phần một.
- C3. Chữ hoa chữ thường ở tên câu lệnh không quan trọng; có thể bắt gõ đúng chữ thường.
- C4. Câu `mượn` đặt ba phần theo thứ tự tên sách, người mượn, ngày; có thể chọn thứ tự khác.
- C5. Các phần cách nhau bằng dấu chấm phẩy, nên tên sách và tên người không chứa được dấu chấm phẩy; có thể dùng dấu khác hoặc cho đặt trong ngoặc kép.
- C6. Ngày viết dạng ngày/tháng/năm, ngày và tháng một hoặc hai chữ số, năm bốn chữ số; có thể dùng dạng năm-tháng-ngày, hoặc chữ như "hôm qua".
- C7. Ngày mượn bắt buộc phải có, không tự lấy hôm nay thay vào, vì người đó dặn đừng tự điền; có thể lấy hôm nay khi bỏ trống.
- C8. Ngày chưa tới (sau hôm nay theo đồng hồ của máy) bị từ chối, ngày hôm nay được nhận; có thể nhận cả ngày chưa tới.
- C9. Ngày không có thật (như 31/02) bị từ chối; có thể đoán lại thành ngày cuối tháng.
- C10. Ngày trong quá khứ xa vẫn được nhận, miễn năm có bốn chữ số; có thể đặt năm nhỏ nhất.
- C11. Một phần chỉ có khoảng trống tính là thiếu; có thể tính là một tên rỗng hợp lệ.
- C12. Khi thiếu hoặc sai nhiều chỗ, báo hết trong một lần, mỗi điều một dòng, chỗ thiếu trước chỗ sai sau, chỗ thiếu theo thứ tự tên sách, người mượn, ngày; có thể báo từng chỗ một.
- C13. Khi thiếu hoặc sai, không ghi gì, kể cả phần đã có; có thể ghi phần đã có rồi hỏi tiếp.
- C14. Câu `mượn` có nhiều hơn ba phần thì từ chối cả câu; có thể gộp phần thừa vào tên sách.
- C15. Câu `trả` chỉ cần tên sách, không cần tên người; có thể đòi cả hai.
- C16. Câu `trả` có thêm phần sau tên sách thì từ chối cả câu; có thể bỏ qua phần thêm.
- C17. Câu `chưa về` có thêm chữ phía sau thì từ chối; có thể bỏ qua chữ thêm.
- C18. Hoa thường và khoảng trống thừa không làm thành hai cuốn khác nhau, còn dấu tiếng Việt thì có ("Tắt đèn" và "Tat den" là hai cuốn); có thể coi chữ không dấu như chữ có dấu.
- C19. Tên sách và tên người ghi đúng như đã gõ trong câu `mượn`, bỏ khoảng trống ở đầu và cuối; các thông báo sau đó hiện tên theo lần ghi mượn đó, còn khi báo một cuốn không tìm thấy thì hiện tên như vừa gõ; có thể hiện tên theo lần gõ mới nhất.
- C20. Tên người mượn không có danh sách riêng: "bác Hai" và "Bác Hai" chỉ là hai dòng chữ, không ghép làm một người; có thể ghép theo hoa thường.
- C21. Tên sách và tên người không bị giới hạn độ dài; có thể đặt giới hạn.
- C22. Mỗi tên sách chỉ có một cuốn đang cho mượn tại một lúc; có thể cho nhiều cuốn cùng tên.
- C23. Cuốn đang cho mượn thì không ghi cho mượn tiếp, và thông báo cho biết ai đang giữ và từ ngày nào; có thể cho ghi đè lần cũ.
- C24. Câu `trả` không ghi ngày trả; có thể ghi ngày hôm nay hoặc hỏi người đó.
- C25. Đã trả thì cuốn đó cho mượn lại ngay được; những lần mượn cũ vẫn nằm lại trong sổ nhưng không hiện ở đâu; có thể xóa lần cũ khi đã trả.
- C26. Câu trả lời cho `trả` hiện cả tên người mượn lần đó, dạng `Đã ghi trả: <tên sách> (<người mượn>).`; có thể chỉ hiện tên sách.
- C27. Danh sách chưa về xếp theo ngày mượn, cũ nhất đứng đầu; cùng ngày thì cuốn ghi trước đứng trước; có thể xếp theo tên.
- C28. Mỗi dòng của danh sách có số thứ tự, tên sách, người mượn, ngày mượn, cách nhau bằng dấu gạch dài; dòng đầu ghi số cuốn; có thể thêm số ngày đã mượn.
- C29. Danh sách hiện đủ mọi cuốn chưa về trong một lần, không chia trang, không giới hạn; có thể chia trang hoặc chỉ hiện một số cuốn.
- C30. Khi sổ có mà mọi cuốn đã trả, báo `Không có cuốn nào chưa về.`; khi chưa có sổ, báo `Chưa có sổ ghi. Không có cuốn nào chưa về.`; có thể dùng một lời chung cho cả hai.
- C31. Lần ghi đầu tiên tự lập sổ và báo `Đã lập sổ ghi mới.` ngay trước dòng `Đã ghi:`; có thể lập sổ mà không báo, hoặc bắt người đó tự lập.
- C32. Sổ là một tệp nằm trong thư mục riêng của người đó trên máy, cùng một chỗ dù người đó gõ câu lệnh từ đâu, và người đó mở xem được; có thể để ở thư mục đang đứng, hoặc để nơi người đó chọn.
- C33. Việc này chỉ có ba câu lệnh; ví dụ, gõ không có chữ nào hay gõ chữ lạ đều bị coi là không hiểu (C37); có thể có câu hướng dẫn riêng.
- C34. Dòng nào đã được báo `Đã ghi` hay `Đã ghi trả` thì giữ được kể cả khi máy tắt đột ngột; có thể chấp nhận mất dòng cuối.
- C35. Khi không ghi được (máy hết chỗ, không cho ghi), báo `Không ghi được vào sổ.` và `Chưa ghi gì.`, không nói rõ lý do; có thể nói rõ lý do.
- C36. Khi sổ hỏng, không thay bằng sổ trống, và cả ba câu đều báo `Không đọc được sổ ghi.` rồi `Sổ không đổi.`; có thể tự lập sổ mới.
- C37. Câu để trống hoặc câu không hiểu thì hiện cách dùng của cả ba câu, theo đúng lời ở ví dụ P19, và không đổi sổ; có thể chỉ báo là không hiểu.
- C38. Các thông báo có đúng lời như trong các ví dụ, kể cả `Đã ghi:`, `Đã ghi trả:`, `Thiếu:`, `Chưa ghi gì.`, `Sổ không đổi.`, `Không hiểu.`, `Không đọc được sổ ghi.`, `Không ghi được vào sổ.`; có thể dùng lời khác, hoặc bằng tiếng khác.
- C39. Mỗi thông báo nói rõ cả điều gặp phải lẫn việc đã làm hay chưa làm: dòng `Chưa ghi gì.` cho câu ghi, dòng `Sổ không đổi.` cho câu hỏi và câu không hiểu; có thể bỏ dòng cuối.
- C40. Thông báo về ngày sai viết đúng lời của từng loại sai: ngày không có thật, ngày chưa tới, ngày sai dạng (có kèm ngày mẫu `12/03/2026`), nhiều hơn ba phần; có thể dùng một lời chung.
- C41. Thông báo "cuốn đang cho mượn" nói rõ ai giữ và từ ngày nào, theo mẫu ở P5; có thể chỉ báo là đang cho mượn.
- C42. Lời của mọi thông báo bằng tiếng Việt, ngày viết kiểu ngày/tháng/năm; có thể dùng ngôn ngữ khác.
- C43. Việc này không cho sửa hay xóa dòng ghi nhầm; có thể thêm câu sửa hoặc xóa.
- C44. Việc này không nhắc người mượn và không gửi tin; có thể nhắc khi quá hạn.
- C45. Việc này chỉ dùng trên một máy, một người; có thể dùng nhiều máy hoặc nhiều người.
- C46. Việc này không có sổ các cuốn sách còn ở nhà; có thể có.
- C47. Việc này không ghi ngày trả, không tính quá hạn, không phạt; có thể tính.
- C48. Việc này không cho xem lại cuốn đã trả; có thể có thêm câu để xem.
- C49. Việc này không sao chép sổ sang nơi khác; có thể có.
- C50. Việc này không nhận câu lệnh nào ngoài `mượn`, `trả`, `chưa về`; có thể thêm câu khác.
- C51. Các ví dụ dùng tên sách, tên người và ngày bịa ra để minh họa; đó không phải điều đã chọn, nhưng dạng của chúng (ví dụ "bác Hai", "cô Lan" là tên người ghi như một lời) thì đã nêu ở trên.
