# AI assistance and design decision log

Project: Module 1 — ELIZA-style chatbot
Tool: ChatGPT
Design discussion: 26–27 December 2026

This log records the actual sequence of design discussions and decisions.
It does not claim that the student independently wrote AI-generated code.
No blind-test results have been collected in this implementation stage.

## Initial discussion

The student supplied the module contract and clarified that they were assigned
the chatbot implementation regardless of the initial A/B team split. ChatGPT
prematurely created a separate starter prototype before the student had
approved the design. The student corrected the workflow: the project is
intended to teach AI design, so decisions must be discussed and finalized
before implementation. That premature prototype was set aside, not used as
the source for the new implementation.

## Design decisions (in chronological order)

1. **Agent architecture.** The student compared classical ELIZA with an enhanced
   model-based reflex agent and selected the enhanced approach. They identified
   retained memory as the key addition; the AI clarified that internal state
   must influence decisions.
2. **Matching.** The student chose regular expressions over substring or
   token-based matching as a natural mechanism for sentence patterns.
3. **Knowledge base.** The student chose external JSON rules to separate
   persona content from engine logic and allow different personas.
4. **Conflict resolution.** The student preferred dynamic scoring but approved
   static priorities initially, with an extension point for conservative
   contextual modifiers such as a small recent-use penalty.
5. **Memory.** The student selected structured data plus bounded raw-message
   history, recognizing its benefit for edge cases and exact recall.
6. **Response generation.** After discussing complexity, the student chose
   simple predefined replies, capture templates, pronoun reflection and
   memory placeholders because they better support real conversations.
7. **Repetition.** The student preferred randomized, non-repeating replies and
   proposed persona-specific sarcasm or irritation when a user repeats a
   message many times. Other matching rules and unused fallbacks can be tried.
8. **Fallbacks.** The student rejected automatic callbacks to unrelated earlier
   topics as overambitious; generic clarification and persona-driven
   redirection were preferred.
9. **Human-like style.** The student explained that participants will receive
   replies via manual messaging-app relay, so programmatic delays are omitted.
   Authored informal language and typos are allowed; procedural typos and
   message splitting are omitted.
10. **Input normalization.** The student chose lightweight case, apostrophe,
    contraction and whitespace normalization without aggressive language
    processing. Raw messages will be preserved when memory is implemented.
11. **Fact extraction and scope.** The student prioritized functionality,
    simplicity and debuggability over modularity for its own sake. They delegated
    the extraction choice; AI selected data-driven regex capture storage to
    avoid duplicated code. The student clarified that 100–200 lines is a
    preferred range, not a strict ceiling, and up to about 300 is acceptable
    if justified.
12. **Debug mode.** The student deferred optional debugging instrumentation
    until after the core chatbot is complete.
13. **Special cases.** The student specified '?' for empty inputs, a TL;DR
    response above a length threshold, confusion for keyboard mashing, exact
    previous-message recall and persona-specific handling of bot accusations.
    Emoji and arithmetic behavior remain open for later refinement.
14. **Transcripts.** The student selected optional plain-text transcripts for
    development and the report. Simulations must be distinguished from actual
    consented blind tests.
15. **Persona.** The student initially considered a Socratic questioner and
    then clarified the computer-seller idea: an informal, employed shop
    assistant rather than a private seller or formal customer-support bot.
    The student selected the casual shop assistant.
16. **Shop scope.** The student questioned the realism of a single-product
    employee and selected a small multi-product catalog.
17. **Recommendations.** The student selected combined budget and purpose
    criteria because the resulting behavior would actually be useful.
18. **Dialogue state.** The student approved remembering the expected answer
    type, such as budget or intended use, to interpret short replies.
19. **Character.** The student approved Alex, a friendly, relaxed, occasionally
    sarcastic part-time shop employee who admits uncertainty and avoids
    unnecessary upselling.
20. **Catalog size.** The student approved five fictional products after
    discussing the realism of a three-product store. Exact catalog details
    remain editable.

## Implementation — Stage 1 (27 December 2026)

The student authorized Stage 1 after the design discussion. ChatGPT generated
a fresh, small Python foundation: JSON loading, basic normalization, first-match
regex evaluation, and a terminal interface. AI authored four provisional
persona rules to demonstrate the data structure. The stage deliberately uses
a deterministic first response, not the final priority or repetition mechanism.
The memory dictionary is passed to the response function for the later stages
but is not yet read or modified.

The AI provided explanations of the core concepts and ran development checks.
The student can inspect, modify and test this first stage before proceeding.
Later stages will be documented here when they actually happen.

### Stage 1 follow-up: edge-case checks

The student proposed recognizing input typos such as "computr", noting that
humans can often understand misspellings. This is distinct from generating
typos in the assistant's own replies, which was deliberately excluded.

AI ran additional development checks against the unchanged Stage 1 engine:
case and whitespace normalization, curly apostrophes, punctuation, word
boundaries, missing/transposed letters, emojis, empty input, keyboard mashing,
overlapping intents, negation, arithmetic, long input, non-English input, and
repeated messages. All cases returned without crashing; the engine did not
recognize the tested typos, repeated its greeting, and did not yet implement
the planned special handling for empty or very long input. A negative sentence
containing "laptop" also exposed the limitations of keyword matching.

AI additionally evaluated Python's standard-library difflib on sample domain
words. It recognized several misspellings but also produced false corrections
(e.g. "prince" to "price"). No typo-correction mechanism was added before the
student's design decision.

21. **Typo tolerance.** After the additional checks, the student approved
    conservative fuzzy matching as a secondary mechanism, because it is useful
    and low in complexity. Regular expressions remain the primary mechanism.

## Implementation — Stage 2

After the student's approval, AI extended the Stage 1 foundation, rather than
replacing the architecture. Stage 2 adds static rule priorities, an isolated
scoring function, optional numbered capture templates, basic pronoun reflection,
random selection from unused responses, and a fallback-only fuzzy matching pass
with a limited vocabulary. AI added provisional negation and concern rules.
The AI selected the numerical fuzzy threshold (0.82) and the initial vocabulary
as development settings, subject to future testing and revision.

The used-response set and last selected rule are the only behavioral state
written by this stage. Structured facts and raw history remain future work.
The finite response pool can eventually be exhausted under persistent use;
the current last-resort line may then repeat. That limitation must be addressed
or explicitly documented before the blind test. The requested persona-specific
reactions to repeated user messages will be implemented later.

AI ran the included standard-library regression suite and a sample CLI
conversation. No blind-test data has been generated.

## Implementation — Stage 3

The student indicated readiness to continue after completing Stage 2.
AI implemented the previously agreed hybrid memory and lightweight dialogue
state: structured facts, exact raw history, turn counter, consecutive repetition
counter and expected answer. The engine now extracts names, budgets and
recognized use cases from capture groups; it follows the chosen data-driven
approach. It can remember distinct facts from the same message, interpret a bare
number only when awaiting a budget, and answer explicit recall requests.

AI made the following specific implementation choices in the absence of a
more detailed student specification: a bounded history of 20 message entries;
numeric budgets represented as integer euros; normalized (lowercase) names;
a small list of usage keywords; 'collect' to specify which facts a rule needs;
'when_awaiting' to restrict a contextual rule; and 'missing_replies' for rules
that cannot otherwise render their required memory fields. These are editable
development choices, not independent evidence of language understanding.

The student-requested repeat counter is now stored, but persona-specific
irritation remains a later stage. The catalog and recommendation capability
are not implemented yet; the bot only acknowledges collected preferences.
Stage 3 still has a finite reply pool and heuristic pattern matching.

AI ran 15 automated regression tests (including the seven earlier checks and
eight new memory/context checks). All passed. These checks cover exact recall,
missing history and names, dialogue-dependent budget interpretation, rejection
of context-free bare numbers, reading a comma-separated budget, extracting
two distinct fields, correcting a stored budget, bounded history, and repeat
count resetting. AI ran a sample terminal conversation. No actual blind test
was conducted.

## Implementation — Stage 4

The student authorized Stage 4 after the memory implementation. AI populated
the previously approved five-model fictional catalog and implemented product
lookup, product references and budget-and-purpose recommendations.

AI used ordered suitability lists: for a recognized use, it filters suitable
models by budget, selecting the first affordable preferred model rather than
automatically spending the entire budget. When none fits, the engine presents
the cheapest suitable alternative as over budget and acknowledges the
compromise. The exact suitability order, extra weight and qualitative battery
descriptions, and wording are AI-authored fictional development choices. The
existing approved headline specifications and prices were retained.

AI also implemented the pending-specification state: when the customer asks a
specification without a known model, Alex asks which model they mean and
answers the earlier question after identification. Product specifications and
catalog listings are formatted from JSON values rather than duplicated in
individual reply strings.

During development, AI detected that a comma separating a number from the
next clause ("my budget is 600, gaming") could prevent the updated budget from
being recognized. The budget regex was corrected and a regression test added.
AI ran 23 automated tests, all passing, and a sample terminal conversation.

This version still uses one primary recognized use, a single selected product,
predefined suitability categories and heuristic matching. It is not a real
hardware-performance model and has no live inventory or checkout. No direct
multi-product comparison mechanism, real blind-test evidence, or fabricated
results were added. Persona refinements, exceptional inputs and transcript
logging remain pending.

22. **Exceptional inputs.** The student approved the 500-character threshold,
    simple arithmetic or deflection for harder calculations, short confusion
    responses, ignoring emojis for text matching, and responses to emoji-only
    messages. The student specifically requested additional common smile/grin
    reactions and coverage of multiple emoji-only messages.
23. **Persistent repetition.** The student proposed intentionally ignoring
    persistent repeated input. They approved ordinary variants at occurrences
    1-2, acknowledgment at 3, irritation at 4, a closing remark at 5, and
    silence from occurrence 6 until different input arrives.
24. **Fictional shop policies.** The student approved all models in stock,
    12-month store warranty, 3-5 working days delivery, Windows 11 preinstalled
    with optional Linux, fixed prices, and a 14-day unused-product return
    window. They also agreed to development playtesting.

## Implementation — Stage 5

AI implemented the approved exceptional-input behavior and repetition reactions
using the existing internal state; no procedural typing mistakes or delays
were introduced. The emoji reactions and escalation messages are authored JSON
content. AI used a simple Unicode symbol filter rather than an external emoji
library; the raw message is kept for recall and logging. A restricted regular
expression and arithmetic operations, without eval, handle small standalone
expressions. Fixed replies such as '?' and 'TL;DR' are intentional exceptions
to ordinary deduplication. The terminal prints an operator-only notice when
Alex produces no response; that notice must never be relayed as a bot message.

AI added provisional casual wording for Alex's age, name, job, hobbies,
compliments, mild insults, bot accusations, goodbyes, gaming-performance
caution and store policies. The precise hobby replies, emoji groups, fallback
wording and unsupported-technical keyword list are AI-authored choices, editable
in JSON.

AI added a separate development-only playtest script which feeds scripted
tester inputs to the actual chatbot and writes plain text. The initial runs
exposed a false RAM-capacity answer to a memory-controller bus-speed question;
AI added a narrow uncertainty rule and corresponding regression test. AI also
fixed an unintended usage-memory update on a personal question about games,
preserved fuzzy matching before the generic unknown-question rule, and refined
some wording. The final rerun of 33 regression tests passed.

The five generated playtest conversations are included as development evidence
only. No human blind-test participants were simulated as actual experimental
subjects; no blind-test results or outcomes have been fabricated. The student
can review the transcripts and propose changes before Stage 6.

### Stage 5 follow-up — architecture and complexity review

The student reviewed the development transcripts and considered them plausible,
but observed that words such as "honestly" become repetitive. They intend to
personalize the JSON wording later; AI left the wording unchanged. The student
requested a code/complexity review before finalization.

AI inspected the Stage 5 source without changing engine or rule logic. The
runtime consists of 192 physical lines in bot.py, 19 in chat.py and 83 in
rules.json (294 combined; 47 rules, five catalog products, eight emoji groups
and ten general fallbacks). The test and playtest scripts are separate
development tools (232 and 44 lines respectively). All 33 regression tests
still passed. Additional interaction probes exposed limitations: multiple
or negated intended uses can yield an unsuitable recommendation; a RAM query
containing "under 16 GB" can store 16 as a budget; a product price mention can
be interpreted as a customer's budget; an abandoned specification request can
linger after a new recommendation; unsupported direct comparisons can select
only the first model. These are development audit observations, not resolved
bugs or blind-test results. AI proposed targeted corrections and identified
optional arithmetic as a possible trim if the line-count ceiling becomes
important. No trimming or feature changes have been applied during this audit.

### Stage 6 — targeted fixes after the review

The student chose to keep arithmetic and useful features, requested fixes
for the first four findings, and suggested retaining comparison as a possible
report example. AI left the existing single-model behavior intact. No failure
was scripted into the engine.

AI changed the Python memory logic and JSON patterns. The engine now checks
all recognized uses, skips common local negations and asks for a main use
when different recommendation groups compete. It keeps the budget through
that clarification. It rejects common hardware units as spending limits and
restricts currency matches to clearer budget contexts. The first attempt
missed "gaming laptop for €1000", so AI restored that phrasing and tested it.
A pending specification is now used for a model reply and cleared when a
different recognized topic takes priority. These are limited regex heuristics.

AI added eight regression tests and five development scenarios. All 41 tests
passed. The ten scripted conversations were regenerated with the Python bot.
In a fresh chat, "compare Nova Air and Nova Pro" elicited only an Air description.
This is development evidence, not a result from human participants. The student
has not yet reviewed this revision or personalized the wording. Runtime size
is 200 lines in bot.py, 19 in chat.py and 83 in rules.json (302 combined).

### Stage 8 — Decision 25: stop expanding the engine

Stage 7 (the student's personalization of dialogue in the localization
workbook) is deferred. Before changing the engine, AI ran 11 further scripted
Stage 6 conversations and confirmed that all 41 existing tests passed.
Indirect budget corrections, ordinal references, alternative requests,
multiple questions and hardware requirements exposed additional limitations.
The student questioned whether adding more features justified exceeding the
course's suggested 100–200 lines. AI agreed that the current design already
contains enough functionality for the experiment and recommended stopping
feature expansion. The student chose to implement short budget corrections
only. Ordinal references, alternative recommendations and broader semantic
understanding remain outside the scope.

AI added four physical lines in select_response: when a shopping-related rule
was the last selected rule and a budget is known or awaited, a narrowly
matched correction such as "actually, make that 1100" is internally rewritten
to an explicit budget phrase. The existing budget rules handle the rest.
Raw input is still recorded unchanged. No persona strings, catalog facts,
JSON rules or response priorities were changed. AI added three regression
tests and two scripted scenarios, including one showing the retained ordinal
reference limitation. All 44 tests passed. The runtime now has 204 lines in
bot.py, 19 in chat.py and 83 in rules.json (306 physical lines combined).
These scripted outputs are development evidence only. The architecture is
ready to freeze, pending personalization and final experimental preparation.

### Stage 9 — Decision 26: reproducible scripted playtests

The student clarified that they wanted AI to run and record development
conversations, potentially through a program that simulates 50 chats. AI
chose a reusable offline script plus its actual output so the student can
repeat the same cases after personalization. Interactive session logging is
not required for this decision and was not implemented.

AI wrote 50 independent synthetic customer scripts (262 user turns) in a
separate playtest_50.py file and ran the actual Stage 8 engine with a fresh
memory and fixed random seed for each chat. A first pass revealed two
unexercised ordinary phrasing cases, which were included in the final suite.
The final transcript reproduces all 50 conversations. The 44 existing
automated tests also passed. AI recorded representative successes and
weaknesses in QA-summary.md, including the remaining ambiguity of short
numeric budget corrections. The three runtime files are byte-for-byte
unchanged (306 physical lines); no further chatbot capability was added.
These are development simulations and must not be presented as real
participant observations. Personalization and the human experiment remain
pending.

### Stage 10 — Decision 27: two findings from manual testing

The student reported two practical failures in manual interaction: "i want
a good lap top" triggered a fallback, and responding "low" or "little" to
a budget question resulted in generic clarification. AI reproduced both
on Stage 9. The student approved two narrowly scoped fixes and left the
meaning of standalone "no" unresolved.

AI added a single normalization line that joins the word-boundary forms
"lap top" and "lap tops". AI added one JSON rule named budget_vague using
the existing when_awaiting guard. Its three authored replies ask for a
concrete rough amount without assigning one. Old dialogue strings and
rule IDs are untouched; the three new strings are available for the
student's later personalization. A normal numerical follow-up continues
to use the original budget rules. AI did not add broader dialogue logic.

AI added four regression tests and two examples to the shorter playtest.
All 48 unit tests passed. The 50-chat transcript is byte-identical to
Stage 9; the original 12 shorter scenarios are also unchanged. In a separate
seeded comparison (47 ordinary messages across 12 contexts), all 564
response-and-memory pairs were identical to Stage 9. Runtime size is now
205 physical lines in bot.py, 19 in chat.py and 84 in rules.json (308
combined). No new human blind-test results are claimed.

### Stage 11 — Decision 28: currency and immediate numeric corrections

The student reported a manual conversation in which "10000 dollors" failed,
"1000" became the budget, and a subsequent bare "10000" was not understood.
A later rendering request still used the old budget. In another exchange,
Alex recognized the misspelled battery question but could not compare models.
AI reproduced the behaviors. The student approved the dollar recognition
and narrow immediate budget-correction fixes, retaining the comparison
limitation.

AI added a JSON dollar-amount rule with two euro-clarification responses,
and prevented recognized dollar suffixes from matching the explicit
euro-budget rule. This also addresses the pre-existing risk that a message
like "budget 10000 dollars" could be saved as euros. No rate conversion
is attempted. The new response sets the existing awaiting-budget flag.
A separate small check rewrites a bare whole number into an explicit
budget phrase only immediately after one of the four budget-setting rules
and only if a budget is known. After a different selected rule it will
not interpret a bare number this way. As with other heuristics, ambiguity
can remain in a permitted context. The prior authored strings are
unchanged; two new currency replies can be personalized independently.

AI added five automated tests and two examples to the shorter playtest.
All 53 automated tests passed. The prior 50 scripted conversations and
14 shorter examples were reproduced byte for byte. Of 564 ordinary
message/context comparisons, 561 had identical response and memory and
three differences were the intended numeric correction behavior. The
runtime consists of 210 physical lines in bot.py, 19 in chat.py and 85
in rules.json (314 combined). No comparison engine or real participant
outcomes were added.

### Stage 12 — response personalization and final verification

The student preferred shorter, more natural replies, especially when Alex
does not understand the customer. They proposed reviewing AI suggestions
in small batches, approving or changing individual entries before proceeding.
AI displayed the original strings and proposed replacements; the student
approved Batch 1 (all ten general fallbacks and the exhausted-pool reply).
AI applied only those approved wording changes in the working copy. No
runtime logic, regex, facts or persona traits were changed.

The student approved Batch 2 (opening, greetings, wellbeing, thanks and
goodbyes; 12 strings). AI applied the confirmed wording in the working copy.
The final opening will be used consistently in the bot and human conditions.

The student approved Batch 3 (11 identity, age, job, hobbies and bot
accusation strings, with the original age "23" retained). AI applied
the approved wording without changing any persona facts.

The student approved Batch 4 (17 memory, name, previous-message recall,
worry, compliment and insult strings). AI applied the wording, preserving
the template placeholders and two original replies the student approved.

The student approved Batch 5 (19 repetition, irritation, off-topic,
uncertainty and gaming-performance strings, including one unchanged
reply). AI applied only the approved wording; repetition thresholds,
silence behavior and the absence of exact FPS estimates remain unchanged.

The student approved Batch 6 (19 emoji-only responses, with 10 original
strings retained). AI updated the response wording while preserving all
recognized emoji groups and their existing selection behavior.

The student approved Batch 7 (16 shopping questions, budget clarification
and negation replies), choosing their own wording for the vague-budget
response: "whats the most you could spend?" rather than the AI suggestion
"whats your maximum?". AI applied this choice and the other approved
wording without changing any matching or budget logic.

The student approved Batch 8 (six recommendation templates, five
product pitches and two shared product-description templates used in
four rules). AI applied the wording only, preserving product facts,
all template fields, and the existing recommendation algorithm.

The student approved Batch 9 (24 technical specification, battery and
catalog responses; seven changes and 17 original strings retained). AI
made the approved edits without modifying any technical specifications,
prices or claimed battery hours.

The student approved Batch 10 (25 fictional shop-policy and internal
shopping-response strings). AI applied the approved wording, retaining
all policy facts. Fixed exceptional responses and arithmetic were left
unchanged. All ten batches of personalization are now approved.

Final verification: AI compared the personalized JSON with Stage 11 and
confirmed that all non-wording fields and response-pool sizes are identical,
and every template retains its original placeholders. bot.py and chat.py
are byte-for-byte unchanged. No optional debug feature or further rule was
added. The initial test run had two failures due to assertions checking old
wording. AI updated two over-budget assertions to recognize the approved
"bigger budget" text and the missing-name assertion to expect the selected
reply. All functional checks were retained. All 53 automated tests passed.

AI reran the 50 fixed-input chats (262 user turns) and 16 short scripted
examples (85 user turns) through the actual final engine, with the same
random seeds as Stage 11. Of 347 turns, 228 answer texts changed; none had
a different recorded non-response-text memory state, rule selection or
empty/nonempty response decision. The comparison excludes the set of used
response texts and history text because those deliberately change. This
is a finite regression check, not a guarantee of identical routing on
every possible conversation.

AI regenerated both plain-text transcripts and recorded the final
verification in QA-summary.md. Runtime size remains 314 physical lines
(210 bot.py, 19 chat.py, 85 rules.json). The implementation and approved
personalization are complete; the comparison and other documented
heuristic limitations remain unfixed. The blind test with real people and
analysis of their actual judgments are still for the student/team to
conduct. No participant results were simulated or claimed.

### Phase One — repository packaging

At the student's request, AI organized the completed project into a GitHub-
ready Phase One folder: runtime files at the root, documentation under docs,
reproducible development scripts under tests, and recorded evidence under
evidence. The new specification and six timed scripted conversation evaluation
were included. The timed evaluation runner was retained with its repository
import path updated and its rerun output directed to a separate generated file.
No chatbot code or approved dialogue was changed; the standalone source and
records from earlier stages were not included. No human-participant data is
claimed by the development evidence.

### Phase One — placeholders for remaining Module 1 deliverables

At the student's request, AI consulted the original Module 1 contract and
added marked placeholders for the two individual argument pages (original
and final drafts), team definition, eight-case table, one-page spectrum
picture, blind-test results, interpretation paragraph and consented/anonymized
transcripts. The README was widened to cover the full module. No theoretical
arguments, case verdicts, picture content or human results were invented.
The placeholders identify items not supplied to this package, rather than
asserting that the teammate has not authored them. Alex's runtime and
previously recorded test evidence remain unchanged.

### Phase One — final evaluation scope and README navigation

The student confirmed that the planned human blind test would not be conducted,
primarily because of the submission time constraint and secondary recruitment
limitations, including the suitability of available English-speaking testers
for judging natural informal dialogue. AI removed the unfilled human-test
placeholders, revised the README to explain the limitation and link directly to
the actual scripted test outputs, and aligned the bundled specification and
evaluation report's status wording. The recorded transcripts, raw evaluation
data, test scripts and chatbot runtime were not changed. The theory placeholders
remain. No human-participant results are claimed.
