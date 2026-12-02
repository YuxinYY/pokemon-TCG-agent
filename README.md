# pokemon-TCG-agent

Obtain the competition files from the [Kaggle data page](https://www.kaggle.com/competitions/the-pokemon-company-ptcg-ai-battle-challenge-playground/data)
after accepting the rules. Place the provided sample submission's `cg/` directory
in `sdk/cg/` and a valid 60-card deck at `agent/deck.csv`. These competition
assets are ignored by Git and must be kept local. The commands below require them.

The agent supports an optional local Qwen3 0.6B model via Ollama. Install Ollama,
start its server, and run `ollama pull qwen3:0.6b`. To try a local game:

```sh
PTCG_USE_LLM=1 PYTHONPATH=sdk:agent python -B experiments/smoke_test.py
```

Without `PTCG_USE_LLM=1`, or if the model fails or gives invalid indices, the
agent uses a simple deterministic fallback. `.env.example` documents optional
settings; to use it, copy it to `.env` and export its settings in your shell.
No API key is needed. Do not include `.env` in submissions.

The Ollama approach is for local experimentation: the competition submission
size limit is 197.7 MiB and its runtime has not been verified to provide Ollama
or model weights. The model therefore is not included in a submission, and this
agent has not yet been validated on Kaggle. The fallback is a basic starting
point, not a trained competitive strategy.

## Train a small policy

The training pipeline learns a compact linear policy from simulated games; it
does **not** fine-tune Qwen. Each game pits the learner against the deterministic
baseline using the sample deck, alternating seats. For selections requiring one
choice, the learner samples from a softmax over action-type and selection-context
features. A REINFORCE update increases or decreases the probability of sampled
choices using the final win (+1), loss (-1), or draw (0) reward. Other selections
use the baseline. Games reaching the step limit are excluded from updates.

From the project root, train 100 games and evaluate 20 greedy-policy games:

```sh
PYTHONPATH=sdk:agent python -B experiments/train.py --games 100 --eval-games 20
```

This saves `models/policy.json` and reports wins, losses, draws and truncated
games against the baseline. Resume with `--resume`; use `--checkpoint PATH` to
choose a different checkpoint and `--seed`, `--learning-rate` or `--max-steps`
to change training settings. The seed controls policy sampling, not simulator
randomness. Evaluation uses new games and does not update weights. Small samples
and a single baseline do not establish competitive strength.

Use the trained policy in the local smoke test with:

```sh
PTCG_CHECKPOINT=models/policy.json PYTHONPATH=sdk:agent python -B experiments/smoke_test.py
```

The checkpoint takes precedence over Qwen for single-choice decisions; other
decisions use Qwen if enabled, otherwise the baseline. Checkpoints in `models/`
are ignored by Git. For a submission, explicitly package a checkpoint with the
agent and configure its path; the competition environment has not been tested.
