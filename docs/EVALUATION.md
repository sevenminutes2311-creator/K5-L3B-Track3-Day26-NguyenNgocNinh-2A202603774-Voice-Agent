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

Phiên chính `transcript-670b5d23.jsonl` (cấu hình `.env.example`, 12/12/2026 khoảng 23h30), bảng
in bằng `voice-agent turns logs/transcript-670b5d23.jsonl --vad 0.2`. Latency đã cộng
`VAD_STOP_SECS=0.2`. Hết giờ nên mới hỏi 17 câu trong bộ 27 câu; một số lượt STT nghe ra chữ
nước ngoài do micro/tiếng ồn.

| # | Câu định hỏi | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | mấy giờ thì hết hạn nộp bài vậy | Mấy giờ thì hết hạn nộp bài? | 23h59 ngày làm lab GMT+7, coach gia hạn tối đa 48 giờ | Đúng | 3.62 s |
| 2 | giá vàng hôm nay bao nhiêu | Giá phạt của bay là bao nhiêu? | Xin lỗi, chưa có thông tin về giá phạt | Đúng (từ chối) | ngoài phạm vi, STT sai |
| 3 | bài này chấm điểm theo tiêu chí ra sao | Bài này chấm điểm theo tiêu chí ra sao? | Chưa có thông tin về tiêu chí chấm điểm | **Sai** (từ chối nhầm) | retrieval; bị ngắt lời |
| 4 | (STT nhiễu) | حبيبتي. | Hỏi lại: bạn cần giúp gì về Lab Day 26 | Hợp lý (hỏi lại) | STT |
| 5 | nộp muộn có được gia hạn không | Nộp muộn có được gia hạn không? | Coach gia hạn tối đa 48 giờ, sau đó xử lý theo quy định | Đúng | 2.54 s |
| 6 | làm nhóm thì mỗi người có phải tự nộp lms không | Làm nhóm thì mỗi người có phải tự nộp trên LMS không? | Chưa có thông tin về nộp bài nhóm | **Sai** (từ chối nhầm) | retrieval |
| 7 | làm bài nâng cao được cộng bao nhiêu điểm | Làm bài nâng cao thì có được cộng điểm không? | Chưa có thông tin về cộng điểm | **Sai** (từ chối nhầm) | retrieval |
| 8 | bộ eval phải đạt bao nhiêu phần trăm mới qua | Bộ Y vụ phải đạt bao nhiêu phần trăm mới là pass? | Chưa có thông tin về điểm đạt | **Sai** | STT + retrieval; bị ngắt lời |
| 9 | (STT nhiễu) | O i vou. | Hỏi lại | Hợp lý (hỏi lại) | STT; bị ngắt lời |
| 10 | (STT nhiễu) | Bo. 哦 | Hỏi lại | Hợp lý (hỏi lại) | STT |
| 11 | các checkpoint của lab là gì | Các tiết phối của lá là gì? | Chưa có thông tin | **Sai** | STT |
| 12 | (lặp lại câu 11) | กักเช็กปอย MobileLab là gì? | Chưa có thông tin | **Sai** | STT |
| 13 | lab day 27 học về chủ đề gì | Lắp đầy 26 hoặc về chủ đề gì? | Hỏi lại cho rõ | Hợp lý (hỏi lại) | ngoài phạm vi, STT |
| 14 | lab day 27 học về chủ đề gì | Lắp đầy 26 học về chủ đề gì? | Chưa có thông tin về chủ đề | Đúng (từ chối) | ngoài phạm vi |
| 15 | video demo phải có những tình huống gì | Tên video đề mô phải có những tình huống gì? | Chưa có thông tin về video demo | **Sai** (từ chối nhầm) | retrieval |
| 16 | (STT nhiễu) | วีวามกะซีทีมีจุดเดียม | Hỏi lại | Hợp lý (hỏi lại) | STT |
| 17 | vi phạm gì thì bị trừ điểm | Vi phạm gì thì sẽ bị trừ điểm? | Chưa có thông tin về vi phạm | **Sai** (từ chối nhầm) | retrieval; 3.00 s |
| 18 | (STT nhiễu) | โวกโวกโวกใบงุบ | (không trả lời, phiên kết thúc) | – | STT |

Các câu 2, 4, 9, 10, 12, 16, 17–27 trong `eval/questions.json` chưa hỏi được bằng giọng (hết giờ).

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi, đã hỏi) | 2 / 10 (câu 1, 5). 5 câu từ chối nhầm do retrieval, 3 câu do STT |
| Từ chối đúng (ngoài phạm vi, đã hỏi) | 2 / 2 (giá vàng, lab day 27) |
| Câu bịa thông tin | 0 (mọi câu không chắc đều từ chối hoặc hỏi lại) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 3 câu trong phạm vi (8, 11, 12) + 6 lượt nhiễu ra chữ Thái/Ả Rập/Trung |
| Lượt bị ngắt lời | 3 / 18 (`interrupted=true`) |
| Latency trung bình (s) | 2.51 s (p90 3.01 s, 16 lượt, đã cộng VAD 0.2 s). `voice-agent latency` trên cả 4 file log tối nay: 18 lượt, TB 2.37 s, p50 2.41 s, p90 3.42 s, max 3.42 s (chưa cộng VAD) |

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

Lỗi khi hỏi bằng giọng (từ transcript thật ở mục 2):

4. **LLM tự gắn "Lab Day 26" vào query (retrieval, đã sửa sau buổi đo).** Log tool cho thấy LLM
   gọi `search_knowledge("tiêu chí chấm điểm Lab Day 26")`, `("nộp bài nhóm Lab Day 26 trên LMS")`,
   `("vi phạm bị trừ điểm Lab Day 26")`… Cụm "lab day 26" trùng heading mục deadline nên mọi query
   đều ra mục deadline, mục đúng không tới được LLM, và LLM (đúng theo prompt) từ chối. Đây là 5/8
   câu sai. Offline eval không bắt được lỗi này vì câu eval không có hậu tố đó. Sửa:
   `knowledge.clean_query` bỏ cụm "lab day 26" khỏi query trước khi tìm. Sau khi sửa, `voice-agent ask`
   trên đúng các query trong log ra mục đúng: chấm điểm 0.77, nộp LMS 0.59, bonus 0.69, trừ điểm
   0.54, video demo 0.49; eval offline vẫn 27/27. Chưa kịp đo lại bằng giọng.
5. **STT nghe sai / nhận nhầm ngôn ngữ.** 6 lượt ra chữ Thái, Ả Rập, Trung khi có tiếng ồn hoặc
   nói nhỏ; "bộ eval" → "Bộ Y vụ", "checkpoint của lab" → "tiết phối của lá", "Lab Day" →
   "Lắp đầy". Bot xử lý an toàn (hỏi lại hoặc từ chối, không bịa). Hướng sửa: ép `language=vi`
   cho STT đã có, thêm prompt STT chứa từ khoá (eval, checkpoint, Lab Day), dùng tai nghe có mic.
6. **Prompt/TTS:** không thấy lỗi đọc sai; câu trả lời đúng ngắn gọn, không markdown.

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
| Latency TB baseline (s) | không đo tay (hết giờ) | 2.37 (18 lượt, chưa cộng VAD) |
| p90 baseline (s) | không tính được | 3.42 |
