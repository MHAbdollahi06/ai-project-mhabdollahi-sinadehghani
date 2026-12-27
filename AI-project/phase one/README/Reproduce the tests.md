# Reproduce the tests

From this repository folder:

```sh
python -m unittest discover -s tests -v
python -m tests.playtest
python -m tests.playtest_50
python -m tests.timed_eval
```

The two playtest modules run fixed customer messages through the actual bot.
The timed evaluation runs six independent 180-second scripted sessions
concurrently and writes `timed_results.generated.json` at the repository root.
It takes about three minutes. The original captured results in `evidence/`
are not overwritten by these commands. If saving output from the other
playtests, use a new file, e.g.:

```sh
python -m tests.playtest_50 > playtest-transcripts-50.generated.txt
```

See the [technical specification](../docs/Alex-Specification.md) and
[AI log](../AI_LOG.md) for the architecture, historical comparison with ELIZA,
design decisions, and authorship/assistance record.
