# Danh sách 13 điều phải quyết rõ trước khi xây chương trình tra sách trùng

Bản mô tả: "Xem mình đã có cuốn sách nào chưa, trước khi mua" (bản của vòng một, INT-027). Bản này không được sửa. Chỗ nào danh sách nói khác bản mô tả thì làm theo danh sách.

Người trả lời ở đây là agent quyết định, thay cho người nhờ. Agent cũng là Claude, như các AI viết và chấm bản mô tả, nên chưa có ai độc lập kiểm lại.

Các ví dụ dùng tệp `sach.txt` trong bản mô tả: dòng 1 "Dế Mèn Phiêu Lưu Ký", dòng 2 "Số đỏ", dòng 3 lại là "dế mèn phiêu lưu ký" ghi kiểu khác, dòng 4 trống, dòng 5 "Tắt đèn", dòng 6 "So do".

## 1. Gõ vài chữ thì tìm thế nào

- **Chỗ chưa ổn:** bản mô tả đòi các chữ gõ vào phải đứng liền nhau, đúng thứ tự. Gõ `dế ký` sẽ không thấy "Dế Mèn Phiêu Lưu Ký". Người nhờ chỉ nói "có những chữ ấy".
- **Cách xử lý:** cuốn nào có đủ các chữ đã gõ thì hiện ra, chữ nào đứng trước cũng được, cách nhau cũng được. Mỗi chữ gõ vào có thể chỉ là một phần của chữ trong tên. Ví dụ: `sach tim sach.txt ký dế` thấy dòng 1 và dòng 3. Cách này chỉ dùng khi tìm. Khi xét hai dòng có phải một cuốn hay không thì vẫn so cả tên.
- **Cách khác:** giữ nguyên như bản mô tả; hoặc tìm cụm liền nhau trước, không có thì mới nhắc là có cuốn chứa đủ các chữ.
- **Cái giá:** đôi khi hiện thêm vài cuốn không phải cuốn đang nghĩ tới, nhất là khi gõ chữ rất ngắn. Đổi lại, không bỏ sót cuốn nào mà cách cũ tìm ra.
- **Chỗ trong bản mô tả:** dòng 37, 51, 92, 93. **Phần bị ảnh hưởng:** phần tìm.

## 2. Tệp danh sách được tìm ở đâu

- **Chỗ chưa ổn:** bản mô tả không nói phải gõ lệnh ở đâu. Gõ ở nhầm thư mục thì máy báo không có tệp, dù tệp vẫn còn.
- **Cách xử lý:** chỉ tìm trong thư mục đang đứng khi gõ lệnh. Tệp ở chỗ khác thì gõ đủ cả chỗ của nó. Khi không thấy, lời nhắn ghi rõ chỗ đã tìm: `Không tìm thấy tệp: <chỗ đầy đủ đã tìm>.`
- **Cách khác:** tìm khắp máy; hoặc nhớ sẵn một chỗ cố định.
- **Cái giá:** người dùng phải biết tệp nằm ở đâu, và lời nhắn dài hơn. Tìm khắp máy thì chậm và có thể lấy nhầm tệp trùng tên.
- **Chỗ trong bản mô tả:** dòng 30, 57, 90. **Phần bị ảnh hưởng:** phần đọc tệp.

## 3. Tệp lưu kiểu chữ nào thì đọc được

- **Chỗ chưa ổn:** cùng là chữ Việt nhưng máy có nhiều cách lưu. Đọc sai cách thì chữ bị biến dạng, và máy có thể trả lời "chưa có" trong khi đã có.
- **Cách xử lý:** chỉ đọc hai kiểu lưu mà chương trình nhận ra chắc chắn (người xây cần biết tên: UTF-8, và UTF-16 có dấu hiệu ở đầu tệp). Gặp kiểu khác thì không đoán mà báo cách sửa: `Không đọc được chữ trong tệp: <tên đã gõ>. Hãy mở tệp bằng chương trình bạn vẫn dùng để ghi nó, lưu thành một tệp mới và chọn kiểu chữ có tên "UTF-8", rồi gõ lại với tệp mới.` Nếu tệp không mở được vì lý do khác thì vẫn là lời nhắn cũ.
- **Cách khác:** tự đoán kiểu lưu.
- **Cái giá:** người có tệp kiểu cũ phải lưu lại một lần. Nếu chữ đã hỏng sẵn trong tệp thì không chương trình nào biết được.
- **Chỗ trong bản mô tả:** dòng 57, 108, 109. **Phần bị ảnh hưởng:** phần đọc tệp.

## 4. Gõ thiếu dấu khi tìm

- **Chỗ chưa ổn:** gõ `do` thì không thấy "Số đỏ", và máy không nhắc gì. Người gõ nhanh không dấu có thể tưởng mình chưa có rồi mua lại.
- **Cách xử lý:** chữ thiếu dấu vẫn là chữ khác, đúng lời người nhờ. Nhưng nếu có cuốn chỉ khác ở dấu thì hiện riêng ở dưới, sau dòng `Chỉ khác ở dấu:`. Ví dụ: `sach tim sach.txt so do` thấy `dòng 6: So do`, rồi `Chỉ khác ở dấu:`, rồi `dòng 2: Số đỏ`. Phần hiện riêng này chỉ tính khi trọn cả chữ giống nhau, để không hiện quá nhiều.
- **Cách khác:** chỉ thêm một câu nhắc gõ đủ dấu.
- **Cái giá:** kết quả có thể dài thêm vài dòng. Nếu gõ thiếu dấu mà lại chỉ gõ một phần của chữ thì không được nhắc.
- **Chỗ trong bản mô tả:** dòng 39, 41. **Phần bị ảnh hưởng:** phần tìm.

## 5. Các dấu lạ trong chữ cần tìm (có thể làm mất danh sách)

- **Chỗ chưa ổn:** cửa sổ gõ lệnh tự hiểu một số dấu theo cách riêng, trước khi chương trình kịp chạy. Nặng nhất là dấu `>`: gõ `sach tim sach.txt So > sach.txt` thì danh sách sách bị ghi đè. Dấu nháy, `&`, `#`, `$`, `@`, `;` và dấu ngoặc có thể cắt mất chữ hoặc làm lệnh báo lỗi.
- **Cách xử lý:** khi tìm, chỉ cần gõ chữ và số, bỏ hết các dấu khác. Muốn tìm "Tom & Jerry" thì gõ `Tom Jerry`. Muốn tìm tên có dấu nháy cũng vậy. Nếu vẫn gõ dấu và dấu đó tới được chương trình thì nó được coi như dấu cách. Gõ toàn dấu thì thấy lời `Bạn chưa gõ chữ nào để tìm.` Bản hướng dẫn trên màn hình nói rõ điều này và cảnh báo về dấu `>`. Trước lần dùng đầu, người dùng được nhắc giữ một bản sao của danh sách.
- **Điều không chương trình nào ngăn được:** nếu gõ `>` rồi tên tệp danh sách, cửa sổ xoá nội dung cũ trước khi chương trình chạy. Lời hứa "không sửa gì" là lời hứa của chương trình, không phải của cửa sổ gõ lệnh.
- **Cách khác:** bắt đặt chữ cần tìm giữa hai dấu nháy kép (không dùng được khi chính tên sách có dấu nháy kép); hoặc để chương trình hỏi chữ cần tìm sau khi đã chạy (an toàn hơn, nhưng thành hai bước).
- **Cái giá:** không tìm riêng được một dấu, ví dụ gõ "C++" thì thấy mọi cuốn có chữ "c". Tên ghi "O'Neil" thì phải gõ `O Neil` hoặc `Neil`, gõ liền `ONeil` sẽ không thấy.
- **Chỗ trong bản mô tả:** dòng 59 đến 66, 68, 92. **Phần bị ảnh hưởng:** phần tìm, phần hướng dẫn, và lúc giao cho người dùng.

## 6. Lời nhắn khi không tìm thấy

- **Chỗ chưa ổn:** câu "Chưa có cuốn nào có những chữ đó" nói quá điều đã kiểm.
- **Cách xử lý:** lời nhắn ghi lại đúng tệp và những chữ đã tìm: `Trong sach.txt chưa có cuốn nào có đủ những chữ: Harry Potter.` Nếu cửa sổ làm rơi mất chữ, người dùng nhìn là biết.
- **Cách khác:** giữ một câu ngắn cố định.
- **Cái giá:** câu dài hơn.
- **Chỗ trong bản mô tả:** dòng 41, 55. **Phần bị ảnh hưởng:** phần tìm.

## 7. Quên gõ tên tệp

- **Chỗ chưa ổn:** gõ `sach tim mèn` là quên tên tệp, nhưng bản mô tả cho ba câu trả lời khác nhau.
- **Cách xử lý:** chữ đầu tiên sau `tim` luôn được coi là tên tệp. Người dùng thấy máy không tìm ra tệp tên "mèn", và dòng dưới nhắc: `Gõ sach để xem cách dùng.` Nếu sau `tim` không có gì thì hiện bản hướng dẫn.
- **Cách khác:** đoán rằng "mèn" là chữ cần tìm rồi hỏi tên tệp.
- **Cái giá:** ai chỉ gõ sai tên tệp cũng thấy thêm một dòng nhắc.
- **Chỗ trong bản mô tả:** dòng 43, 57, 59. **Phần bị ảnh hưởng:** phần hướng dẫn và lời nhắn.

## 8. Đặt chương trình lên máy

- **Chỗ chưa ổn:** bản mô tả quên một điều chỉ người nhờ mới cho phép được.
- **Cách xử lý:** ghi thêm: đặt chương trình lên máy, cho nó chạy ở đó và gỡ nó đi đều chỉ người nhờ mới cho phép được. Chưa ai cho phép việc này. Trước lúc đó phải hỏi họ.
- **Cách khác:** coi việc nhờ làm là đã cho phép.
- **Cái giá:** thêm một câu hỏi trước lần dùng đầu. Cách khác thì bớt câu hỏi, nhưng là tự nhận một sự cho phép chưa ai đưa.
- **Chỗ trong bản mô tả:** dòng 118. **Phần bị ảnh hưởng:** lúc giao cho người dùng.

## 9. Gõ hai tên tệp

- **Chỗ chưa ổn:** gõ `sach tim a.txt b.txt mèn` thì tên thứ hai bị coi là chữ cần tìm, và câu "chưa có" trông như thật.
- **Cách xử lý:** mỗi lần chỉ xem một tệp, là tệp đứng đầu. Lời nhắn khi không thấy ghi rõ đã xem tệp nào và tìm những chữ nào, ở đây là `Trong a.txt chưa có cuốn nào có đủ những chữ: b txt mèn.` Với `dem` và `trung`, gõ thừa tên thứ hai thì hiện bản hướng dẫn.
- **Cách khác:** xem lần lượt nhiều tệp.
- **Cái giá:** người dùng phải đọc lời nhắn mới biết mình gõ nhầm. Người nhờ chỉ nói có một tệp, nên xem nhiều tệp là làm thừa.
- **Chỗ trong bản mô tả:** dòng 59, 82, 92. **Phần bị ảnh hưởng:** phần tìm và phần hướng dẫn.

## 10. Gõ gần đúng tên

- **Chỗ chưa ổn:** bản mô tả nói không đoán tên gần giống, nhưng không cho thấy khi đó người dùng thấy gì.
- **Cách xử lý:** sai chữ cái thì không tìm ra và không gợi ý. Ví dụ: `sach tim sach.txt tắc đèn` thì thấy `Trong sach.txt chưa có cuốn nào có đủ những chữ: tắc đèn.` Khác mỗi dấu thì theo điều 4.
- **Cách khác:** gợi ý "có phải bạn muốn tìm Tắt đèn".
- **Cái giá:** gõ sai chính tả thì có thể tưởng là chưa có. Gợi ý thì giúp được, nhưng là đoán, và có thể đoán sai.
- **Chỗ trong bản mô tả:** dòng 79. **Phần bị ảnh hưởng:** phần tìm.

## 11. Dấu câu và hai cách đặt dấu

- **Chỗ chưa ổn:** bản mô tả không nói "Sapiens: Lược sử" và "Sapiens - Lược sử" có phải một cuốn không, cũng không nói gì về "hòa" và "hoà".
- **Cách xử lý:** "hòa" và "hoà" (cũng như "khỏe" và "khoẻ", "thúy" và "thuý") là một chữ, cả khi tìm lẫn khi xét trùng. Còn dấu câu khác nhau thì khi xét trùng vẫn là hai tên, vì người nhờ chỉ bỏ qua chữ hoa, chữ thường và dấu cách. Khi tìm thì dấu câu không cản, vì chỉ gõ chữ và số.
- **Cách khác:** bỏ qua cả dấu câu khi xét trùng.
- **Cái giá:** hai dòng chỉ khác dấu câu sẽ không được báo là ghi trùng. Bỏ qua dấu câu thì "C" và "C++" lại bị coi là một cuốn.
- **Chỗ trong bản mô tả:** dòng 51, 78, 79, 95. **Phần bị ảnh hưởng:** phần tìm và phần xét trùng.

## 12. Hai dấu < và > trong bản hướng dẫn (có thể ghi đè một tệp)

- **Chỗ chưa ổn:** bản hướng dẫn viết `<tệp>` mà không nói là không được gõ hai dấu đó. Gõ vào thì lệnh hỏng, hoặc một tệp khác bị tạo ra hay bị ghi đè.
- **Cách xử lý:** bỏ hẳn hai dấu này. Chỗ cần điền viết bằng CHỮ HOA và có một ví dụ gõ thật. Bản hướng dẫn mới ở cuối danh sách.
- **Cách khác:** giữ hai dấu và thêm một câu dặn.
- **Cái giá:** bản hướng dẫn dài thêm vài dòng.
- **Chỗ trong bản mô tả:** dòng 61 đến 64, 88. **Phần bị ảnh hưởng:** phần hướng dẫn.

## 13. Vừa gõ thừa vừa không có tệp

- **Chỗ chưa ổn:** gõ `sach dem khongco.txt thừa` thì hai chỗ trong bản mô tả cho hai câu trả lời khác nhau.
- **Cách xử lý:** xét theo một thứ tự: lệnh gõ sai cách thì hiện bản hướng dẫn; gõ đúng cách mà không đọc được tệp thì báo về tệp; đọc được tệp mà chưa gõ chữ cần tìm thì báo chưa gõ chữ.
- **Cách khác:** báo về tệp trước.
- **Cái giá:** sửa xong cách gõ rồi mới biết tệp cũng không có.
- **Chỗ trong bản mô tả:** dòng 43, 57, 59. **Phần bị ảnh hưởng:** phần hướng dẫn và lời nhắn.

## Bản hướng dẫn mới trên màn hình

```
Cách dùng:
  sach tim TÊN-TỆP CHỮ-CẦN-TÌM
  sach dem TÊN-TỆP
  sach trung TÊN-TỆP
Ví dụ: sach tim sach.txt dế mèn
Khi tìm, chỉ gõ chữ và số, bỏ hết các dấu khác.
Đừng gõ dấu > trong lệnh: nó có thể xoá mất danh sách của bạn.
Tên tệp có dấu cách thì đặt giữa hai dấu nháy kép.
```

## Những điểm nhỏ người chấm còn nêu

Các điểm này không làm người dùng bị thiệt. Chỉ hai điểm đầu cần câu trả lời.

- Cửa sổ gõ lệnh có thể tự nhớ những gì đã gõ. **Trả lời:** đó không phải việc của chương trình; chương trình không ghi lại gì.
- Bản mô tả dùng từ "dấu tab". **Trả lời:** đó là khoảng trống do phím Tab tạo ra, được coi như dấu cách.
- Vài điều không có ví dụ: tệp trống, tệp không đọc được, dừng giữa chừng, chữ cái khác nhau.
- Một điều gộp nhiều ý (cách đếm), và một câu viết chưa xuôi ở phần tên ghi trùng.
- Vài điều chỉ nằm ở phần "không làm": không tìm theo tác giả, không khuyên mua hay không, không giới hạn độ dài của tệp.
- Ba lựa chọn không ghi cách khác: số dòng tính từ 1, tên ghi ba lần trở lên vẫn là một dòng, chỉ dùng trên máy của người nhờ.
- Dạng câu "Có 5 cuốn." và dạng dòng của phần tên ghi trùng chưa được ghi là lựa chọn. Cũng chưa ghi rằng khi không gõ chữ nào thì có thể đã chọn hiện cả danh sách.
- Một người chấm nói tên lệnh `sach` chưa được ghi là lựa chọn. Bản mô tả có ghi "hoặc đặt tên khác".
- Danh sách 27 lựa chọn là dài so với một ý nhỏ.
