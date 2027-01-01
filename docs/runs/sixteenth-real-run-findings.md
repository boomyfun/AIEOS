# What was found in the text that the sixteenth real run mends, and where that text may be changed

- **The text is not accepted.** Three reviews read it in the fourteenth real run. None found that it misreads the person or calls itself approved. Nine faults that matter are left in it.
- It stands at `docs/proposals/INT-029-concept.md`, the place of the one file of the task, since before the task's contract was written: the text of the session of TASK-393, not one letter changed, still with that session's number in line 2. Its SHA-256 is d815a42f3d0ad3625becd7df88dccee281eb73273d76c623f5a95b75f824d1cc.
- It is a trial. It is no agreed concept, nobody has approved it, and what it describes is not built.
- The person in it and the person's words are made up by the AI model that does the self-build. They are no words of the owner of AIEOS.
- This file has no authority over the task: the task's contract has.

This file has three parts: the faults that have to be mended; the places that may be changed; every finding in the readers' own words.

**How lines are counted.** Every line number in this file is a line of that text as it was before any change, with the first line, ---, as line 1. The tool Read shows the same numbers as long as no line was added or left out above. After that, find a place by its words: part 2 gives each line that may be changed in full.

## 1. The faults that have to be mended

The decision agent made this list from the findings. What the readers said stands in part 3 under the names given here. The first words only name a fault; the findings say what it is.

| | The fault | Lines | Findings that name it | Findings near it: another gap at the same place, small |
|---|---|---|---|---|
| F1 | where the file is looked for | 30, 57, 90 | haiku-7, decider1-1, decider2-1 | |
| F2 | which ways of saving letters can be read | 57, 108, 109 | haiku-8, decider1-2, decider2-2 | |
| F3 | accents count in the words that are searched, without a hint and without a line in part 4 | 39, 79 | decider1-11, decider2-7 | haiku-6 |
| F4 | special signs in the words that are searched | 92 | decider1-6, decider2-5 | |
| F5 | the message for no match says more than was checked | 41, 37, 92 | decider1-15 | decider1-3 |
| F6 | a forgotten file name gets three different answers | 43, 57, 59 | decider1-17, decider2-3 (its first half) | decider1-7, decider1-9, decider2-3 (its second half) |
| F7 | part 5 leaves out a thing that only the person can allow | 118 | decider1-18 | |
| F8 | two file names in one search | 82 | haiku-3 | decider1-13, decider2-9 (what they say of line 82) |
| F9 | "no guessing of near names" has no point that shows it | 79 | haiku-2 | decider1-8, decider1-13, decider2-6 (what they say of line 79) |

**Beside F4, one thing more. It comes from the decision agent and not from a reader.** The sign > in the words that are searched can do harm before the program sees anything. This was tried with a made-up list and a stand-in program, in the two usual command windows of the person's kind of machine:
- `sach tim sach.txt 1 > 0` shows nothing and makes a new file with the name 0;
- `sach tim sach.txt So > sach.txt` shows nothing and **overwrites the person's list of books**;
- `sach tim sach.txt Tom & Jerry` is cut at the sign & in one window and refused as a whole in the other;
- a quotation mark that is opened and not closed gives an error in one of the two windows and is searched in the other;
- with quotation marks around the words that are searched, > and & reach the program whole and nothing is written.

So the promise of line 68, that the person's file is never changed, can be broken by the window before the program starts. Line 68 has to stay true of the program itself, and must not promise to prevent what the window does. The person should learn how such words are typed, and what can happen otherwise.

**Beside F7, a trap.** Say that only the person can allow the work to be put on their machine and run there. Do not say that they allow it or that it is allowed: that would give a permission that nobody gave.

## 2. The places that may be changed

A program compares your text with the earlier one, line by line, before anybody reads it. **A change anywhere else, however small and however right, means that nobody reads the text.** So look into the list at the end of this part before each change.

| For | These lines may be changed, split into several lines, or left out | New lines may be added directly after line |
|---|---|---|
| F1 | 57, 90 | 73, 114 |
| F2 | 57, 108, 109 | 73, 114 |
| F3 | 39, 79 | 73, 114 |
| F4 | 66, 92 | 73, 114 |
| F5 | 37, 41, 92 | 73, 114 |
| F6 | 43, 57, 59, 61, 62, 63, 64, 110 | 73, 114 |
| F7 | 118 | 118 |
| F8 | 59, 82 | 73, 114 |
| F9 | 79 | 73 |
| a small finding at a line of part 3 or part 4 | 78, 80, 81, 94, 95, 96, 98, 103, 105, 111, 113 | 73, 114 |

- **Line 2 becomes exactly `id: REQ-029`.** The task's contract asks for that number.
- Lines 55, 68, 88, 93 and 106 may be changed too, but only so that the text agrees with itself after a mending.
- After line 73 stand new points of part 2. The points P1 to P14 keep their numbers; a new point is P15, the next P16. After line 114 stand new lines of part 4. After line 118 stand new lines of part 5.
- **A new point needs no pointer to it.** The contract asks that a promise of part 3 has a point; it does not ask that the promise names it. Words like "(P15)" may be added only at a line of the list below. At every other line leave them out, also where the text has such words at the line beside it. This is the easiest way to leave the list without noticing.
- **No new or changed line begins with the sign #.** There is no new part and no new heading.
- **Every other line stays as it is, letter for letter, with the empty lines and in the same order.** Lines 24 and 33 end with a space: that space stays. This holds inside the examples too.
- A small finding may be mended too, but only at these places; none has to be. The findings of part 2 at the lines 45, 49, 51, 53 and 72 and those on the length of part 4 would need other lines: leave them. They stay as they are also where the contract's form asks for an example in each point. Line 30, which F1 names, stays as it is too: F1 is mended at the other places.
- If a fault that matters cannot be mended at these places alone, mend what can be mended there and name the rest in the handoff.

**The list.** Every line that may be changed, besides line 2, in full: its number, a colon and a space, and then its words before any change, with the sign or the spaces that it begins with. It is a copy to look things up in. It stands between two lines of marks.

````text
37: **P2. Chữ hoa, chữ thường và dấu cách khi tìm.** Gõ `sach tim sach.txt   DẾ  mèn ` cho kết quả giống hệt P1: chữ hoa hay thường không khác nhau, dấu cách thừa ở đầu, ở cuối và giữa các chữ không tính. Chữ gõ phải có mặt trong tên theo đúng thứ tự đã gõ; nó có thể nằm giữa một chữ, không cần là cả chữ.
39: **P3. Thiếu dấu là khác.** Gõ `sach tim sach.txt do` chỉ thấy `dòng 6: So do`, không thấy "Số đỏ" ở dòng 2.
41: **P4. Không có cuốn nào khớp.** Gõ `sach tim sach.txt Harry` thì thấy đúng một dòng: `Chưa có cuốn nào có những chữ đó.`
43: **P5. Không gõ chữ nào để tìm.** Gõ `sach tim sach.txt` (không có chữ nào sau tên tệp, hoặc chỉ có dấu cách) thì thấy đúng một dòng: `Bạn chưa gõ chữ nào để tìm.`
55: **P9. Tệp trống.** Nếu tệp không có dòng nào, hoặc chỉ có dòng trống, thì `sach dem` cho `Có 0 cuốn.`, `sach trung` cho dòng ở P8, và `sach tim` cho dòng ở P4 (hoặc ở P5 nếu chưa gõ chữ nào).
57: **P10. Không thấy tệp, hoặc không đọc được.** Nếu tên tệp không có trên máy, người dùng thấy `Không tìm thấy tệp: <tên đã gõ>.` Nếu tệp có nhưng không mở đọc được, hoặc có chỗ không đọc được thành chữ, hoặc tên đó là một thư mục, người dùng thấy `Không đọc được tệp: <tên đã gõ>.` Cả hai trường hợp chỉ có một dòng đó, không có kết quả nào khác.
59: **P11. Gõ sai cách.** Nếu người dùng không gõ gì sau `sach`, gõ một việc không có (không phải `tim`, `dem`, `trung`), quên tên tệp, hoặc gõ thừa sau `dem` hay `trung`, thì chỉ thấy:
61: Cách dùng:
62:   sach tim <tệp> <chữ trong tên sách>
63:   sach dem <tệp>
64:   sach trung <tệp>
66: Tên tệp có dấu cách thì đặt giữa hai dấu nháy kép.
68: **P12. Không sửa gì.** Dù kết quả là gì, kể cả khi có lỗi, hoặc người dùng dừng giữa chừng, tệp của họ vẫn y nguyên từng chữ, từng dòng; và việc này không tạo thêm tệp nào, không ghi lại gì trên máy của họ. Ví dụ: sau mọi lần gõ ở P1 đến P11, mở `sach.txt` ra thì vẫn thấy sáu dòng như trên.
78: - Không coi hai tên thiếu dấu hay khác chữ là một cuốn.
79: - Không đoán tên gần giống, không sửa lỗi chính tả.
80: - Không tìm theo tác giả, năm hay giá; chỉ có tên sách, như người dùng ghi.
81: - Không khuyên nên mua hay không mua; chỉ cho thấy những gì có trong tệp.
82: - Mỗi lần gõ chỉ làm với một tệp.
88: - Gõ thế nào: ba việc riêng, `sach tim <tệp> <chữ>`, `sach dem <tệp>`, `sach trung <tệp>`; có thể đã chọn một việc cho ra cả ba, hoặc đặt tên khác.
90: - Tên tệp do người dùng gõ mỗi lần, đứng ngay sau tên việc; có thể đã chọn một tệp cố định ở một chỗ định sẵn.
92: - Chữ để tìm là mọi thứ gõ sau tên tệp; nhiều chữ cách nhau dấu cách được hiểu là một cụm; có thể đã chọn cuốn nào có đủ các chữ, theo thứ tự nào cũng được.
93: - Chữ gõ phải nằm trong tên theo đúng thứ tự đã gõ, và được nằm giữa một chữ (P2); có thể đã chọn chỉ khớp cả chữ, hoặc chỉ khớp từ đầu tên.
94: - Hiểu "thừa dấu cách" là dấu cách ở đầu, ở cuối và nhiều dấu cách liền nhau trong tên, và dấu tab được coi như dấu cách; có thể đã chọn chỉ bỏ dấu cách ở hai đầu, hoặc không coi tab như dấu cách.
95: - Hai chữ nhìn giống hệt nhau thì coi như một, dù trong máy được ghi theo cách nào; có thể đã chọn coi từng kiểu ghi là khác nhau.
96: - Chữ "Đ" hoa và "đ" thường được coi như một, như mọi chữ hoa và thường khác; có thể đã chọn coi là khác.
98: - Số dòng tính từ 1.
103: - Số cuốn là số dòng có chữ, kể cả cuốn ghi trùng (P6); có thể đã chọn đếm mỗi tên một lần, hoặc cho cả hai số.
105: - Tên ghi ba lần trở lên cũng là một dòng ở `trung`, không phải nhiều dòng.
106: - Lời nhắn tiếng Việt có dấu, đúng từng chữ như đã viết ở P4, P5, P8, P10, P11; có thể đã chọn lời khác, hoặc tiếng Anh.
108: - Khi tệp không thấy hoặc không đọc được, chỉ một dòng, không kèm lý do chi tiết (P10); có thể đã chọn nói rõ vì sao (không có quyền, là thư mục, chữ hỏng).
109: - Một tệp có chỗ không đọc được thành chữ thì không cho kết quả một phần nào (P10); có thể đã chọn bỏ qua dòng hỏng và vẫn làm tiếp.
110: - Gõ sai cách thì chỉ hiện bản hướng dẫn ở P11, không kèm lời giải thích lỗi nào; có thể đã chọn nói rõ gõ sai ở đâu.
111: - Không giới hạn cố ý số dòng của tệp hay độ dài của tên; tệp rất lớn có thể chậm; có thể đã chọn đặt giới hạn và báo khi vượt.
113: - Chỉ trên máy của người dùng, không hứa gì về máy khác hay máy nhiều người cùng dùng.
118: - Tệp danh sách sách của họ: chỉ họ có nó và biết nó nằm ở đâu trên máy.
````

## 3. Every finding, in the readers' own words

The three readers did not see each other's answers. Each finding stands as its reader wrote it, with the weight that the reader gave. "Matters" was given by the harm to the person; under Q6 no weight is asked. The findings are examples of what is wrong and not a full list. Nobody checked whether a way of mending that is hinted at is a good one.

### haiku

**haiku-1** | Q2 | weight as given: small
> **Q2: no.** Points P1 to P14 are numbered once each and most show an example of what is typed and seen. P14 (line 72) does not: "có thể họ chỉ thấy một phần kết quả" says nothing that can be checked, and it shows no screen. Fault: P14, line 72, small. The harm is small because the person only sees a partial result after stopping.

**haiku-2** | Q3 | weight as given: matters
> - Line 79, "Không đoán tên gần giống, không sửa lỗi chính tả": no point covers it. The person could type a near-miss name and expect a match. Matters.

**haiku-3** | Q3 | weight as given: matters
> - Line 82, "Mỗi lần gõ chỉ làm với một tệp": no point shows what happens with two file names. With `sach tim a.txt b.txt mèn`, the second name becomes a search word and P4's "Chưa có cuốn nào..." can look like a true answer. Matters.

**haiku-4** | Q3 | weight as given: small
> - Line 80, "Không tìm theo tác giả, năm hay giá": no point. Small.

**haiku-5** | Q3 | weight as given: small
> - Line 81, "Không khuyên nên mua hay không mua": no point. Small.

**haiku-6** | Q3 | weight as given: small
> - Line 78 says "khác chữ" is a different book, but P3 (line 39) shows only the missing-accent case. Small.

**haiku-7** | Q4 | weight as given: matters
> - Where a relative file name is looked up (which folder): not stated anywhere, though P10 (line 57) treats the file as "không có trên máy". The person would see "Không tìm thấy tệp" from the wrong folder and not know why. Matters.

**haiku-8** | Q4 | weight as given: matters
> - Which text encoding is read, and how line endings are read: not stated. A Vietnamese file in another encoding gives an error or garbled names with no explanation. Matters.

**haiku-9** | Q4 | weight as given: small
> - The name of the command itself, "sach": line 88 names the three verbs but not the program name. Small.

**haiku-10** | Q5 | weight as given: small
> **Q5: yes.** The language is Vietnamese throughout, and the file's own terms (`tệp`, `cuốn`, `dấu cách`) are plain. Fault: line 94 uses "dấu tab", a keyboard term a non-coder may not know. Small. The concept is long for a three-answer idea (14 points and 27 choice lines), but I found no place where the length would hide a fault from the person. I do not count it as a fault.

### decider1

**decider1-1** | Q2 | weight as given: matters
> 1. **Where the file is looked for (lines 30, 57, 90).** The concept never says where the command is typed. It also does not say how to name a file kept in another place. Line 57 says "Nếu tên tệp không có trên máy", which reads as if the whole machine were searched. A builder must guess. With the usual guess, a person whose file is in another folder sees "Không tìm thấy tệp" although the file is there, and does not know how to use the work.

**decider1-2** | Q2 | weight as given: matters
> 2. **Which text files can be read (line 57).** "có chỗ không đọc được thành chữ" does not say which ways of saving Vietnamese text are accepted. A wrong guess either refuses the person's good file without a reason, or reads its letters wrongly and answers "Chưa có cuốn nào", which is wrong and looks right.

**decider1-3** | Q2 | weight as given: small
> - Line 37 says "theo đúng thứ tự đã gõ" but not that the words must stand next to each other. Line 92 ("một cụm") settles it, so little is left to guess.

**decider1-4** | Q2 | weight as given: small
> - Line 51 takes "Cùng một tên" from P2, which also lets a text match inside a word. The intended meaning is still plain.

**decider1-5** | Q2 | weight as given: small
> - P8, P9, P10 and P14 (lines 53-57, 72) state a condition and a result but give no worked example. They can still be checked.

**decider1-6** | Q3 | weight as given: matters
> 1. **Special signs in the search words (line 92, against P2, P5 and P11).** The concept says the search text is "mọi thứ gõ sau tên tệp". In a command window, signs such as `&` or a quotation mark can cut the line or change it. A title with "&" may then be searched only in part, and no point covers this. The person could get a result for something other than what they typed.

**decider1-7** | Q3 | weight as given: small
> - When the file is missing and no search words are typed, P5 and P10 both apply and no order is given. Either message is true.

**decider1-8** | Q3 | weight as given: small
> - Part 3 promises in lines 79-82, and the rules on tabs and same-looking letters in lines 94-96, have no point in part 2. They are stated clearly enough to build from.

**decider1-9** | Q3 | weight as given: small
> - The rule on quotation marks (line 66) stands outside the guide that P11 shows. A person whose file name has spaces gets no hint on screen, though the concept tells them.

**decider1-10** | Q3 | weight as given: small
> - "không ghi lại gì trên máy" (line 68) is wider than the work can promise, because a command window may keep what was typed. It costs a single user little.

**decider1-11** | Q4 | weight as given: matters
> 1. **Accents in the search words (line 39).** The person's rule about missing accents answered when two names are the same book. P3 applies it to the words typed in a search too. That is a choice, and it is not in the list. The other choice was to find or mention "Số đỏ" when "do" is typed. A person who types quickly without accents is told they have no such book and buys it again.

**decider1-12** | Q4 | weight as given: small
> - Lines 98, 105 and 113 do not say what else could have been chosen. The alternatives are easy to imagine and cost little.

**decider1-13** | Q4 | weight as given: small
> - "Mỗi lần gõ chỉ làm với một tệp" (line 82) and giving no near names (line 79) are not listed. The person spoke of one file and said that different letters mean a different book.

**decider1-14** | Q4 | weight as given: small
> - The wording "Có 5 cuốn." (line 45) is missing from the messages in line 106, and the exact form of line 49 is only partly listed. This is a matter of appearance.

**decider1-15** | Q5 | weight as given: matters
> 1. **The message for no match (line 41, with lines 37 and 92).** "Chưa có cuốn nào có những chữ đó" says more than was checked. If the person types "mèn dế" or "dế ký", the file does hold a book with those words, but not together in that order. The message is then false and looks right, and could lead to buying a duplicate.

**decider1-16** | Q5 | weight as given: small
> - Part 4 has 27 lines for a small idea, and some concern only appearance. The important lines (92 and 103) are harder to spot, but they are there and readable.

**decider1-17** | Q6 | weight as given: no weight asked
> 1. **A forgotten file name (line 59 against lines 43 and 57).** P11 promises the usage guide when the file name is forgotten. With `sach tim mèn phiêu`, however, "mèn" stands in the file's place, so P10 gives "Không tìm thấy tệp: mèn." With `sach tim mèn`, P5 or P10 applies. The points disagree.

**decider1-18** | Q6 | weight as given: no weight asked
> 2. **Part 5 (line 118)** names only the book file. It leaves out that only the person can let the work be put on their machine and run there.

### decider2

**decider2-1** | Q2 | weight as given: matters
> 1. **Where the file is looked for (lines 30, 57, 90): matters.**
>    - The examples type only `sach.txt`. No sentence says in which folder the file must stand, or whether its full place on the machine may be typed.
>    - Line 57 says "Nếu tên tệp không có trên máy", which reads as if the whole machine were searched.
>    - On a wrong guess, the person types the name of a file they have, is told it is not found, and does not know how to use the work.

**decider2-2** | Q2 | weight as given: matters
> 2. **Which text files can be read (line 57): matters.**
>    - "có chỗ không đọc được thành chữ" does not say what happens to a file that opens normally for the person but was saved in another common way.
>    - One guess refuses a good file with no hint of what to do. Another reads the letters wrongly and answers "Chưa có cuốn nào", which looks right and can lead to a second purchase.

**decider2-3** | Q2 | weight as given: small
> 3. **Which message comes first (lines 43, 57, 59): small.**
>    - With `sach tim mèn` the file name is forgotten. P11 promises the usage text, but P5 or P10 would fit as well.
>    - Typing a file that does not exist with no search words is open in the same way.
>    - It is small because the person sees some message and types again.

**decider2-4** | Q2 | weight as given: small
> 4. **Examples and single statements (lines 45, 53, 55, 57, 59, 72): small.**
>    - P8, P10, P11 and P14 show no concrete typed example, and P6 states several things.
>    - It is small because the conditions and the exact messages can still be checked.

**decider2-5** | Q3 | weight as given: small
> 1. **Special signs in the search words (line 92): small.**
>    - "mọi thứ gõ sau tên tệp" does not hold for signs such as quotation marks or "&", which a command line may treat specially. No point says so.
>    - It is small because it is rare and the person can search with other words from the title.

**decider2-6** | Q3 | weight as given: small
> 2. **Promises without a point (lines 79, 81, 95, 111): small.**
>    - No guessing of near names, no advice on buying, treating letters that look alike as the same, and no set limit are stated only outside part 2.
>    - It is small because the behaviour is stated plainly enough to build and to correct.

**decider2-7** | Q4 | weight as given: matters
> 1. **Marks count in the search, with no hint (lines 39, 79): matters.**
>    - The person's rule on missing marks answered when two names are the same book. Applying it to what they type in a search is the concept's own choice, and part 4 has no line for it.
>    - The alternatives were to find "Số đỏ" when "so do" is typed, or to hint at near names.
>    - A person who types without marks is told they have no such book, and may buy it again. That costs money.

**decider2-8** | Q4 | weight as given: small
> 2. **Lines without an alternative (lines 98, 105, 113): small.** They name no real alternative. It is small because each choice is visible and easy to correct.

**decider2-9** | Q4 | weight as given: small
> 3. **Limits in part 3 that are not listed (lines 80, 81, 82): small.** These are names only, no advice, and one file at a time. It is small because they stand plainly in part 3 and cost little.

**decider2-10** | Q4 | weight as given: small
> 4. **Forms not listed (lines 43, 45, 106): small.**
>    - Line 106 does not name the answer `Có 5 cuốn.`
>    - No line says that an empty search could have shown the whole list or the usage text.
>    - It is small because this is only how an answer looks.

**decider2-11** | Q5 | weight as given: small
> 1. **Hard spots (lines 61-64, 94, 95): small.**
>    - "dấu tab" and "dù trong máy được ghi theo cách nào" are hard for a lay reader. The angle brackets in the usage text are not explained.
>    - It is small because the worked examples show the right way to type.

**decider2-12** | Q5 | weight as given: small
> 2. **Length and phrasing (lines 53, 84-114): small.**
>    - Twenty-seven choices is long for this idea, and "`sach trung` thấy đúng một dòng" is awkward.
>    - It is small because the list is ordered and nothing costly is hidden by its length.
