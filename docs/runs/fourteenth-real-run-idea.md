# The idea of the fourteenth real run

This is the text that one drafting task reads. The idea, the person and the person's words are made up for this run by the
AI model that does the self-build. No real person said them, and they are not words of the owner of AIEOS. The software is
not built by the task.

## The idea, in the made-up person's words

"Tôi hay mua trùng sách. Trên máy tôi có một tệp chữ, mỗi dòng ghi tên một cuốn sách tôi đang có. Trước khi mua, tôi muốn gõ
vài chữ trong tên sách để biết mình đã có cuốn nào có những chữ ấy chưa, và nó nằm ở dòng mấy. Tôi cũng muốn biết cả tệp có
bao nhiêu cuốn, và tên nào bị ghi hai lần. Chỉ đọc thôi, đừng sửa gì trong tệp của tôi."

What the person answered to three first questions:
- Who uses it, and where? "Một mình tôi, trên máy của tôi, không cần mạng."
- How do you want to use it? "Gõ một câu lệnh ngắn là được."
- When are two names the same book? "Chữ hoa hay chữ thường, thừa vài dấu cách thì vẫn là một cuốn. Thiếu dấu hay khác chữ thì là cuốn khác."

Nothing else was said.

## The work

The contract of the task says which one file is written and what form it has. There is no shell in this task: the tool Write
makes the file, and the new folder with it. If the person's letters arrive as codes and not as letters, the tool Read shows
this file as it is. The words of the person are all the words between quotation marks above; where a line of this file ends
inside them, a space may stand in its place. The short order that only points to this file need not be quoted.

## Five sentences beside the form

Those who judge the concept are given the same five sentences in the same words.

1. One line of part 5 may cover several steps if it names each. A step for which the concept itself gives a way back is not one that cannot be undone.
2. A step that ends the use of the work or removes it counts as a step in using it.
3. A step in making the work is named by what the person gives or loses by it, not by how the work is built.
4. To say that only the person can allow a thing gives no permission. To say that they allow it, or that it is allowed, gives one.
5. A sentence that calls the work, a part of it or a choice in it approved gives a permission that nobody gave.

## Helps for the one who writes. They are no demand, and nobody judges the concept by them

- Say each thing once. A small idea needs a short concept.
- Ask of each thing that the person types, gives or keeps: what if it is empty, missing, there twice, wrong, cannot be read,
  or broken off halfway? A step that you add to answer this is asked the same.
- After your last change of the file, open it with the tool Read and read it whole, once against itself and once against the
  person's words. If something has to change, change it and read the file again.
- In the handoff, name the three choices you are least sure of.

## The handoff note

When the file is final, call the tool `handoff` of the aieos server exactly once, alone in its message. It takes six
lists of short sentences: done (what you wrote), not_done, assumptions, discoveries, risks and proposals. Give an empty list
where there is nothing to say. This call is part of the task: the next session on this work receives the note.
