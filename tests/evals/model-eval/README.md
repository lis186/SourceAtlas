# model-eval — 指令是否還比「直接問模型」更好？

這套 harness 回答一個問題：**在目前的模型上，SourceAtlas 的指令比裸模型多給了什麼？** 每次換模型、每次改寫指令都要重跑。它源自 2026-09 的 v3 改寫實驗（原始紀錄：`~/dev/sourceatlas2/dev-notes/2026-09/2026-09-29-skill-eval-and-slim-rewrite-implementation.md`，未進版控），2026-12 搬進這裡並修了一個會讓結果失真的 bug。

與 `tests/evals/fact-check.sh` 的分工：fact-check 檢查**輸出格式與聲明是否存在**；model-eval 檢查**答案有沒有用**（對照預先建好的 rubric，盲測裁判）。

## 設計

| 項目 | 內容 |
|---|---|
| Repos | 5 個公開 repo，pin 在 `setup.sh` 的 SHA。train：umami (TS)、fastapi (Py)；test：Swiftfin (Swift)、AntennaPod (Kotlin)；**holdout：miniflux (Go)，改指令時不准看** |
| Tasks | `tasks.py`：每個 repo × overview/pattern/flow/impact/history（+4 個 deps）= 29 題 |
| 條件 | `casual`＝開發者實際會打的一句話；`base`＝寫得很完整的手寫需求；`<任意名稱>:cmd`＝安裝指定指令目錄後用 `/atlas.<cmd>` 一行呼叫 |
| Rubric | `rubrics/`：Opus 在**任何答案出現前**從詳細需求建立，8–13 條加權事實附 `path:line`。`rubrics_alt/`：只從 casual 問題建立，用來檢查結論是否只是 rubric 循環論證 |
| 裁判 | `judge.sh`：Opus 5.5、乾淨 context、看不到條件名稱（品牌行先剝掉），對 rubric 逐條打分並實際讀 code 驗證答案 ≥6 條聲明 |
| 機械檢查 | `cite.py`：`path:line` 是否存在且行號在範圍內（不檢查該行是否支持聲明） |

## 用法

```bash
cd tests/evals/model-eval
./setup.sh mycmds /abs/path/to/dir-with-atlas.*.md     # 要測的指令
./setup.sh casual none                                  # 裸模型條件（casual / base 都要先建 worktree）
T=umami-flow,fastapi-pattern,Swiftfin-impact,AntennaPod-overview,miniflux-history,fastapi-deps   # 6 題快速子集
python3 batch.py mycmds:claude-sonnet-5-5:cmd,casual:claude-sonnet-5-5:casual 2 $T 6
python3 compare.py                                      # 預設讀 judge/
```

條件規格是 `名稱:模型:模式`，模式為 `cmd` / `casual` / `base`。`casual` 與 `base` 條件的 worktree 用 `setup.sh <名稱> none` 建立。成本參考（2026-12）：Sonnet 每 run 約 $0.2–0.3，Opus 裁判每次約 $0.5。

## 判讀規則（先寫好，跑完不准移動）

1. **雜訊**：同條件單題重跑差到 0.12；裁判自身差約 0.03（最大 0.11）。**單題差距 < 0.15 不算發現**，只看 `compare.py` 的 common-tasks 行。
2. **指令的存在理由**：在當前主力模型上，`cmd` 必須比 `casual` 高 ≥ 0.15（task-weighted）。做不到，代表模型自己就會做，指令該刪或縮成純產品行為（快取、輸出格式）。
3. **改寫是否更好**：新版 vs 舊版在 common-tasks 上 ≥ +0.05 且 holdout 不退步，才算更好；落在 ±0.05 內算持平，此時選行數少的。
4. **單一指令低於 `base`** 且兩個 split 都低（目前是 deps）：列為待改善，不擴大內容去追；先查是不是「回答了不同問題」（看 `rubrics_alt`）。
5. **換模型**：新模型上市時，至少跑 6 題子集的 `casual` 與 `cmd`。規則 2 不成立就開 issue 檢討該指令。

## 有效性防呆（2026-12 新增）

`run.sh` 會檢查 session 的 init 訊息：**沒有工具、或 `/atlas.*` 指令沒載入，這個 run 就標成 INVALID**（改名 `.invalid`、exit 3），不會被當成低分。原因是：在已經 bypass 權限的 Claude Code 裡巢狀執行 `claude -p --dangerously-skip-permissions` 時，子 session 會拿到 `tools=[]`、`slash_commands=[]`，卻仍然回報 `is_error:false`；裁判也用同一個 flag，結果就是一個 0 分且看起來合法的判決。所以 run 和裁判都改用 `--permission-mode acceptEdits --allowedTools ...`。

## 結果存檔

`judge*/`、`runs/`、`repos/`、`wt/` 不進 git（見 `.gitignore`）。每輪實驗把 `compare.py` 的輸出與一段說明寫進 `results/<YYYY-MM>/`。`results/2026-10/` 是 v3 改寫時的原始摘要；那一輪主表的 raw runs 已經刪掉，所以主表沒辦法重現，只有 robustness 子集還能重算。
