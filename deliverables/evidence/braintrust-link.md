# Trace link — LangSmith

- Backend: **LangSmith** (`LANGSMITH_API_KEY` trong `.env`, `eval/tracing.py` tự nhận backend)
- Project: `duc`
- Link: https://smith.langchain.com/o/0e54f829-0bd5-4b68-8a85-a4bb0e1cb2b8/projects/p/3b5da35a-8407-4954-aab8-b9d8b5f4dfab

**283 trace, tất cả `status = success`.** Mỗi trace có đủ inputs, outputs, `metrics`
(prompt/completion/total tokens, `cost_usd`, `latency_s`) và `metadata` (`scenario_id`, `steps`).

| Loại run | Số trace | Nội dung |
|---|---|---|
| `tutor-run` | 45 | 1 smoke test + 26 (dataset v1) + 8 (held-out) + 10 (test set). Latency TB **5,2s** |
| `judge-run` | 237 | 8 vòng calibrate prompt judge × dev34/test10 + các lần chấm lẻ. Latency TB **4,1s** |
| `tracing-selftest` | 1 | 1 run kiểm chứng sau khi sửa `tracing.py` (xem dưới) — không thuộc dữ liệu eval |

## Ghi chú: lỗi tracing đã phát hiện và sửa

Ban đầu **toàn bộ trace hiển thị `Pending`** trên LangSmith. Nguyên nhân: `_LangSmith.log_run()`
trong `eval/tracing.py` gọi `create_run()` mà không truyền `end_time`; LangSmith chỉ đánh dấu một
run là đã xong khi nó có `end_time`, nên run nằm mãi ở trạng thái pending và cột Latency trống —
dù dữ liệu (inputs/outputs/metrics) đã lên server đầy đủ và `error = None`.

Đã xử lý hai việc:
1. **Sửa `eval/tracing.py`**: truyền `start_time`/`end_time`, lấy độ dài từ `metrics.latency_s`
   đã đo sẵn (`log_run()` luôn được gọi sau khi lượt chạy kết thúc).
2. **Backfill 281 run cũ**: `client.update_run(run_id, end_time=start_time + latency_s)` —
   không phải chạy lại eval, không tốn thêm chi phí API. Kết quả: 281/281 thành công, 0 lỗi;
   latency hiển thị trên UI khớp `metrics.latency_s` ở **282/282** run (sai số < 0,01s).
