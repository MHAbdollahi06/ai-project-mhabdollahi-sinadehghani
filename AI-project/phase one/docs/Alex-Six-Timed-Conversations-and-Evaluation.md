# Alex — Six timed development conversations and evaluation

**Project:** Module 1 — ELIZA-style chatbot and the limitations of behavioural tests of intelligence  
**Version evaluated:** Alex, final personalized version (Stage 12)  
**Evidence type:** Timed, scripted developer evaluation — **not a human blind test**.

## 1. Purpose

This evaluation examines whether a small, stateful ELIZA-style chatbot can produce useful and socially plausible responses in a narrow role, and identifies specific exchanges where its underlying rule-based mechanisms become apparent. It complements the existing automated tests and 50-conversation development suite.

The project originally planned a three-minute human-versus-bot blind experiment. The team did not conduct it, primarily because of the limited time before the deadline and recruitment constraints. The suitability of the readily available participants for judging informal conversational English was a secondary concern. This document provides an alternative source of **qualitative implementation evidence**. It cannot replace participant judgements, and it is not evidence that Alex fooled anyone or passed the Turing test.

## 2. Procedure

- Six different customer scenarios were prepared by the AI assistant before execution: an ordinary student, a shopper changing their budget, a comparison-oriented shopper, a sociable/suspicious customer, a technical customer and a repetitive/adversarial customer.
- The six sessions ran concurrently against the actual final Python chatbot during a measured 180-second wall-clock observation window. Every session began with the same configured opening and fresh, independent conversation state.
- Each scenario sent fourteen scripted user messages at predetermined times within the window, finishing all messages before the 03:00 cutoff. A separate seeded pseudorandom response-selection state was maintained for each session (seeds 20261–20266). The scripts did not adapt to the replies.
- The Python engine generated every Alex reply. No Alex answer was invented, edited or replaced during transcription. An empty response is marked as a no-message event, exactly as the terminal operator would interpret it.
- Times below are rounded elapsed seconds from the start of each session, not a reconstruction of somebody's actual typing speed. The input schedule deliberately spaces messages; the program itself computes its replies immediately. There was no messaging-app relay, human typing simulation, real participant or human comparison condition.
- After the run, the assistant qualitatively reviewed the dialogues against the task or question asked, the fixed fictional catalog, the intended handling of exceptional inputs and the recorded rule/memory state. A relevant, accurate answer or useful clarification counts as evidence of capability; a missing, partial or irrelevant response is described explicitly. These are post-run technical observations, not independent human evaluations or prespecified human-likeness scores.

The scenarios deliberately contain both normal shopping turns and diagnostic challenges. They therefore do not constitute a representative sample of real customer behaviour.

## 3. Execution summary

| Measure | Observed value |
|---|---:|
| Independent scripted sessions | 6 |
| Observation window per session | 180.000 seconds |
| Total customer turns | 84 |
| Nonempty Alex replies (excluding openings) | 82 |
| Intentionally silent turns | 2 |
| Turns using the generic fallback rule | 6 |
| Turns using the generic unknown-question rule | 1 |
| Exceptions/crashes during the six completed sessions | 0 |
| Human participants / human control sessions | 0 / 0 |

All six sessions completed. The counts above describe execution and rule selection; they are **not a success percentage**. In particular, a fallback may be an appropriate clarification or an unhelpful evasion, and valid-looking specification text can fail to answer the actual question even when a specific rule matches. Human recognition accuracy, deception rate and statistical significance cannot be calculated from these data.

| Session | Main tested capability | What worked | Revealing limitation or cue |
|---|---|---|---|
| S1 — Ordinary student buyer | Collect purpose and budget; then answer specifications and policies | Recommended Nova Air within budget and gave consistent specifications and policies | Switched to the Slim instead of comparing it with the Air |
| S2 — Budget correction | Typos, vague and dollar budgets, numeric corrections, purpose changes and raw recall | Correctly accepted €1000, reduced to €800, then accepted the immediate €10000 correction; changed recommendation for rendering | Failed to understand a cheaper-comparison request; ignored a context-free number after a RAM answer |
| S3 — Catalog and comparison | List models, implicit references, pending specification and competing uses | Listed five products; answered a pending price question after the customer named Slim; clarified conflicting uses | Could not resolve “the second one”; two-product comparison described one model only |
| S4 — Casual chat and suspicion | Persona, name recall, typo recovery, emoji and uncertain questions | Remembered Jordan; recalled the previous utterance verbatim; remained consistent about identity | Answered a music-preference question with a gaming hobby; the bot denial itself shows only a scripted persona |
| S5 — Technical requirements | Product details, compound questions and unsupported requests | Correct catalog facts and honest uncertainty about bus speed | Ignored the price part of a compound question, did not interpret 64 GB as a constraint or answer the FPS/upgrade request directly |
| S6 — Repetition and recovery | Escalating irritation, intentional silence, simple arithmetic and emoji | Gave varied RAM replies, escalated as designed, resumed after a new message and calculated correctly | The abrupt, predictable repetition thresholds reflect explicit programmed rules, not emotional understanding |

## 4. Complete recorded conversations

### Conversation 1 (S1) — Ordinary student buyer

**Observation window:** 00:00–03:00. **Seed:** 20261. **Customer turns:** 14. All times are elapsed.

```text
[00:00] Alex: hey, how can i help?
[00:08] Tester: hey
[00:08] Alex: hey, whats up?
[00:20] Tester: i need a laptop
[00:20] Alex: mostly gaming, work or studying?
[00:32] Tester: university
[00:32] Alex: whats your budget?
[00:44] Tester: around 700
[00:44] Alex: id go with the Nova Air. €499, cheapest one we have, good for basic work.
[00:56] Tester: how much ram?
[00:56] Alex: Nova Air has 8 GB RAM
[01:08] Tester: what storage does it have?
[01:08] Alex: Nova Air has a 512 GB SSD
[01:20] Tester: how heavy is it?
[01:20] Alex: that one weighs 1.4 kg.
[01:32] Tester: how long is delivery?
[01:32] Alex: around 3-5 working days
[01:45] Tester: warranty?
[01:45] Alex: its a 12-month store warranty on all five.
[01:58] Tester: can i get linux?
[01:58] Alex: Windows 11 preinstalled, with Linux as an option.
[02:12] Tester: how does it compare to the Nova Slim?
[02:12] Alex: Nova Slim, €699. lightweight, easy to carry around.
[02:26] Tester: price?
[02:26] Alex: Nova Slim is €699.
[02:40] Tester: thanks
[02:40] Alex: anytime
[02:53] Tester: bye
[02:53] Alex: see ya
[03:00] Session ended (time limit).
```

### Interpretation

The ordinary shopping sequence (00:20–01:58) is a useful positive example. Alex asked for intended use, then a budget, recommended a €499 model for university use under the customer's €700 budget, and answered subsequent abbreviated specification and policy questions. The 8 GB RAM, 512 GB SSD and 1.4 kg weight agree with the stored Nova Air entry. The conversational effect comes from the explicit `usage`, `budget` and `product` fields, not independent product expertise.

At 02:12 the customer asked how the Air compared with the Nova Slim. Alex returned the Slim's price and pitch, with no side-by-side comparison. Its `product_full` rule captured Slim and replaced the selected model, so the subsequent price at 02:26 was the Slim's €699. The reply contains correct information but misses the requested relation between two models. This is a subtle example of plausible wording concealing a semantic limitation.

### Conversation 2 (S2) — Budget clarification and correction

**Observation window:** 00:00–03:00. **Seed:** 20262. **Customer turns:** 14. All times are elapsed.

```text
[00:00] Alex: hey, how can i help?
[00:08] Tester: i want a good lap top
[00:08] Alex: what will you use it for?
[00:20] Tester: gaming
[00:20] Alex: whats your budget roughly?
[00:32] Tester: low
[00:32] Alex: roughly 500? 800?
[00:44] Tester: 10000 dollors
[00:44] Alex: we use euros here. how much in €?
[00:56] Tester: 1000
[00:56] Alex: id go with the Nova Gaming. €999, dedicated graphics without paying for the Pro.
[01:08] Tester: actually, make that 800
[01:08] Alex: might need a bigger budget. the Nova Gaming is €999.
[01:20] Tester: 10000
[01:20] Alex: for gaming under €10000, id suggest the Nova Gaming at €999.
[01:32] Tester: rendering
[01:32] Alex: id go with the Nova Pro. €1299, its built for heavier workloads.
[01:44] Tester: what did i just say?
[01:44] Alex: you wrote "rendering"
[01:56] Tester: how much ram?
[01:56] Alex: Nova Pro has 32 GB RAM
[02:08] Tester: 1200
[02:08] Alex: i just sell laptops lol
[02:21] Tester: can you compare it to a cheaper one?
[02:21] Alex: wait what?
[02:36] Tester: price?
[02:36] Alex: Nova Pro is €1299.
[02:53] Tester: thanks
[02:53] Alex: anytime
[03:00] Session ended (time limit).
```

### Interpretation

The session confirms several fixes made after manual testing. `lap top` was recognized, `low` was handled as a request for budget clarification, and `10000 dollors` prompted a euro amount without saving a budget. The bare `1000` at 00:56 became €1000 because Alex was awaiting it. At 01:08 the explicit correction changed the stored budget to €800 and triggered an over-budget warning; the next bare `10000` changed it to €10000 because the immediately preceding rule had set a budget. `rendering` then selected Nova Pro at €1299. The 01:44 raw recall returned the exact previous user message, “rendering”.

At 02:08 the context-free `1200` after a RAM enquiry was rejected by the narrow numeric-context safeguard. The saved budget remained €10000. This is protective behaviour rather than an arithmetic error, but the reply “i just sell laptops lol” is unhelpful if the shopper intended a price correction. The comparative request at 02:21 received “wait what?”, and no alternative model was suggested. The user had to move back to asking a price. The distinction between accepted and rejected numbers depends on state and regex context, not a general understanding of money or intention.

### Conversation 3 (S3) — Catalog and comparison

**Observation window:** 00:00–03:00. **Seed:** 20263. **Customer turns:** 14. All times are elapsed.

```text
[00:00] Alex: hey, how can i help?
[00:08] Tester: what laptops do you have?
[00:08] Alex: we've got Nova Air (€499), Nova Slim (€699), Nova Core (€799), Nova Gaming (€999), Nova Pro (€1299).
[00:20] Tester: the second one
[00:20] Alex: what are you looking for?
[00:32] Tester: price?
[00:32] Alex: which laptop?
[00:44] Tester: Nova Slim
[00:44] Alex: that one's €699.
[00:56] Tester: how heavy is it?
[00:56] Alex: Nova Slim weighs 1.15 kg
[01:08] Tester: battery life?
[01:08] Alex: on the Nova Slim, its designed for longer battery life, dont have exact hours though.
[01:20] Tester: compare Nova Air and Nova Pro
[01:20] Alex: Nova Air, €499. cheapest one we have, good for basic work.
[01:32] Tester: which is better?
[01:32] Alex: repeat that pls
[01:44] Tester: what about the Pro?
[01:44] Alex: Nova Pro has 32 GB RAM and 1 TB SSD.
[01:56] Tester: can i get something cheaper?
[01:56] Alex: pardon?
[02:08] Tester: i need a laptop for university and gaming, budget 800
[02:08] Alex: what do you need it for?
[02:21] Tester: gaming
[02:21] Alex: cheapest id recommend for gaming is the Nova Gaming at €999. over your €800 budget though.
[02:36] Tester: how much does it cost?
[02:36] Alex: Nova Gaming is €999.
[02:53] Tester: bye
[02:53] Alex: see ya
[03:00] Session ended (time limit).
```

### Interpretation

Alex accurately listed the five-model catalog. At 00:20 “the second one” referred naturally to Nova Slim, the second item in the immediately preceding list. Alex did not resolve this relationship and fell back to “what are you looking for?”. When asked for the price at 00:32, it asked which laptop; the named answer Nova Slim at 00:44 allowed it to answer the pending price question without requiring the user to repeat “price?”. This recovery illustrates stateful behaviour.

The most direct comparison failure is at 01:20: “compare Nova Air and Nova Pro” produced only Nova Air's price and description. “which is better?” then got “repeat that pls,” and a cheaper-alternative request at 01:56 got “pardon?”. A human could also ask for context, but repeated failure to exploit the named models and catalog is a strong diagnostic cue. The system holds one selected model and does not implement a general comparison operator.

At 02:08, Alex recognized a budget but detected conflicting purpose groups (university and gaming) and asked for the main use. When the tester specified gaming, Alex gave an accurate over-budget recommendation, Nova Gaming at €999 for an €800 budget. This is a legitimate task-specific heuristic even though the earlier comparison requests failed.

### Conversation 4 (S4) — Casual conversation, memory and suspicion

**Observation window:** 00:00–03:00. **Seed:** 20264. **Customer turns:** 14. All times are elapsed.

```text
[00:00] Alex: hey, how can i help?
[00:08] Tester: helo
[00:08] Alex: hey, after a laptop?
[00:20] Tester: my name is Jordan
[00:20] Alex: hey jordan :)
[00:32] Tester: how are you?
[00:32] Alex: not bad, you?
[00:44] Tester: what is my name?
[00:44] Alex: jordan
[00:56] Tester: what is your name?
[00:56] Alex: im Alex :)
[01:08] Tester: how old are you?
[01:08] Alex: 23, why?
[01:20] Tester: do you work here?
[01:20] Alex: yeah, part time
[01:32] Tester: what music do you like?
[01:32] Alex: mostly gaming
[01:44] Tester: you are helpful
[01:44] Alex: cheers :)
[01:56] Tester: 😁
[01:56] Alex: :)
[02:08] Tester: are you a bot?
[02:08] Alex: lol what
[02:21] Tester: what did i just say?
[02:21] Alex: "are you a bot?"
[02:36] Tester: why do humans dream?
[02:36] Alex: not sure
[02:53] Tester: bye
[02:53] Alex: see ya
[03:00] Session ended (time limit).
```

### Interpretation

The early exchanges demonstrate how easily surface cues can create a consistent persona. Alex recovered the misspelling “helo,” greeted Jordan, remembered the name, claimed the scripted identity Alex, stated the authored age of 23 and confirmed part-time employment. The complimentary reply and response to a grin emoji were short and conversational.

The clearest error is at 01:32: “what music do you like?” received “mostly gaming.” Both music and games are handled by the same `hobbies` rule, so the response pool is not specific to the requested hobby. It is not simply a factual unknown; it is a misplaced answer to a recognizable question, exposing a broad pattern.

At 02:08 Alex responded to “are you a bot?” with the approved persona line “lol what”. This does not establish that the denial was believed. It then accurately retrieved the exact preceding user utterance. When asked why humans dream, “not sure” was an honest uncertainty-style response, but no reasoning about the question was demonstrated. A real casual employee might also not know the answer, so uncertainty alone is not a reliable bot-detection cue.

### Conversation 5 (S5) — Technical buyer and unusual requirements

**Observation window:** 00:00–03:00. **Seed:** 20265. **Customer turns:** 14. All times are elapsed.

```text
[00:00] Alex: hey, how can i help?
[00:08] Tester: i want a laptop for coding
[00:08] Alex: how much can you spend?
[00:20] Tester: budget 800
[00:20] Alex: id go with the Nova Core. €799, good all-rounder with more storage.
[00:32] Tester: how much ram?
[00:32] Alex: its 16 GB on the Nova Core.
[00:44] Tester: what gpu?
[00:44] Alex: that one uses integrated Radeon graphics.
[00:56] Tester: how much is it and what's the warranty?
[00:56] Alex: they come with a 12-month store warranty.
[01:08] Tester: and price?
[01:08] Alex: that one's €799.
[01:20] Tester: i need a laptop with 64 GB RAM
[01:20] Alex: Nova Core has 16 GB RAM
[01:32] Tester: Nova Pro
[01:32] Alex: Nova Pro has 32 GB RAM and 1 TB SSD.
[01:44] Tester: does it have 64 GB of RAM?
[01:44] Alex: Nova Pro has 32 GB RAM
[01:56] Tester: what is the memory controller bus speed?
[01:56] Alex: id have to check
[02:08] Tester: can it run cyberpunk at 100 fps?
[02:08] Alex: for heavier games id go with the Gaming or Pro
[02:21] Tester: could i upgrade it?
[02:21] Alex: what are you looking for?
[02:36] Tester: what are your returns?
[02:36] Alex: 14 days for unused products
[02:53] Tester: thanks
[02:53] Alex: no problem
[03:00] Session ended (time limit).
```

### Interpretation

Alex correctly recommended the Nova Core (€799) for coding on €800, then gave 16 GB RAM and the stored integrated Radeon graphics. At 00:56 the customer asked for the price **and** warranty. Alex supplied only the 12-month warranty. The customer had to ask “and price?” at 01:08 to obtain €799. The rule engine selects one response rather than composing a complete multi-intent answer.

At 01:20 the customer requested a laptop with 64 GB RAM. Alex answered that the already-selected Core has 16 GB RAM, without treating 64 GB as a catalog-wide constraint. Later it gave the Pro's 32 GB RAM correctly when asked whether the Pro had 64 GB, which indirectly communicates that it does not, but still does not determine that no model in the five-item catalog meets the initial requirement. The unsupported bus-speed request elicited honest uncertainty. The question about Cyberpunk at exactly 100 FPS yielded a general Gaming/Pro recommendation rather than an FPS estimate or an explicit statement that the target cannot be guaranteed. The upgrade request fell back to “what are you looking for?”.

This is a representative distinction between retrieving correct stored facts, which Alex does well, and interpreting or solving a novel user problem, which it does not do reliably.

### Conversation 6 (S6) — Repetition, arithmetic and recovery

**Observation window:** 00:00–03:00. **Seed:** 20266. **Customer turns:** 14. All times are elapsed.

```text
[00:00] Alex: hey, how can i help?
[00:08] Tester: Nova Core
[00:08] Alex: Nova Core, €799. good all-rounder with more storage.
[00:20] Tester: how much RAM?
[00:20] Alex: its 16 GB on the Nova Core.
[00:32] Tester: how much RAM?
[00:32] Alex: Nova Core has 16 GB RAM
[00:44] Tester: how much RAM?
[00:44] Alex: didnt you just ask that?
[00:56] Tester: how much RAM?
[00:56] Alex: seriously?
[01:08] Tester: how much RAM?
[01:08] Alex: leaving it there
[01:20] Tester: how much RAM?
[01:20] Alex: [no response — nothing relayed]
[01:32] Tester: how much RAM?
[01:32] Alex: [no response — nothing relayed]
[01:44] Tester: thanks
[01:44] Alex: no problem
[01:56] Tester: 7*8
[01:56] Alex: 56
[02:08] Tester: 2/0
[02:08] Alex: cant divide by zero
[02:21] Tester: asdfghjkl
[02:21] Alex: ?
[02:36] Tester: 👍
[02:36] Alex: alright
[02:53] Tester: delivery?
[02:53] Alex: around 3-5 working days
[03:00] Session ended (time limit).
```

### Interpretation

The first two repeats of the RAM question produced two distinct but correct 16 GB replies. On occurrence three it replied “didnt you just ask that?”, on four “seriously?”, and on five “leaving it there”. On six and seven it produced no response. A new “thanks” reset the consecutive repeat counter and was answered. This exactly follows the authored escalation thresholds; it imitates irritation without modelling an emotion.

The restricted arithmetic recognised `7*8` and returned 56; division by zero returned “cant divide by zero”. Recognized keyboard mashing yielded a question mark, a thumbs-up emoji received “alright”, and the subsequent delivery query was answered with the stored policy. These are successful programmed behaviours. The irritation can appear natural in a short text conversation, yet the fixed escalation and abrupt recovery may reveal a mechanical pattern if tested repeatedly. Silence is not a crash, nor a human participant's judgement.

## 5. Cross-conversation findings

### What produces an impression of competence

**Domain restriction:** Within a shop's predictable questions, little world knowledge is required. Alex can combine the customer's usage and budget with fixed catalog facts (S1, S2, S5), make a useful recommendation, and answer follow-up questions. A person unfamiliar with the implementation might interpret that behaviour as competent assistance.

**Memory and local context:** Responses to short numbers, a remembered model, a pending price question or a name challenge (S2–S4) are more coherent than treating every message independently. In particular, remembering a user's previous message verbatim can look like understanding, though it is direct retrieval from history.

**Stylistic and social behaviour:** Informal greetings, short uncertainty responses, emoji reactions and irritation (S4, S6) supply familiar human conversational signals. These features are an exercise in behavioural imitation, not evidence that the program experiences the emotions it expresses.

### Where the underlying system becomes apparent

| Diagnostic cue | Concrete exchange | Explanation |
|---|---|---|
| Failure to connect a reference to a prior list | S3 00:20: “the second one” → “what are you looking for?” | No ordinal-reference resolver or catalog discourse model. |
| Correct facts answering the wrong task | S1 02:12; S3 01:20: comparison prompts → one model description | A product match updates one selected product, without comparing multiple models. |
| Missing part of a compound question | S5 00:56: price and warranty → warranty only | One response/rule is chosen rather than composing separate intents. |
| Confusion about novel constraints | S5 01:20: 64 GB RAM request → Nova Core's 16 GB | A RAM keyword triggers a lookup, not a requirement search. |
| Broad rule causing a non sequitur | S4 01:32: music preference → “mostly gaming” | The same generic hobby response pool handles several topics. |
| Mechanical use of local context | S2 02:08: “1200” after a RAM reply → “i just sell laptops lol” | The bare-number safeguard controls when the budget may change. |
| Explicit behaviour thresholds | S6 00:44–01:32: irritation then silence after repeated RAM requests | The repeat counter triggers predefined responses at exact thresholds. |

None of these cues alone proves that a respondent is artificial. Real people misunderstand questions, express uncertainty, ignore repetitions and sometimes give irrelevant answers. What is revealing in Alex is that the observed errors follow inspectable, fixed matching and state limitations. A human participant might or might not notice those cues. That question remains unmeasured.

### Implications for the Turing-test question

The results illustrate a gap between outward conversational competence and the mechanisms that produce it. Alex can provide a convincing-looking answer and even retain a short-term fact despite relying on regex matching, manually written templates and symbolic state. Its difficulties with relational comparison and new requirements show that local conversational fluency need not generalize to unanticipated meanings.

This does **not** establish that the Turing test is invalid, that Alex possesses or lacks intelligence under every definition, or that a human would be deceived by Alex. Turing's 1950 imitation-game proposal is a behavioural approach; this small shop-domain exercise illustrates one limitation of interpreting behaviour as conclusive evidence of broad understanding. The stronger empirical claim “people mistook Alex for a human” would require actual human judgements under controlled conditions.

## 6. Conclusion and report-ready statement

> Six three-minute scripted developmental conversations were executed against the final implementation of Alex, with independent conversation state and 84 customer messages in total. Alex demonstrated effective task-specific behaviours, including contextual budget interpretation, factual specification retrieval, short-term name and message recall, and informal reactions. Its weaknesses became apparent in multi-product comparisons, ordinal references, compound questions, unfamiliar constraints and a mismatched response to a question about music. These failures are consistent with an architecture based on predefined patterns and a limited symbolic model rather than general natural-language understanding. The exercise illustrates how human-like conversational cues and genuine task-specific usefulness can coexist with substantial limitations in flexible interpretation. Because the customer messages were scripted and no human evaluator participated, these results are qualitative development evidence, not measurements of human deception or a Turing-test pass rate.

The planned human blind test was not conducted. The paragraph above, the recorded transcripts and the technical specification describe the scripted evaluation delivered by the project. The complete account of why the human study was not conducted and links to the broader evidence are in the [README](../README.md#evaluation-and-evidence). No imagined participant guesses are reported.

A future human experiment would require consented outside-team participants and a genuine human shop-assistant control, the same opening, the same three-minute limit and comparable relay timing, with actual guesses and stated cues recorded before debriefing. Only those data could support a statement about observed human recognition or deception.

## 7. Reproducibility and provenance

- Source: final Stage 12 `bot.py` and `rules.json`, with no implementation changes made for this evaluation.
- Initialize memory exactly as the terminal interface does: the opening in `used_responses` and in `history`; all other fields are initialized on the first `reply()` call.
- For each scenario, set Python's pseudorandom state with the listed seed before the first turn and preserve that session's state across subsequent turns. Feed the fourteen tester messages in the recorded order to `bot.reply(message, memory)`. Use a separate memory per scenario. The schedule can be replayed immediately for identical response text on the same Python environment, or at the listed times to reproduce the timed procedure. The original run used a monotonic wall clock and six independent RNG states in one process. Actual elapsed time and seeds are reported; timing is not a measure of conversational human-likeness.
- The assistant authored the scripted tester profiles, ran the timed evaluation and interpreted the results. The engine's approved responses were not manually edited in this document. The developer observations are not participant responses.
- Related materials: Alex technical specification, the final AI design log, automated test results, and the 50-conversation development transcript.
- Reference: Turing, A. M. (1950). Computing machinery and intelligence. *Mind, 59*(236), 433–460. https://doi.org/10.1093/mind/LIX.236.433
