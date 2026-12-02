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

## 本地 Kaggle 接入和验证工具

本分支整合远程训练代码与本地接入工具。`agent/main.py` 保留项目入口，
`agent/random_policy.py` 保留原本地随机基线。训练方法和策略逻辑未因合并改变。

Windows PowerShell 初始化：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\kaggle.ps1 competitions download -p data/raw --unzip
.\.venv\Scripts\python.exe tools\prepare_local.py
```

`prepare_local.py` 将已下载的官方 SDK 复制到本地 `sdk/cg/`，并在缺少
`agent/deck.csv` 时复制示例牌组；已有牌组不会被覆盖。这些资产不由 Git 跟踪。
Kaggle 凭据保留在用户目录 `.kaggle/access_token`，不要复制到项目。
`requirements.lock.txt` 记录本机完整依赖，精确复现时可用该文件安装。

`kaggle.ps1` 使用项目隔离环境，并从 `competition.json` 设置默认比赛：

```powershell
.\kaggle.ps1 competitions files
.\kaggle.ps1 competitions submissions
.\kaggle.ps1 competitions pages --page-name rules --content
.\kaggle.ps1 competitions leaderboard --show
```

运行测试、项目策略和随机策略的完整对局检查：

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe tools\smoke.py --games 3 --policy project
.\.venv\Scripts\python.exe tools\smoke.py --games 3 --policy random
```

结果保存在 `runs/smoke-project.json` 或 `runs/smoke-random.json`。
测试检查每次选择的数量、索引及去重要求；Python 种子不控制原生引擎的洗牌。

PowerShell 下运行远程项目原有训练入口：

```powershell
$env:PYTHONPATH = 'sdk;agent'
.\.venv\Scripts\python.exe experiments\train.py --games 100 --eval-games 20
```

打包默认项目策略，或保留随机基线的打包方式：

```powershell
.\.venv\Scripts\python.exe tools\package.py
.\.venv\Scripts\python.exe tools\package.py --policy random
```

产物分别是 `artifacts/project.tar.gz` 和 `artifacts/random.tar.gz`，
另有文件清单、SHA256 等元数据。项目包包含 `main.py`、策略依赖、
官方 SDK 和牌组；随机包仅需入口与牌组。打包采用明确文件清单，不包含凭据。
官方资产仅用于提交给比赛，不公开上传到 GitHub。
目前打包不包含训练检查点，默认项目包使用后备策略；训练权重仍需显式配置和验证。
这些工具不会自动提交 Kaggle，也尚未证明线上运行或竞争强度。

开发状态和验证范围见 `STATUS.md`。比赛当前标注每日最多 5 次提交，最近 2 次活跃，
实际以最新官方规则为准。模型产物默认忽略是为了控制仓库体积，不代表规则禁止公开自训练权重。
