---
id: REQ-001
version: v1
title: Monthly totals from a plain spending file
---

# Monthly totals from a plain spending file

Status: a proposal. Nothing here is approved, and nothing is built. The person and the words below were made up for this run
(see `docs/runs/ninth-real-run-idea.md`); they are not words of the owner of AIEOS.

## Who needs what, and why

One person, who keeps a text file of their own spending, needs to learn at the end of a month how much was spent on each thing
and in all. They need this because adding the lines by hand is slow, and a mistake in the sum or in a line is easy to miss.

The person's words, quoted and not changed:

> "I write down what I spend in a text file, one line each time: the day, what it was for, and how much. At the end of the month
> I want to ask the computer how much I spent on each thing and in all. If I made a mistake in a line, tell me which line it is
> and do not guess. My file must never be changed."

Their answers to two first questions:

> "Only I use it, on my own computer. No internet."
>
> "It is fine if I have to type one short command."

## What the program does

1. The person types one short command that names their file and a month.
2. The program reads the whole file and checks every line.
3. If every line is right, it prints the total spent on each purpose in that month, and the total of all purposes.
4. If any line is wrong, it names each wrong line by its number and says what is wrong with it. It prints no totals in that case,
   because a total from a file with a wrong line would be a guess.
5. If the file is empty, or does not exist, it says so plainly.
6. It never changes the person's file.

## What the program does not do

- It does not change, fix, sort, rewrite or delete anything in the person's file, and it creates no file next to it.
- It does not guess what a wrong line meant.
- It does not use the internet, and it does not send anything anywhere.
- It has no window, no menu and no account; it has no support for more than one person.
- It does not convert money between currencies, and it does not draw charts.
- It is not built by the task that wrote this file.

## Assumptions

Each assumption below is a choice made by the one who drafted this file, because the person said nothing about it. Each one is
open to change by the owner of the work.

- A1: A line has three fields separated by a semicolon: the day, the purpose, the amount. Example: `2026-03-05; food; 12.50`.
- A2: The day is written year-month-day (`YYYY-MM-DD`) and must be a real calendar day.
- A3: The purpose is any text that is not empty after the spaces at both ends are taken off; it holds no semicolon. Two purposes
  are the same only if their text is the same after that trimming, with capital letters kept as written.
- A4: The amount is a number with a dot as the decimal mark and at most two digits after it, greater than zero. No currency sign.
- A5: Spaces around a field are ignored. A line that holds only spaces, or nothing, is skipped and is not a wrong line; it still
  counts in the line numbers.
- A6: The month is given as `YYYY-MM`. Every line of the file is checked, whatever its month; only lines of the asked month are added.
- A7: All amounts are in one currency, the person's own.
- A8: The file is text in UTF-8.
- A9: Python is installed on the person's computer, and the program uses only what comes with it.
- A10: The command is `python spend.py FILE YYYY-MM`.
- A11: A file that is missing is an error of the person's command (exit code 2); a wrong line is a fault in the data (exit code 1);
  an empty file, or a month with no lines, is not an error (exit code 0).
