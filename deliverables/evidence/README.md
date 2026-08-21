# evidence/ — data thô của từng bước eval loop

Data thô minh chứng cho mọi số liệu trong `deliverables/REPORT.md`. File làm việc sinh ra ở
**root repo** (`dataset.jsonl`, `results.jsonl`, `verdicts.jsonl`, `labels.csv`) — chốt một vòng
là copy vào đây, đặt tên theo version, KHÔNG ghi đè vòng cũ.

## Ba tập dữ liệu

| Tập | Dataset | Results (output tutor) | Nhãn tổng | Nhãn theo tiêu chí judge |
|---|---|---|---|---|
| **dev v1** (26 row) | `dataset-v1.jsonl` | `results-v1.jsonl` | `labels-v1.csv` (bản đầu) | — |
| **held-out v1** (8 row) — đã bị dùng để iterate nên gộp vào dev | `dataset-holdout-v1.jsonl` | `results-holdout-v1.jsonl` | `labels-holdout.csv` | — |
| **dev34** = 26 + 8 (tập iterate prompt judge) | (gộp 2 file trên) | `results-dev34.jsonl` | `labels-dev34.csv` = `labels.csv` | `labels-judge-dev34.csv` |
| **test v1** (10 row) — sinh sau cùng, chỉ chạy để VALIDATE | `dataset-test-v1.jsonl` | `results-test-v1.jsonl` | `labels-test.csv` | `labels-judge-test.csv` |

Vì sao hai bộ nhãn: `labels-*.csv` là **nhãn tổng** (fail nếu bất kỳ blocker nào fail, kể cả blocker
của làn code) dùng cho scorecard mục 6; `labels-judge-*.csv` là nhãn **đúng tiêu chí judge chấm**
(groundedness + scope) dùng cho calibration mục 5. Chênh nhau 2 row — giải thích trong REPORT 5.1.

## Làn code (`eval/code_checks.py`, không tốn API)

| File | Là gì |
|---|---|
| `code-checks-v1.txt` | 3 check gốc trên dev v1 (baseline P2) |
| `code-checks-v2.txt` | sau khi thêm 4 check của nhóm + gỡ false positive HTML/gạch mềm |
| `code-checks-dev34.txt` | bản cuối (8 check, có `attribution`) trên dev34 |
| `code-checks-test-v1.txt` / `-v2.txt` | trên test set, trước/sau khi sửa `no_infra_leak` |
| `code-checks-all44.txt` | **bản dùng cho scorecard mục 6** — cả 44 row (dev34 + test10) |

## Calibration judge (mục 5)

Prompt từng vòng: `judge-prompt-v1.md` … `judge-prompt-v8.md` (copy TRƯỚC mỗi lần sửa).
Verdict từng vòng: `verdicts-*.jsonl`. Log chạy: `judge-run-*.log`.
**Số liệu tổng hợp mọi vòng (agreement / TPR / TNR / κ): `calibration-summary.txt`.**

| Vòng đáng chú ý | Verdict | Ý nghĩa |
|---|---|---|
| v6 · dev34 | `verdicts-v6-dev34.jsonl` | 97%, TNR 90% — nhìn như đã calibrate |
| v6 · test10 | `verdicts-v6-test.jsonl` | 70%, **TNR 0%** — validate thất bại, judge overfit dev |
| v8 · dev34 | `verdicts-v8-dev34.jsonl` | 85%, TNR 50% |
| v8 · test10 | `verdicts-v8-test.jsonl` | 80%, TNR 33% — con số cuối cùng được báo cáo |

## Tập gộp cuối (dùng cho scorecard mục 6 và `report.html`)

`dataset-all44.jsonl` · `results-all44.jsonl` · `labels.csv` (44 nhãn tổng) · `code-checks-all44.txt`.
Đây cũng là trạng thái đang nằm ở root repo, nên `python eval/report.py` sinh ra `report.html` đủ 44 row.

## Khác

| File | Là gì |
|---|---|
| `retrieval-dryrun-v1.txt` | BM25 dry-run offline 26 câu (review dataset ở P1, không tốn API) |
| `run-eval-v1.log` | log chạy tutor trên dev v1 (latency/token/cost từng câu) |
| `braintrust-link.md` | link project LangSmith — trace mọi run tutor & judge |
