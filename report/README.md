# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Nguyễn Ngọc Ninh — 2A202603774 (cá nhân)
- Lớp (L3A / L3B): L3B
- Domain đã chọn: Trợ giảng Lab Day 26 — hỏi đáp về quy định, chấm điểm và cách nộp bài của lab
  (nguồn: README, RUBRIC, RULES, SUBMISSION, CHECKPOINTS trong repo)

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: <dán link Google Drive vào đây>

## Bài nâng cao

- **C. Đo latency tự động:** `src/voice_agent/latency.py` (`LatencyObserver` ghi latency từng
  lượt vào transcript với `role="latency"`), lệnh `voice-agent latency logs/transcript-*.jsonl`
  in trung bình/p50/p90/max, test `tests/test_latency.py`. Số liệu trước/sau: xem
  `docs/EVALUATION.md` mục 5.

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code (Claude Opus) | Soạn `knowledge/faq.md` từ tài liệu lab trong repo, viết `eval/questions.json`, code + test bài nâng cao C (`latency.py`, lệnh `voice-agent latency`), soạn khung `ARCHITECTURE.md`, `docs/EVALUATION.md`. Số liệu retrieval lấy từ lệnh `voice-agent eval` chạy thật; số liệu giọng nói/latency do người nộp tự đo. |
