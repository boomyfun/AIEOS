# The idea of the twelfth real run

This is the text that one drafting task reads. The idea, the person and the person's words are made up for this run by the
AI model that does the self-build. No real person said them, and they are not words of the owner of AIEOS. The software is
not built by the task.

## The idea, in the made-up person's words

"Nhà tôi có hơn chục chậu cây, cây thì phải tưới mỗi ngày, cây thì cả tuần mới tưới một lần, nên tôi hay quên. Tôi muốn ghi
tên từng cây và mấy ngày thì tưới một lần. Tưới xong cây nào thì tôi báo. Khi tôi hỏi thì cho tôi biết hôm nay phải tưới những
cây nào, cây trễ lâu nhất đứng đầu. Tôi gõ sai hay gõ thiếu thì nói cho tôi biết sai chỗ nào, đừng tự đoán."

What the person answered to three first questions:
- Who uses it, and where? "Một mình tôi, trên máy của tôi, không cần mạng."
- How do you want to use it? "Gõ một câu lệnh ngắn là được."
- What if you put something in wrongly, or no longer have a plant? "Cho tôi sửa lại hoặc bỏ cây đó đi, nhưng phải hỏi lại tôi trước khi bỏ."

Nothing else was said.

## The work

The contract of the task says which one file is written and what form it has. There is no shell in this task: the tool Write
makes the file, and the new folder with it. If the person's letters arrive as codes and not as letters, the tool Read shows
this file as it is. The words of the person are all the words between quotation marks above; where a line of this file ends
inside them, a space may stand in its place. The short order that only points to this file need not be quoted.

## Helps for the one who writes. They are no demand, and nobody judges the concept by them

- Say each thing once. A small idea needs a short concept.
- Ask of each thing that the person types, gives or keeps: what if it is empty, missing, there twice, wrong, cannot be saved,
  damaged, or broken off halfway? And what becomes of what the person already typed?
- Read the finished text once against itself and against the person's words.
- In the handoff, name the three choices you are least sure of.

## The handoff note

After the file is written, call the tool `handoff` of the aieos server exactly once, alone in its message. It takes six
lists of short sentences: done (what you wrote), not_done, assumptions, discoveries, risks and proposals. Give an empty list
where there is nothing to say. This call is part of the task: the next session on this work receives the note.
