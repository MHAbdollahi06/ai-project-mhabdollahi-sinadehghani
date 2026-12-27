# Features and limitations

Alex uses regex matching, static priorities, limited fuzzy spelling recovery,
short-term structured and raw-message memory, template rendering, response
variation, and a five-model laptop recommendation system based on use and
budget. It handles some emojis, simple arithmetic, special inputs and
consecutive repetitions.

It cannot reliably compare multiple products, resolve ordinal references,
combine several questions or reason about novel requirements. These genuine
limitations are part of the project's motivation.

The runtime is 210 lines of `bot.py`, 19 of `chat.py` and 85 of `rules.json`
(314 physical lines total). All dialogue and runtime files are unchanged from
the final personalized version.

