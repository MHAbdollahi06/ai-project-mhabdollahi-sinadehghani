# Alex — Technical specification and project handover

**Project:** Module 1 — ELIZA-style chatbot and the limitations of behavioural tests of intelligence  
**Implementation:** Alex, final personalized version (Stage 12)  
**Purpose of this document:** Explain the chatbot to a teammate and provide technical material for the project report.

## 1. Overview and project motivation

Alex is a deliberately small, rule-based chatbot that plays the role of a casual employee in a fictional laptop shop. Its purpose is to demonstrate how recognizable conversational behaviour can be generated without a general language model, broad understanding of the world or machine learning.

The project is inspired by the imitation game proposed by Alan Turing (1950) and by Joseph Weizenbaum's ELIZA (1966). A text-based interaction can give an impression of intelligence when a program answers appropriately, remembers details and behaves in a socially recognizable way. Alex makes the mechanisms behind that impression inspectable: nearly everything it says is a predefined string or a template filled using data from the input, the conversation state or the fictional catalog.

Our aim is not to build a perfect replacement for a human shop employee. The narrower and more useful aim is to examine how convincingly a simple system can perform a limited role, and where that impression breaks down. A convincing reply in a particular conversation is not, on its own, evidence of general reasoning or semantic understanding.

## 2. Scope and persona

| Property | Specification |
|---|---|
| Name | Alex |
| Age | 23 (fictional persona) |
| Profession | Part-time laptop-shop assistant answering customer chat messages |
| Personality | Relaxed, friendly, informal, sometimes sarcastic or irritated |
| Hobbies in the persona | Gaming and tinkering with PCs |
| Language | English; limited tolerance for informal writing, spelling mistakes and incomplete sentences |
| Domain | Shopping for one of five fictional laptop models; prices, specifications, recommendations and shop policies |
| Input/output | Text in a local terminal; intended to be relayed manually through a messaging app during the experiment |
| Opening | `hey, how can i help?` |
| Design principle | Short, natural responses; admit uncertainty rather than invent technical facts |
| Intended deployment | Local educational experiment only; not a real shop, salesperson, technical expert or commercial advice service |

A shopping assistant was chosen over a more open-ended Socratic character because the shop has a clear subject matter and a small set of facts. A human working in a shop can reasonably redirect unrelated questions towards their job. This makes limited knowledge less conspicuous without requiring an extensive rule base.

The team chose a multi-product catalog rather than a single-product assistant because recommending a model according to purpose and budget creates a more realistic conversational task. Alex does not negotiate prices, execute purchases, offer live inventory information, perform web research or answer arbitrary questions.

The personality is authored rather than learned. Informal capitalization, contractions, occasional misspellings in the approved replies, short acknowledgments and humour are deliberate stylistic choices. No artificial typing delays, randomly injected typos or multi-message splitting have been implemented. During a real blind test, human operators, rather than the program, can handle message timing and relay.

## 3. Implementation specification

| Component | Purpose | Physical lines |
|---|---|---:|
| `bot.py` | Rule engine, input processing, state management, recommendation, rendering and special inputs | 210 |
| `chat.py` | Local terminal interface and session initialization | 19 |
| `rules.json` | Editable knowledge base, catalog, policies, rule priorities, templates and persona responses | 85 |
| **Total runtime** | Python plus JSON | **314** |

Python 3.11+ is recommended. Only standard-library modules are used: `json`, `re`, `random`, `unicodedata`, `difflib` and `pathlib`. No LLM, pretrained language model, network connection or API key is required. There is no model training, external database, persistent user profile or runtime transcript writer.

The final JSON contains 49 matching rules, seven purpose-to-product recommendation groups, eight emoji reaction groups, 14 words in the fuzzy-matching vocabulary and 10 generic fallback responses. There are 173 authored dialogue/template entries when counted with repeated entries, the opening, fallback and exhausted replies, clarification questions, recommendation and repetition templates, emoji replies, rule and missing-memory replies, and product pitches/battery descriptions (not counting fixed policy facts or hardcoded numerical/exceptional outputs). This is a count of configured entries, not 173 distinct utterances: rendered templates can produce many different strings, and some rules share templates.

The preferred early code-size target was around 100–200 lines, with flexibility for useful features; the final project has 229 Python lines and 85 JSON lines. The extra size comes from agreed state handling, product recommendation and defensive edge cases, not from a language model. Tests, documentation and development scripts are separate from runtime.

### Running Alex

Extract the complete project into one folder and open a terminal there:

```sh
python chat.py
```

Type messages at the prompt. Type `/quit` to exit. Restart the program for each independent conversation. If the interface displays `[No response — do not relay anything]`, this is an instruction for the operator: the bot returned an empty string, so no message should be sent to the participant.

For testing and reproducing the project's development transcripts:

```sh
python -m unittest discover -s tests -v
python -m tests.playtest
python -m tests.playtest_50 > playtest-transcripts-50.generated.txt
```

The role of `test_bot.py` is verification, not response generation. `playtest.py` and `playtest_50.py` are scripted customers that invoke the actual engine; the standalone chatbot does not import these files.

## 4. Agent architecture

Alex is best described as an **enhanced ELIZA-style, stateful rule-based agent**, or a restricted model-based reflex agent in the terminology of the AI course. In contrast with a simple reflex agent that bases each response solely on the current percept, Alex maintains an internal symbolic state of relevant facts about the conversation. Rules consult this state to choose a response. Its model is a small explicit dialogue state and a fixed product catalog, not a learned world model.

**Processing pipeline**

```text
User message
    |
    v
Preserve original text; normalize text; identify special inputs
    |
    +--> Exceptional input or repeated message --> Special response
    |
    v
Contextual budget interpretation
    |
    v
Regex matching --> limited typo correction if needed
    |
    v
Rank matching rules by static priority
    |
    v
Update captured facts and pending dialogue state
    |
    v
Ask for missing facts OR recommend/look up a product OR select persona reply
    |
    v
Fill template fields and choose an unused response
    |
    +--> Other matching rules / generic fallbacks / eventual silence
    |
    v
Append original input and response to bounded history; return text
```

### 4.1 Input normalization and matching

`normalize()` lowercases text, standardizes curly apostrophes, expands selected contractions, collapses whitespace, removes trailing sentence punctuation and joins the common spelling `lap top` into `laptop`. Matching uses the normalized message, but history retains the original user text. `strip_emojis()` removes selected Unicode symbols from text matching; emoji-only inputs take a special response path.

Regular expressions recognize input patterns rather than whole memorized sentences. For example, the name rule recognizes phrases such as `my name is Jordan` or `call me Jordan` and captures the name. Word boundaries avoid some accidental substring matches. `reflect()` can reverse basic pronouns in captured fragments: `my laptop` becomes `your laptop`, and `your store` becomes `my store`.

If no rule matches, or only the very general unknown-question rule matches, a secondary pass uses `difflib.get_close_matches()` with a threshold of 0.82 against the small vocabulary. Only a unique close match for a word of at least four letters is substituted. For example, suitable misspellings of laptop, computer or programming may be recovered. This is a limited heuristic: it is not grammar correction and may miss or incorrectly correct words.

### 4.2 Rules and conflict resolution

Each rule specifies an ID, regex pattern, priority and response pool, with optional properties:

```json
{
  "id": "learn_name",
  "priority": 110,
  "pattern": "\\b(?:my name is|call me) ([a-z][a-z'-]{0,29})\\b",
  "replies": ["nice to meet you {name}", "hey {name} :)"],
  "remember": "name"
}
```

A high-priority specification, identity or policy rule can outrank a general shopping rule. Multiple rules may match the same input. Matching rules are sorted by a static priority score; the function `score()` allows later changes, but **no adaptive scoring or contextual bonus was added**. Context-dependent matching instead uses fields such as `when_awaiting`. The engine tries another matching rule if the preferred rule has no available renderable response. Broad overlapping patterns are a known source of errors.

### 4.3 Memory and dialogue state

| State field | Purpose |
|---|---|
| `facts.name` | Captured customer name (normalized lowercase) |
| `facts.usage` | One recognized main purpose |
| `facts.budget` | Integer euro budget when recognized |
| `facts.product` | One selected model identifier |
| `awaiting` | Expected missing field (purpose, budget or product) |
| `pending_spec` | The unanswered specification rule while awaiting a model |
| `history` | Up to 20 recent message entries (approximately ten exchanges); stores original user text and Alex's replies |
| `used_responses` | Set of rendered replies already selected in that session |
| `last_message`, `repeat_count`, `turn`, `last_rule` | Consecutive repetition tracking and lightweight conversation context |

The structured facts persist during the chat independently of the bounded history. A new named introduction can replace the earlier name. A raw-message recall prompt retrieves the previous user message exactly, subject to the retained history. It does not retrieve the previous message by semantic relevance. No state persists across program restarts.

When the budget is missing, a lone number can be recognized as the answer to a budget question. An immediate bare-number correction is accepted only after certain budget-setting rules and with a known budget. Short correction phrases are recognized in recent shopping context. Numbers following unrelated specification replies should not normally update the budget. The heuristic is still ambiguous for numbers in a recent budget exchange.

### 4.4 Recommendation and specification handling

Each recognized purpose maps to an ordered list of suitable products. `recommend()` filters this list for prices no greater than the stored budget, then selects the first affordable preferred model. If none is affordable, it chooses the cheapest suitable model and explicitly signals the budget problem. It does **not** automatically recommend the highest-priced product or optimize over arbitrary new requirements.

For example, programming with a €800 budget selects Nova Core (€799), gaming with €1100 selects Nova Gaming (€999), and gaming with €600 returns Nova Gaming as an over-budget option. These are outputs of the authored suitability rules, not expert evaluations based on measured benchmarks.

An early request for RAM with no selected model prompts Alex to ask which model the customer means. On a model-selection answer, the pending specification can be rendered. Subsequent requests for storage or price may use the remembered model. A new conflicting topic can clear the pending question.

## 5. Fictional catalog and policies

| Model | Price | Processor | RAM | Storage | Graphics | Screen | Weight | Intended positioning |
|---|---:|---|---|---|---|---|---:|---|
| Nova Air | €499 | Intel Core i3 | 8 GB | 512 GB SSD | Integrated graphics | 14-inch | 1.4 kg | Basic work, studying and browsing |
| Nova Slim | €699 | AMD Ryzen 5 | 16 GB | 512 GB SSD | Integrated Radeon | 14-inch | 1.15 kg | Portability and battery-focused use |
| Nova Core | €799 | AMD Ryzen 5 | 16 GB | 1 TB SSD | Integrated Radeon | 15.6-inch | 1.7 kg | Programming, multitasking and light gaming |
| Nova Gaming | €999 | AMD Ryzen 7 | 16 GB | 1 TB SSD | NVIDIA RTX 4050 | 15.6-inch | 2.25 kg | Gaming and some editing |
| Nova Pro | €1299 | AMD Ryzen 7 | 32 GB | 1 TB SSD | NVIDIA RTX 4060 | 16-inch | 2.35 kg | Heavier gaming and workloads |

All products are fictional teaching data. No exact battery runtimes, refresh rates, measured FPS or benchmarks are available. The shop policies are: all five models in stock; a 12-month store warranty; delivery in 3–5 working days; Windows 11 preinstalled with Linux as an option; fixed prices; and a 14-day return period for unused products. They are not real retail commitments or a statement of applicable consumer law.

## 6. Conversational features and exceptional inputs

| Feature | Actual behaviour |
|---|---|
| Reply variation | Selects randomly from renderable, unused authored replies; identical rendered strings normally cannot repeat within a chat. |
| Template filling | Inserts captured/reflected text, memory fields and catalog or policy data. Missing required fields prevent rendering or trigger configured missing-memory responses. |
| Informal style | Personal responses, greetings, thanks, goodbyes, compliments, insults, uncertainty and persona-specific bot-accusation responses. |
| Reaction to repetition | First two consecutive occurrences use ordinary logic; third acknowledges repetition, fourth shows irritation, fifth uses a closing remark, sixth and later produce silence until a different message arrives. |
| Fallback | Short clarification or redirection, then one exhausted-pool reply; eventually silence if no unused option remains. |
| Emojis | Recognized emoji-only groups cover approval, disapproval, positive expressions, laughter, sadness, anger, doubt and affection. Unknown emoji-only messages return `?`. |
| Empty or recognized keyboard mashing | Returns `?`. Not every possible nonsense string is detected as gibberish. |
| Long input | More than 500 characters returns `TL;DR`. |
| Small arithmetic | Recognizes standalone expressions with two integers (up to five digits per operand) and +, -, multiplication or division; handles zero division and approximate fractional answers. It does not execute arbitrary expressions or code. |
| Dollar amounts | Recognizes common dollar formats/misspellings and asks for euros; does not convert currency or intentionally store the dollar amount as a euro budget. |
| Vague budget | Short phrases such as `low` or `little` prompt clarification when the engine is awaiting a budget. |
| Unsupported technical terminology | Some explicit terms, such as memory-controller bandwidth and refresh rate, produce uncertainty rather than invented specifications. |

Some fixed special-case replies (`?`, `TL;DR`, division-by-zero and some arithmetic answers) are deliberate exceptions to the normal deduplication mechanism. The used-response set is not reset when a topic changes, so even a sensible reply may become unavailable later in a long chat.

## 7. Relationship to the original ELIZA

Weizenbaum's original 1966 ELIZA was a general script-driven system. Its famous DOCTOR script imitated aspects of a nondirective psychotherapist. The original paper describes keyword ranks, decomposition and reassembly rules, script editing, response transformations and fallback mechanisms. Importantly, it also describes a limited MEMORY mechanism: selected transformed material could be retained and used when no relevant keyword appeared. Therefore, it is inaccurate to say that original ELIZA had no memory, no variation or no modularity.

| Aspect | Original ELIZA / DOCTOR (1966) | Alex (this project) |
|---|---|---|
| Core mechanism | Keyword-triggered decomposition/reassembly transformations | Python regex matching, static priorities, templates and fallback |
| Script separation | External script defines conversational behaviour | JSON separates editable persona, rules and domain data from Python engine |
| Typical role | DOCTOR adopts a therapist-like conversational stance; ELIZA itself is scriptable | Casual laptop-shop assistant with a defined catalog and persona |
| Context | Limited context from the current input and retained transformed material | Explicit named facts, recent raw-message history and expected-answer state |
| Knowledge and tasks | The DOCTOR script chiefly redirects and transforms conversation; not a laptop decision system | Structured product facts, lookup, suitability lists, integer budget filtering and corrections |
| Input and dialogue supports | Keyword/decomposition matching, transformations, response alternatives and memory-based fallback | Adds secondary fuzzy spelling recovery, conditional state gates, direct factual recall and user-defined irritation |
| Special input interfaces | Historical text-oriented system as described in the 1966 paper | Emoji reaction groups, restricted arithmetic, numeric currency guards and input-length handling |
| Selection behaviour | Ranked keywords with alternative transformations; memory mechanism described separately | Unused rendered reply pool plus explicit consecutive repetition thresholds and silence |
| Learning and understanding | Not a general learned language-understanding system | Not a general learned language-understanding system |

Alex's novelty **within the project** is the combination of explicit structured conversation state, domain-specific decision logic and narrowly authored social behaviour. Regex, script separation, response variation and pronoun reflection are continuations of ELIZA-style ideas, not inventions unique to Alex. Likewise, the difference between the two systems should not be mistaken for a claim that Alex is universally more capable than the original program.

## 8. Known limitations and why they matter

1. **One model at a time:** a comparison involving two laptops may capture only the first matching product. An ordinal phrase such as `the second one` does not reliably resolve to a catalog entry.
2. **No open-ended understanding:** a question about a novel requirement or an unfamiliar technology may trigger a superficial answer from an overlapping keyword rather than an appropriate answer.
3. **Multiple questions:** a combined price and warranty request may receive only one answer, according to rule priority and ordering.
4. **Context is narrow:** name, purpose, budget and selected product are fixed fields; there is no general representation of relationships, preferences, events or beliefs. A request for 64 GB RAM does not initiate a true constraint satisfaction process across the entire catalog.
5. **Negation and ambiguity:** basic negations and numeric corrections have safeguards, but varied grammar, indirect references and several conflicting intentions can exceed the heuristics.
6. **Finite authored responses:** short generic responses, formulaic phrasing, irrelevant matches and eventual pool exhaustion can expose the program. Human-like style is not proof of reasoning.
7. **No real purchasing capability:** Alex cannot verify information online, place orders, test software, negotiate or contact staff.

These limitations were not inserted as artificial failures; they arise from the deliberately restricted architecture. We chose not to add a general comparison engine, ordinal resolution, multi-intent parser or constraint solver merely to handle every observed exception. They are useful for discussing the distinction between performance on familiar inputs and more general understanding.

## 9. Development status and team guidance

The student made the major design decisions through the AI-assisted project discussion and reviewed ten batches of response personalization before approving them. ChatGPT generated and revised the implementation. The chronological AI log records these decisions and the assistance provided. The fictional catalog details, exact typo threshold and internal state conventions include AI-authored implementation choices. Do not claim the student independently wrote all code.

At final delivery, 53/53 unit tests passed; the suite also passed under 20 different random seeds. Sixteen short and fifty extended scripted development conversations (347 total user messages) were replayed against the final engine, with no observed change to recorded non-response-text state, rule selection or silence decisions compared with Stage 11. These are test outcomes, not human-recognition accuracy or proof of intelligence.

For the report, explain the model-based reflex architecture, exhibit actual successful and failing messages, and connect them to the rule or state mechanism. The planned human blind test was not conducted; see the [README](../README.md#evaluation-and-evidence) for the reasons and the [six timed conversations and evaluation](Alex-Six-Timed-Conversations-and-Evaluation.md) for the delivered qualitative evaluation. Human judgement data is absent. A future study would require consenting participants and a comparable human control condition.

## References

- Turing, A. M. (1950). Computing machinery and intelligence. *Mind, 59*(236), 433–460. https://doi.org/10.1093/mind/LIX.236.433
- Weizenbaum, J. (1966). ELIZA—A computer program for the study of natural language communication between man and machine. *Communications of the ACM, 9*(1), 36–45. https://doi.org/10.1145/365153.365168. Original article copy: https://logic.stanford.edu/complaw/readings/eliza.pdf (particularly the script, keyword hierarchy and MEMORY discussion).
- Project materials: final `bot.py`, `chat.py`, `rules.json`, `AI_LOG.md`, `README.md`, `QA-summary.md`, and the reproducible development tests packaged with Alex.
