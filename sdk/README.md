# Local competition simulator

`cg/` is the simulator binding and native libraries supplied with the
competition's sample submission in `data/sample_submission/`. The engine is
competition-use only; see `LICENSE.txt` and the engine README in
`data/ptcg_engine_playground/` for its terms. Do not republish the SDK.

Run a bounded self-play smoke test from the project root:

```sh
PYTHONPATH=sdk:agent python -B sdk/smoke_test.py
```

The script reports whether the battle finished or reached its step limit. The
current policy is a placeholder, so a complete game is not guaranteed. The
official API documentation is at https://matsuoinstitute.github.io/cabt/.
