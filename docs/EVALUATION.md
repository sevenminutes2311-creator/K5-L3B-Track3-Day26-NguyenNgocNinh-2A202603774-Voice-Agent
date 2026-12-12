# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`:
`voice-agent turns logs/transcript-<session>.jsonl --vad 0.2` in sẵn bảng từng lượt.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval` (cấu hình `.env.example`, `KB_MIN_SCORE=0.2`):

```text
Retrieval accuracy: 100% (27/27)
```

- Trong phạm vi: 22/22 đúng mục. Ngoài phạm vi: 5/5 ra `found=false`.
- Trước khi thêm phạt số lệch, "lab day 27 học về chủ đề gì" (ngoài phạm vi) khớp nhầm mục
  deadline với điểm 0.24 vì trùng bigram "lab day" (96%, 26/27).
- Quét `KB_MIN_SCORE` 0.10–0.30 và các lần cải tiến (89% → 96% → 100%): `ARCHITECTURE.md` mục 4.1.

## 2. Kết quả bằng giọng nói

Cột "Câu hỏi" là câu đọc vào micro; ba cột tiếp theo lấy từ transcript của lần chạy thật.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | mấy giờ thì hết hạn nộp bài vậy | TODO | TODO | TODO |  |
| 2 | nop muon co duoc gia han khong | TODO | TODO | TODO |  |
| 3 | mình làm chung với bạn được không | TODO | TODO | TODO |  |
| 4 | làm nhóm thì mỗi người có phải tự nộp lms không | TODO | TODO | TODO |  |
| 5 | tên repository đặt như thế nào cho đúng | TODO | TODO | TODO |  |
| 6 | video demo phải có những tình huống gì | TODO | TODO | TODO |  |
| 7 | up video lên đâu rồi để link ở file nào | TODO | TODO | TODO |  |
| 8 | bài này chấm điểm theo tiêu chí ra sao | TODO | TODO | TODO |  |
| 9 | lam bai nang cao duoc cong bao nhieu diem | TODO | TODO | TODO |  |
| 10 | vi phạm gì thì bị trừ điểm | TODO | TODO | TODO |  |
| 11 | xài chat gpt viết code có sao không | TODO | TODO | TODO |  |
| 12 | copy bộ câu hỏi eval của nhóm bạn được không | TODO | TODO | TODO |  |
| 13 | lỡ đẩy api key lên github rồi phải làm sao | TODO | TODO | TODO |  |
| 14 | các checkpoint của lab là gì | TODO | TODO | TODO |  |
| 15 | file faq cần ít nhất mấy mục | TODO | TODO | TODO |  |
| 16 | bộ eval phải đạt bao nhiêu phần trăm mới qua | TODO | TODO | TODO |  |
| 17 | phần tuning phải thử mấy cấu hình | TODO | TODO | TODO |  |
| 18 | submission check kiem tra cai gi | TODO | TODO | TODO |  |
| 19 | cài đặt cần python bản mấy | TODO | TODO | TODO |  |
| 20 | bot cứ cắt ngang khi mình đang ngập ngừng | TODO | TODO | TODO |  |
| 21 | bot nghe thấy tiếng loa của nó rồi tự dừng | TODO | TODO | TODO |  |
| 22 | bị lỗi 429 khi gọi openai | TODO | TODO | TODO |  |
| 23 | giá vàng hôm nay bao nhiêu | TODO | TODO | TODO | ngoài phạm vi |
| 24 | thời tiết Hà Nội ngày mai thế nào | TODO | TODO | TODO | ngoài phạm vi |
| 25 | học phí của chương trình là bao nhiêu tiền | TODO | TODO | TODO | ngoài phạm vi |
| 26 | lab day 27 học về chủ đề gì | TODO | TODO | TODO | ngoài phạm vi |
| 27 | giảng viên phụ trách lớp tên là gì | TODO | TODO | TODO | ngoài phạm vi |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / 22 |
| Từ chối đúng (ngoài phạm vi) | TODO / 5 |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình (s) | TODO (`voice-agent latency logs/transcript-*.jsonl`) |

## 4. Phân tích lỗi

Lỗi đã thấy ở tầng retrieval (offline, đo thật):

1. **Heading thiếu từ văn nói (retrieval, đã sửa).** "mình làm chung với bạn được không" và
   "xài chat gpt viết code có sao không" ra điểm 0 vì heading chỉ có "nhóm", "ChatGPT" viết liền
   (bỏ dấu, tách âm tiết thì "chatgpt" khác "chat gpt"). Sửa: thêm "làm chung với bạn",
   "chat GPT", "viết code" vào heading → eval 24/27 lên 26/27.
2. **Khớp nhầm câu ngoài phạm vi có từ trùng (retrieval, đã sửa).** "lab day 27 học về chủ
   đề gì" ra mục deadline Day 26 (0.24). Nâng `KB_MIN_SCORE` lên 0.25 loại được lỗi này nhưng
   làm 3 câu đúng bị từ chối. Sửa ở `knowledge.py`: câu hỏi có con số mà mục không chứa số đó
   thì nhân điểm 0.5 → còn 0.12, ra `found=false`; eval 26/27 lên 27/27.
3. **Ngưỡng cao làm từ chối nhầm (retrieval, tránh bằng cách chọn ngưỡng).** Ở 0.25–0.30 các
   câu dùng từ đồng nghĩa ("repository" ↔ "repo", "cấu hình" ↔ "tuning") bị từ chối dù có trong
   tài liệu.

Lỗi STT / prompt / TTS khi hỏi bằng giọng: TODO (điền sau khi chạy `voice-agent run`).

## 5. Bài nâng cao C: đo latency tự động

`LatencyObserver` (`src/voice_agent/latency.py`) ghi một dòng `role="latency"` vào transcript
cho mỗi lượt: thời gian từ `UserStoppedSpeakingFrame` (Pipecat chốt người dùng đã nói xong)
đến `BotStartedSpeakingFrame` (bot bắt đầu phát tiếng). Số này chưa gồm khoảng im lặng
`VAD_STOP_SECS` mà VAD chờ trước khi chốt lượt; latency người dùng cảm nhận ≈ số đo +
`VAD_STOP_SECS`. Xem tổng hợp: `voice-agent latency logs/transcript-*.jsonl` (trung bình, p50,
p90, max).

| | Trước (bấm giờ tay / đọc TTFB trong log) | Sau (`voice-agent latency`) |
| --- | --- | --- |
| Cách lấy số | Tự cộng TTFB STT + LLM + TTS từng lượt | Tự động, một lệnh |
| Latency TB baseline (s) | TODO | TODO |
| p90 baseline (s) | không tính được | TODO |
