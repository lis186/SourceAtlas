# 因應新一代模型的專案調整（2026-12-15）

## 問題

SourceAtlas 的方法論與指令寫於 2025-11/12。當時的前提是：模型容易幻覺、容易在大 repo 迷路，所以要用「<5% 掃描」「規模比例上限」「V1–V4 驗證儀式」「時間預算」把它框住。一年後，模型已經換了好幾代（Sonnet/Opus 5.5、Fable 5.x），這些框架還成立嗎？專案要怎麼調整，才能**每次換模型都自己驗證、自己改進**，而不是靠一次性的大改寫？

本文件的每一項主張都附上：**證據**（數字或 `file:line`）、**能推翻它的檢查**、**沒驗到的部分**。

---

## 1. 現況：同一件事做了三次，沒有一次合併

| 線 | 位置 | 狀態 | 行數 (commands) | 有沒有量過 |
|---|---|---|---|---|
| A. 公開版 v2.13.1 | `main` | 使用者實際安裝的版本（marketplace `lis186-SourceAtlas`） | ~16k（PDA 五檔架構） | 2026-12-15 補量：0.58（只看對話）/ 0.64（含存檔），見 §3.6 |
| B. skill-slim v3.0.0 | `origin/feature/skill-slim`（PR #130 `feature/steps-8-13` 從它分出） | 未合併 5 個月；本機 dev marketplace 在用 | 1,695（11 個 SKILL.md） | **2026-12 首次量測**（本文 §3） |
| C. eval 驅動改寫 v3.0.0 | `~/dev/sourceatlas2` 工作目錄，**未 commit**，基底落後 main 181 個 commit | `~/.claude-personal/commands/atlas.*` symlink 到這裡，是作者日常在用的版本 | 542（9 個 `.md`） | 量過：193 runs + 193 judgments、train/test/holdout |

證據：
- `git log main..origin/feature/skill-slim` → 465 檔、+70k/−9.9k；`c3824c4 chore: bump version to v3.0.0`。
- `~/dev/sourceatlas2`：`git status` 顯示 30 個修改檔、`scripts/eval/` 與 `dev-notes/2026-09/` 為 untracked；`git rev-list --count HEAD..origin/main` = 181。
- `~/.claude-personal/plugins/installed_plugins.json`：`sourceatlas@lis186-SourceAtlas` 2.13.1 與 `sourceatlas@sourceatlas-dev` 3.0.0（指向 `~/dev/sourceatlas2-skill-slim`）同時安裝。

**風險排序第一名不是 prompt 品質，而是證據沒有進版控。** C 線的 eval harness、29 份 rubric、結果摘要、以及 2026-10-05 的雙模型對抗審查紀錄，只存在一個未 commit 的工作目錄裡；而且那一輪主表的 raw runs 已經被刪掉，主表已經沒辦法重現（原 dev-note 第 102 行自己也寫了）。

本次已做：harness（加上修正）、rubrics、`results/2026-10/` 摘要都已複製到 `tests/evals/model-eval/`（未 commit）。`~/dev/sourceatlas2` 沒有被修改。

---

## 2. 已經量過的事實（C 線，2026-09/10，Sonnet 5.5）

來源：`tests/evals/model-eval/results/2026-10/final_summary.txt`、`robustness.txt`、`v3fix_2026-10-05.txt`。

| 比較 | dev（23 題） | holdout miniflux（6 題） |
|---|---|---|
| casual（一句話隨口問） | 0.52 | 0.56 |
| cur（2025-12 舊指令） | 0.67 | 未跑 |
| base（完整手寫需求、無指令） | 0.84 | 0.89 |
| final（C 線新指令） | **0.84** | **0.88** |

1. **舊指令的程序性內容讓 Sonnet 5.5 變差**：cur 0.67 < base 0.84。這是整包移除的結果，所以只證明「這包內容整體有害」，沒有證明是哪一條。例子：umami pattern 3/3 次漏掉同目錄的 `route.test.ts`，並宣稱「沒有 route 測試」。
2. **新指令的價值＝把一句話變成一份完整需求**：final ≈ base，比 casual 高約 0.3。換成只從 casual 問題建出來的 alt rubric 後，差距縮到約 0.16，但沒有消失（`robustness.txt` (b)）。
3. **弱項**：deps 在兩個 split 都低於 base（0.72 vs 0.79；0.88 vs 0.96），迭代三版也沒收斂。history 在 dev 贏、在 holdout 輸，算不確定。
4. **`model:` pin 有害**：`model: opus` 解析成舊版 `claude-opus-4-6`，蓋掉了使用者選的模型（原 dev-note Findings 3）。
5. **舊指令的 bug**：寫死 `~/.claude/scripts` 路徑、固定 `/tmp/git-history.log`（會 race）、`[ -d "*.xcodeproj" ]` 永遠不成立、pattern 的 Smart mode 與 deps 的 Phase 0 在單輪執行時會卡住等使用者回答。

**沒驗到的部分**：只量了 Sonnet 5.5；B 線從沒被量過；`cite.py` 只檢查行號存在，不檢查那一行是否支持該聲明。

---

## 3. 本次新增量測（2026-12-15）

6 題子集（umami-flow、fastapi-pattern、Swiftfin-impact、AntennaPod-overview、miniflux-history、fastapi-deps），與 2026-10 robustness 子集同題、同 rubric、同裁判（Opus 5.5）。原始輸出：`tests/evals/model-eval/results/2026-12/`（`summary.txt`、42 份判決 + 12 份 alt rubric 判決、答案與 transcript）。花費約 $33（主批次 $24.5、alt rubric 重評與 harness 端到端測試約 $8）。

### 3.1 校準：環境能不能重現 10 月的數字？

| | 2026-10 final（n=2） | 2026-12 finalre（n=1，同一份指令） |
|---|---|---|
| task-weighted coverage | 0.81 | **0.80** |

可以重現。所以下面 slim 的差距不是 CLI 版本或環境造成的。

### 3.2 B 線（skill-slim）第一次量測：Sonnet 5.5

| 條件 | coverage | 錯誤數/答案 |
|---|---|---|
| casual | 0.47 | 0.9 |
| **slim**（只看聊天裡的答案） | **0.51** | 1.2 |
| **slimfull**（聊天答案 + 存到 `.sourceatlas/` 的完整報告） | **0.61** | 1.5 |
| final（C 線） | 0.81 | 0.8 |
| base | 0.85 | 0.8 |

- slim 只比隨口問高 0.04。就算把存檔報告也算進去（給它最有利的讀法），仍比 C 線低 0.20；6 題裡有 5 題的差距 ≥ 0.15（fastapi-pattern 0.84 vs 0.88，屬於雜訊）。
- **已確認的機制**（從 transcript 確認）：slim 12/12 次都用 bash heredoc 把報告寫進 `.sourceatlas/`，聊天裡只給約 2.5k 字元的摘要；C 線則直接在聊天裡給 7–11k 字元的完整答案。這可以解釋 0.51→0.61 這一段。
- **還沒解釋的部分**：就算把存檔報告算進去，仍差 0.20，原因未定。tool 呼叫次數不能拿來解釋：slim 每 run 4–7 次，C 線 4–12 次，平均相近。**假設**（未驗證）：slim 的 prompt 要求少讀、只看結構（`plugin/commands/overview/SKILL.md:13`「do not deep-dive into code」、`:38`「a few files … ~10–15 for very large ones」），C 線則相反（`atlas.overview.md:19`「read the core code itself until you can explain how the main pieces work」）。另一種可能是存下來的報告本身就比較短（1.5–6.8k 字元）。要分清楚，得做 R4 的單一變數實驗。
- **錯誤數只能參考**：裁判在 `repos/`（不是 run 的 worktree）裡驗證，所以 slim 的「💾 Saved to …」一律被判為錯；harness 自己安裝的 `atlas.*` 也被當成目標 repo 的 AI 工具設定。表中 slim 的 1.2 / 1.5 因此偏高。
- **判讀**（依 `tests/evals/model-eval/README.md` 規則 3）：slim vs final 在 common-tasks 上是 −0.20 到 −0.30，**不成立「更好」，而且明顯更差**。

### 3.3 換到最強的模型：Opus 5.5

| 條件 | coverage | 錯誤數/答案 | 每 run 成本 |
|---|---|---|---|
| casualopus | 0.57 | 1.2 | $0.28–0.53 |
| finalopus | **0.93** | 0.5 | $0.62–0.81 |

用 alt rubric（只從隨口問題建出來、沒看過詳細需求的 rubric）重新評同一批答案：

| rubric | casual | final | 差距 |
|---|---|---|---|
| 原 rubric（從詳細需求建） | Sonnet 0.47 / **Opus 0.57** | Sonnet 0.81 / **Opus 0.93** | Sonnet +0.34 / Opus +0.36 |
| alt rubric（從隨口問題建） | Sonnet 0.63 / **Opus 0.73** | Sonnet 0.79 / **Opus 0.90** | Sonnet +0.16 / Opus +0.17 |

（Sonnet 的數字來自 2026-10 `robustness.txt`；Opus 是這次的 n=1。）

- **依規則 2，6 個分析指令在 Opus 5.5 上仍有存在理由，但空間不大**：在比較嚴格的 alt rubric 下，差距只剩 +0.17，剛好高於 0.15 的門檻。fastapi-deps 一樣反轉（casual 0.88 > final 0.77），跟 Sonnet 的情況相同。
- **趨勢**：模型變強，隨口問的分數就提高（alt：0.63 → 0.73）；指令的天花板也跟著提高（0.79 → 0.90），所以差距暫時沒縮小。不過 final 已經逼近 1.0，下一代模型很可能讓差距跌破門檻。這正是 R6 要每次換模型都重跑的原因。
- 強模型面對一句話時仍然給短答案（casualopus 3–4.6k 字元，finalopus 9–14k）。指令的價值主要就是把一句話展開成完整的交付規格。
- 這次沒有跑 base on Opus，所以「final ≈ base」在 Opus 上是否成立仍未驗證。

### 3.4 harness 本身的兩個 bug（這次發現並修正）

1. **空跑會被記成合法的 0 分**：在本機環境（從一個 Claude Code session 內啟動，Claude Code 2.1.345）執行 `claude -p --dangerously-skip-permissions`，觀察到子 session 的 init 是 `tools=[]`、`slash_commands=[]`，卻仍然回報 `is_error:false`。為什麼會這樣沒有查證；「巢狀於 bypass session」只是推測。第一個 smoke run 就因此拿到 coverage 0.0、errors 0。裁判（`judge.sh`）與 rubric 產生器用的是同一個 flag，所以裁判也可能在不讀 code 的情況下打分。2026-10 的原始 run 沒有這個問題：抽查 init 有 107 個工具，裁判每次都跑 2–6 輪，所以那一輪的基準仍然有效。修正：改用 `--permission-mode acceptEdits --allowedTools …`；`run.sh` 加防呆，沒有工具、或 `/atlas.*` 沒載入的 run 會標成 INVALID，不會變成低分。
2. **防呆自己也有 bug**：一開始假設 init 在 stream 的第一行，但有時第一行是 `dev_intent` 事件，結果 4 個有效 run 被誤標成 INVALID。改成搜尋 `subtype=init` 後，這 4 個 run 都重新驗證、補上判決。這也說明為什麼每個防呆都要先看它擋下來的東西對不對，不能只看它有沒有在擋。

### 3.6 v2.14.0 發版門檻：補量 main 與整併版（同日稍晚）

同一個 6 題子集、Sonnet 5.5、同一個裁判，每題 2 次。

| 條件 | 內容 | 平均 |
|---|---|---|
| casual | 隨口問，沒有指令 | 0.47 |
| v213 | main @5ee1144 的 PDA 指令（每個指令 5 個檔），只看對話 | 0.58 |
| v213full | 同一批 run，對話加上存檔的報告 | 0.64 |
| final | C 線（`--save` 才存），10 月 | 0.81 |
| **v214** | 整併版：C 線 prompt、預設存檔、完整答案印在對話裡；只看對話 | **0.83** |

- **門檻通過**：v214 比 v213full 高 0.19，6 題每題都不低於 v213。holdout（miniflux-history）是 0.84 對 0.45。
- **把 C 線改成預設存檔沒有讓分數變差**（0.83 對 0.81，差距在雜訊範圍內）。12 個 run 都照預設存了檔，路徑符合 v2.13.1 的命名，答案也完整印在對話裡。slim 的失敗模式（報告寫進檔案、對話只給摘要）沒有重現。
- **main 第一次被量到**：只看對話 0.58，和 slim 的 0.51／0.61 同一級，比隨口問只高 0.11–0.17。
- **v213 是最好情況**：harness 把腳本路徑指到 repo 裡的 `scripts/atlas`。從 marketplace 安裝的使用者不一定拿得到這些腳本（skill-slim 的 `7b12831` 才修這件事）。
- 防呆檢查：`run.sh` 每次 run 之前會清掉 `.sourceatlas/`，所以預設存檔的條件，第 2 次 run 不會讀到第 1 次的快取。5 個 repo 都停在指定的 commit 上。
- **打包後的 plugin 冒煙測試**（`plugin-smoke.sh`，用 `--plugin-dir` 載入 `feature/v2.14-consolidation` 的 `plugin/`）：
  - 11 個 `sourceatlas:*` 指令都有載入。
  - `pattern --brief` 只列出檔案、不存檔；`--no-save` 不寫任何檔案。
  - 子目錄存成 `overview-src-lib.yaml`；第二次執行命中快取。
  - 用自然語言問 overview，模型自己叫了 `sourceatlas:overview`（只測 1 次）。
  - seam 的 `${CLAUDE_PLUGIN_ROOT}` 有正確展開。
  - 結果在 `results/2026-12/plugin-smoke/`。seam 會呼叫 `codex` 或 `gemini` CLI 做交叉驗證，會把程式碼片段送出去，這是 B 線原本的設計。
- harness 變更：`setup.sh` 支援多檔 skill 目錄（PDA），整個目錄照原樣裝進 `.claude/skills/atlas.<c>/`。`SA_SCRIPTS` 改寫腳本路徑，不會污染被分析的 repo。

### 3.5 沒驗到的部分

- Opus 條件 n=1；slim n=2；6 題子集（holdout 只有 miniflux-history 1 題）。
- slimfull 的報告是從 bash heredoc 指令字串擷取的，不是實際寫出的檔案（worktree 會被下一個 run 的 `git clean` 清掉）。
- B 線的 refactor / seam / audit（C 線沒有這三個）不在 harness 範圍內，這次沒有量。
- 沒有測 Haiku、Fable，也沒有測 plugin 安裝路徑（harness 是用專案層級的 `.claude/commands` 安裝）。
- ~~A 線（main 上 v2.13.1 的 PDA 版）從來沒被量過。~~ 已在 §3.6 補量。
- 搬進 repo 的 harness，已經照 README 用法端到端跑過 1 題（umami-flow：casual 0.52、final 0.88），`setup.sh` / `batch.py` / `compare.py` 都正常。全 29 題沒有從 repo 版重跑。
- 所有 run 的 permission denials 都是 0。實際花費：runs $10.63 + 裁判 $13.82。

---

## 4. 調整建議

原則只有一條：**指令只保留模型自己不會知道、也不會主動做的東西。** 也就是：(1) 把一句話展開成完整的交付規格；(2) 產品行為，例如快取、`--save`、輸出格式、handoff；(3) 真正的計算，例如 code-maat 的耦合分析、git 統計；(4) 指令自己的輸入語法，例如 `iOS 26`、`Android API 36` 代表什麼。凡是在教模型「怎麼讀 code」「讀幾個檔」「花多少時間」的內容都刪掉。依據是：帶著這類內容的兩個版本都明顯比較差（cur 0.67、slim 0.51/0.61，對照 final 0.81）。但兩次都是整包比較，還沒證明是哪一條造成的。

每一條都列出：主張 → 證據 → 能推翻它的檢查 → 沒驗到的部分。標 🔶 的是需要你決定的事（涉及版本或產品行為）。

### R1 🔶 v3 的 6 個分析指令改用 C 線的內容；B 線保留它的外殼

- **主張**：overview / pattern / flow / impact / history / deps 的 prompt 本體改用 C 線（`~/dev/sourceatlas2/.claude/commands/atlas.*.md`）。B 線獨有、而且有價值的部分保留：plugin 打包、`${CLAUDE_PLUGIN_ROOT}` 路徑修正（b11ac4b）、refactor / seam / audit 狀態機、PR #130、frontmatter CI。
- **證據**：§3.2（slim 0.51/0.61 vs C 0.81，同題、同裁判、已校準）；§2（C 線 holdout 0.88 ≈ base 0.89）。
- **推翻條件**：移植後的 plugin 版（`SKILL.md` 格式，加上 `name:`）在 6 題子集上必須落在 C 線 ±0.05 以內（規則 3）；低於這個範圍，就代表移植過程改到了行為。
- **未驗**：refactor / seam / audit 沒有 harness；C 線的基底落後 main 181 個 commit，合併時會有衝突（未評估）。

### R2 🔶 答案完整印在對話裡；存檔是附帶動作，不是取代輸出

- **主張**：不管預設要不要存檔，完整答案都必須出現在對話中。C 線是 `--save` 才存（`atlas.flow.md:42-44`）；B 線是預設存檔（`flow/SKILL.md:218-223`），而實際行為是「寫檔 + 給摘要」。
- **證據**：§3.2 的機制分析，slim 聊天答案只有約 2.5k 字元，0.51；就算把存檔報告也算進去，也只有 0.61。
- **推翻條件**：做一個「預設存檔 + 明確要求完整輸出到對話」的變體，量出來和 C 線持平，就代表問題只在摘要化，跟存檔與否無關。
- **未驗**：互動模式下使用者會不會去打開 `.sourceatlas/` 檔案。

### R3 移除所有 `model:` pin

- **主張**：指令不指定模型，由使用者選。
- **證據**：2026-10 發現 `model: opus` 解析成舊的 `claude-opus-4-6`（§2 第 4 點）；同一份指令在 Opus 5.5 上是 0.93，在 Sonnet 5.5 上是 0.80（§3.1/§3.3，n=1）。如果 pin 成 `sonnet`，會把選了 Opus 的使用者降級。現況：main 有 16 個檔案帶 `model:`，B 線 11 個 SKILL.md 全部都有 pin。
- **推翻條件**：哪一天某個指令在 pin 住的較小模型上，品質跟主力模型持平、而且明顯省錢（例如 list/reset 用 haiku），就為那個指令保留 pin，並把量測結果寫進 frontmatter 旁的註解。
- **機械化**：pin 移除後，在 `tests/tools/lint-frontmatter.py` 加一條規則：出現 `model:` 就報錯（現在加會讓 CI 立刻變紅，所以排在 R3 之後）。

### R4 停用 2025 年的數字型方法論，改用可證偽的停止條件

- **主張**：CLAUDE.md 和 README 不再宣稱「<5% 掃描 → 70–95% 理解」、「TINY 50% … VERY_LARGE 3%」。改用 C 線 Constitution v1.2 §1.2 的說法：先讀高資訊量檔案，補上關鍵缺口，結論有依據就停，並寫出沒檢查到的部分。
- **證據**：`CLAUDE.md:7`、`:46`、`:58` 仍是舊說法。「<5% → 70–95%」在 2025 年是用自評的理解度量出來的，從來沒有經過盲測裁判與預建 rubric 驗證；而帶著這類前提的版本，兩輪量測都比較差（但沒有拆出是哪一條造成的，見 §3.2）。
- **推翻條件**：在 harness 上做單一變數實驗：C 線 + slim 的「少讀檔」句子（`overview/SKILL.md:13,38`）。如果持平，代表檔案上限本身無害，可以留作成本控制；如果掉到 slim 的水準，這條就是 §3.2 那 0.20 差距的主因。
- **未驗**：成本面。C 線在 Sonnet 上每 run 約 $0.22，與 base 持平；但在超大 repo 上沒有量過。

### R5 把 model-eval 定為唯一的 Tier 2 驗證，並修正 VERIFICATION.md 與現實的落差

- **主張**：`tests/evals/model-eval/`（本次搬入）取代 VERIFICATION.md 裡從未實作的 `run-eval.sh` / `targets.lock`（`VERIFICATION.md:104,125,216-217,255`）。`fact-check.sh` 留著，負責「聲明是否存在」這種便宜的檢查。
- **需要同步修正的回歸資產**：
  - `tests/evals/schema/overview.sh:31-33,41` 要求的 `scan_ratio`、`project_scale`、`constitution_version`、`understanding_depth`，B 線和 C 線都已經不輸出。這些測試現在檢查的是舊格式，不是品質。選定 R1 之後，改成新 schema。
  - 3 個 eval case 的 `target: self` 沒有 pin 住 SHA，會隨 repo 變動而漂移。
  - VERIFICATION.md 多處引用 `verification-guide.md`（`:6,190`），B 線已經刪掉這些檔案。
- **證據**：§3.4 證明這套 harness 會抓到真實問題，而且它本身的 bug 也被這次的量測抓到並修正了。
- **未驗**：還沒有接上 CI（需要 API key 與費用上限）。

### R6 換模型時的固定流程（「自我驗證與改進」的具體做法）

這是給專案的常規，不是一次性的文件。判讀規則已經寫在 `tests/evals/model-eval/README.md`，跑完之後不准移動。

1. **新模型上市**：用新模型跑 6 題子集的 `casual` 與 `cmd`（約 $10）。cmd − casual < 0.15 的指令，開 issue 檢討該不該刪。
2. **改任何分析指令**：先跑舊版，再跑新版，看 common-tasks；holdout 不准拿來調 prompt。
3. **每輪結果**：把 `compare.py` 的輸出加上判決 JSON，存進 `results/<YYYY-MM>/`。上一輪主表因為 raw 檔被刪掉而無法重現，這次不能重蹈覆轍。
4. **每個防呆都要驗它擋下來的東西**（§3.4 的教訓）。

### R7 已知弱項：只做單一變數實驗，不再整包改寫

- **deps**：兩個 split 都低於 base，三版都沒收斂（§2 第 3 點）。下一步先用 `rubrics_alt` 判斷它是不是答了別的問題（fastapi-deps 在 alt rubric 下就是這種情況），再決定要不要改。
- **history**：B 線會用 `AskUserQuestion` 詢問是否安裝 code-maat（`history/SKILL.md:37`），這在單輪執行時會卡住，跟 2026-10 抓到的 pattern Smart mode 是同一類 bug。C 線沒有這個問題。

---

## 5. 決定（2026-12-15，user 確認）

1. **R1 → 採用建議**：C 線的 prompt 內容 + B 線的外殼（plugin 打包、路徑修正、refactor/seam/audit、CI）。
2. **R2 → 預設存檔，不做 breaking change**。版本是 **2.14.0**，不是 3.0.0。相容條件：
   - 預設照舊存檔，另加 `--no-save`（C 線原本是 `--save` 才存，整併時要反過來）。
   - 存檔路徑不變（`.sourceatlas/overview.yaml`、`patterns/`、`flows/`、`impact/`、`deps/`、`history.md`），子目錄 overview 沿用 `overview-<path>.yaml` 的命名。
   - `pattern` 仍接受 `--brief`、`--full`，不報錯。
   - 保留 `atlas.reset`、`atlas.list` 的名稱。
   - **快取內容格式（YAML 欄位）採務實處理**：`.sourceatlas/` 是快取，不是承諾過的 API。欄位可以改，但 CHANGELOG 要明寫「快取格式改變���舊快取請用 `--force` 重跑」。
   - 代價：定位的改變（R4）不能靠主版號宣告，要在 README 和 release notes 寫清楚。
3. **發版門檻**：整併之前，先用 harness 補量 main 的 v2.13.1 當作對照組。2.14.0 在 6 題子集上不能低於它，holdout 不能退步。→ **已通過**（§3.6：0.83 對 0.64）。

仍未決定：

4. **C 線的未 commit 工作**：`~/dev/sourceatlas2` 裡還有 dev-note、Constitution v1.2、`install-global.sh` 修正等，要不要搬進正式分支？
5. **QA-SKILL-SLIM.md 的結果**：repo 裡找不到 QA 的執行結果（回報是走 agmsg）。unverified — confirm with user。

## 6. 本次變更清單（未 commit）

- `tests/evals/model-eval/`：harness（從 C 線搬入，修了權限 flag 與 INVALID 防呆，新增 `setup.sh` 的指令目錄參數、`batch.py` 的 `名稱:模型:模式` 條件規格、`compare.py`）、`rubrics/`、`rubrics_alt/`、`results/2026-10/`（原始摘要）、`results/2026-12/`（本次 42 份判決 + 12 份 alt rubric 判決、所有答案與 transcript、受測的兩組指令檔與 `cmds/SHA256SUMS`。C 線沒有 commit 可以引用，所以用雜湊固定版本）、`README.md`（含判讀規則）。
- 本文件。

重現方式：`tests/evals/model-eval/README.md`「用法」一節。B 線的指令要先攤平：把 `plugin/commands/<c>/SKILL.md` 複製成 `atlas.<c>.md`，並把 `${CLAUDE_PLUGIN_ROOT}` 換成絕對路徑。
