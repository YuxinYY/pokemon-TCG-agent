# PTCG AI Battle Challenge Playground

本地开发目录，对应比赛：
https://www.kaggle.com/competitions/the-pokemon-company-ptcg-ai-battle-challenge-playground

## 环境和凭据

Python 3.12，依赖安装在 `.venv`，版本记录在 `requirements.txt`。
Kaggle 凭据保留在用户目录 `.kaggle/access_token`，不复制到项目。
`.gitignore` 排除凭据、下载资料、运行产物和第三方源码。
官方 SDK 的 `sdk/cg/` 和 `agent/deck.csv` 也保留为本地文件；
牌组可从官方示例复制，勿把它们加入公开仓库。
模型产物默认忽略是为了控制仓库体积，不代表比赛规则禁止公开自训练权重。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Kaggle 操作

`kaggle.ps1` 使用项目内 CLI，并从 `competition.json` 设置默认比赛。

```powershell
.\kaggle.ps1 competitions files
.\kaggle.ps1 competitions submissions
.\kaggle.ps1 competitions pages --page-name rules --content
.\kaggle.ps1 competitions download -p data/raw
.\kaggle.ps1 competitions leaderboard --show
```

代码以本地为主版本。每次正式提交应保留代码版本、提交文件 SHA256、
提交编号、时间、验证结果和得分。比赛当前标注每日最多 5 次提交，
最近 2 次提交活跃；实际以最新官方规则为准。

本项目不默认公开上传代码或比赛卡牌资料，也不默认使用付费算力。

## 官方参考

- 模拟器文档：https://matsuoinstitute.github.io/cabt/
- 环境源码：https://github.com/Kaggle/kaggle-environments/tree/master/kaggle_environments/envs/cabt
- CLI 文档：https://github.com/Kaggle/kaggle-cli/tree/main/docs

连接验证和模拟器搭建的当前结果见 `STATUS.md`。

## 本地基线和验证

`agent/main.py` 是随机合法动作基线，牌组取自官方示例，尚未训练。
官方 SDK 直接从 `data/raw/sample_submission/sample_submission/sample_submission/cg`
加载；其 Windows DLL 可用于本机测试，无须安装 WSL 或 Docker。

```powershell
.\.venv\Scripts\python.exe tools\smoke.py --games 3
.\.venv\Scripts\python.exe tools\package.py
```

测试记录写入 `runs/smoke.json`，提交包写入 `artifacts/baseline.tar.gz`，
并生成 SHA256 元数据。打包采用明确文件列表，当前仅包含顶层
`main.py` 和 `deck.csv`。没有自动上传；后续需先开发和评估策略。

`requirements.lock.txt` 记录当前完整依赖版本，复现时可使用该文件安装。
