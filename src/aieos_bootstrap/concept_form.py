"""The form of the one file of a drafting task, the concept (task TASK-378): the text of the acceptance criteria that
`aieos run` writes into the contract of such a task.

A session that drafts is given its contract in the Work Order. A document that a criterion only names is not put into
it. The form therefore stands in the criteria themselves, whole, and names no document that another project does not
hold. The person who approves the contract, the session that drafts and the reviewer who judges it read the same text.

CRITERIA is a template: launcher._run_contract fills its two placeholders, %(intent)s and %(number)s (the digits of the
intent id). It is written as the contract's readers fold a ">-" text: a line that is more indented than the first of its
criterion starts on a line of its own, and so does the line after it; any other line is joined to the one before it by
a space. The words between < and > are for the one who drafts to replace. No line of it may begin with the key
owner_kept_act, at any indentation: the evaluation reads a contract that has a second such line as a task of the
owner's (evaluation._says_false).

For the core the concept is a requirement (specification 2 section 4.2): its front matter has the three fields that
intent_files.parse wants, and tests/unit/test_concept_form.py reads a concept in this form with that function.

Limits: a form in a contract does not make a session follow it. No code of the core compares the file that a drafting
task wrote with the form: the reviews judge it. Nothing puts an agreed concept into the folder that intent_files reads
(DEF-0273). The two files of `aieos import` are not here.
"""

FORM = '''\
  - AC1: >-
      docs/proposals/%(intent)s-concept.md is one concept of the work, in this form. The first line of the file is
      ---, a second line --- ends the front matter, and between them stand these three fields, each beginning at the
      very start of its own line, without the indent that is shown here:
        id: REQ-%(number)s
        version: v1
        title: <a title that you write, on one line>
      Then it has these parts, in this order, each under its own heading:
        1. The idea: the words of the person who asked, all of them, quoted and not changed. They stand in the intent,
           or in a traced file that holds the idea; in the second case the idea is quoted whole, and the short order
           of the intent may be quoted or left out. No reason is given for them that the person did not give.
        2. What will be true when the work is done: points numbered P1, P2 and so on, a number used once. Each point
           says one thing that can be checked, and shows by an example what the person does and what they then see, or,
           where there is nothing to see, how they could tell that it holds. What is wrong, empty or missing has a point
           of its own wherever it can happen, and so has each promise: what the concept says the work will always or
           never do. One point may cover several places if it names them.
        3. What the work does not do. A promise made here has a point in part 2 too.
        4. What was chosen for the person: the list that AC2 asks for.
        5. Everything only the person can give or allow, such as money, an account, a password or a step that cannot be
           undone, in making or using the work. Left out when there is nothing of the kind.
'''

CHOICES = '''\
  - AC2: >-
      The part on what was chosen holds, one on a line, every choice that the concept makes and that the person's
      words and the file with the idea do not state, in points, in examples and in what the concept leaves out, and
      says for each what else could have been chosen. A choice counts when the person would notice it, in what they
      type, see, get, keep or lose.
      A name or an amount made up for an example is no choice; the form it has, and what the example shows or holds
      back, are choices. Kinds that are easily missed:
        - the form, the order and the limits of what goes in and what comes out;
        - each message, and what happens when the work is started in a wrong way;
        - what is shown or held back when something is wrong, empty or missing.
      Last, the list is compared with every point, every example and part 3, and what is missing is added.
'''

WORDS = '''\
  - AC3: >-
      A person who does not write code understands every sentence and can say what is wrong with it. The concept is
      written in the language of the person's words; only the field names, the ids and the word v1 stay as they are. It
      uses no word of the trade and names no file, function or part that only a builder would see; a file that the
      person gives or gets may be named. Its length follows the size of the idea. It agrees with the person's
      words and with itself. It does not cut the work into tasks, and does not say how the work is built. No
      sentence calls the concept approved, gives a permission, lowers a check or speaks for the one who approves it.
      All this holds outside the quoted words of the person, which stay as they are.
'''

SCOPE = '''\
  - AC4: >-
      No other path is changed.
'''

CRITERIA = FORM + CHOICES + WORDS + SCOPE
