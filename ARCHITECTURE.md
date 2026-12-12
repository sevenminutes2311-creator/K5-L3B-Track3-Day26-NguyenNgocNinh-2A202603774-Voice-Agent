# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

```text
Mic ─► WebRTC (SmallWebRTC, localhost:7860/client) ─► Silero VAD ─► STT ─► user aggregator
                                                                              │
                                                                              ▼
                                                     LLM ◄──► search_knowledge (knowledge/faq.md)
                                                      │
Loa ◄── WebRTC ◄──────────────────────────────── TTS ◄┘
                                                      └─► assistant aggregator
                                                             │
     logs/transcript-<session>.jsonl ◄── user / assistant / latency (LatencyObserver)
```

- **Domain:** *Trợ giảng Lab Day 26*: hỏi đáp về quy định, chấm điểm và cách nộp bài của chính
  lab Day 26 Voice Agent. Nguồn là các tài liệu thật trong repo: `README.md`, `RUBRIC.md`,
  `RULES.md`, `SUBMISSION.md`, `CHECKPOINTS.md`, `docs/02-tuning.md`.
- **Người dùng mục tiêu:** học viên K5 Track 3 đang làm lab, hỏi nhanh bằng giọng nói trong lúc
  code (không cần mở lại tài liệu).
- **Phạm vi trả lời:** deadline và gia hạn, cá nhân/nhóm, nộp LMS, đặt tên repo, video demo,
  thang điểm, bonus, trừ điểm, dùng AI, sao chép, lộ key, checkpoint CP1–CP5, yêu cầu KB/eval,
  tuning, `submission-check`, cài đặt, xử lý sự cố VAD/barge-in/401/429 (20 mục).
- **Ngoài phạm vi (phải từ chối):** học phí, lịch các lab khác, tên giảng viên, tin tức, thời
  tiết, giá cả… Những câu này không có trong tài liệu nên `search_knowledge` trả `found=false`.

## 2. Thành phần và cấu hình chốt

Cấu hình đang dùng là mặc định trong `.env.example` (chỉ đổi `AGENT_NAME`, `AGENT_PERSONA`,
`AGENT_GREETING` cho domain). Cấu hình chốt sau tuning sẽ ghi ở mục 4.

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `AGENT_LANGUAGE=vi` | Một key OpenAI dùng được cho cả STT/LLM/TTS; nhận dạng tiếng Việt tốt hơn Whisper cũ |
| LLM | OpenAI `gpt-4.1-mini` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | Model nhỏ ra token đầu nhanh, hỗ trợ function calling; nhiệt độ thấp để bám tài liệu |
| TTS | OpenAI `gpt-realtime-2.1-mini`, giọng `marin` | `TTS_SPEED=1.0`, `TTS_INSTRUCTIONS` đọc tiếng Việt giọng ấm | Streaming, đọc được tiếng Việt, chỉnh cách đọc bằng instructions |
| VAD / turn-taking | Silero VAD + smart-turn của Pipecat | `VAD_STOP_SECS=0.2`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | 0.2 s là mặc định Pipecat khuyến nghị; barge-in bật vì video demo bắt buộc có cảnh ngắt lời |
| Knowledge base | `knowledge/faq.md`, 20 mục, nguồn là tài liệu lab trong repo | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2`, phạt số lệch 0.5 | 0.2 cho 27/27 câu eval đúng; quét ngưỡng 0.10–0.30 ở mục 4.1 cho thấy 0.2 là ngưỡng duy nhất đạt 100% |

## 3. Grounding và an toàn

- **System prompt** (`src/voice_agent/prompts.py`) bắt buộc: trả lời tiếng Việt; không markdown,
  emoji, bảng (vì câu trả lời được đọc thành tiếng); tối đa 3 câu ngắn; với mọi câu hỏi kiến
  thức PHẢI gọi `search_knowledge` trước và chỉ dùng thông tin tool trả về; chào hỏi/cảm ơn thì
  trả lời tự nhiên không cần tool; câu mơ hồ thì hỏi lại một câu ngắn.
- **`found=false`:** tool trả `{"found": false, "results": []}` (không có đoạn văn nào để LLM bám
  vào); prompt buộc LLM nói đúng câu "Xin lỗi, mình chưa có thông tin này trong tài liệu." rồi gợi
  ý hỏi chủ đề khác.
- **Ngưỡng điểm:** `KB_MIN_SCORE=0.2` lọc kết quả khớp yếu. Câu hỏi nhắc tới con số không có
  trong mục (ví dụ "lab day 27" so với mục về Day 26) bị nhân điểm 0.5. Tìm kiếm bỏ dấu tiếng Việt, khớp
  unigram + bigram có trọng số IDF; n-gram không có trong tài liệu nhận IDF cao nhất nên câu hỏi
  ngoài phạm vi có điểm thấp (ví dụ "giá vàng hôm nay bao nhiêu" có điểm 0).
- **Heading chứa từ khoá văn nói** (deadline, hạn nộp, LMS, tên repo, 401, 429…) vì heading
  được tính trọng số 1.0, phần trả lời 0.6.
- **Log:** transcript chỉ ghi text (`role`, `text`, `interrupted`) và số đo latency; không ghi
  audio, không ghi API key. `.env`, `logs/*`, `*.wav`, `*.mp3` nằm trong `.gitignore`.
  Trích transcript đưa vào `docs/EVALUATION.md` phải bỏ thông tin cá nhân.

## 4. Thí nghiệm tuning

### 4.1 Retrieval offline (đã đo, không cần API key)

Đo bằng `voice-agent eval` trên `eval/questions.json` (27 câu: 22 trong phạm vi, 5 ngoài phạm vi),
mỗi lần chỉ đổi `KB_MIN_SCORE`. Lệnh: `KB_MIN_SCORE=<x> voice-agent eval`.

| `KB_MIN_SCORE` | Đúng / tổng | Ghi chú |
| ---: | ---: | --- |
| 0.10 | 24 / 27 (89%) | Quá dễ "tìm thấy": 3 câu ngoài phạm vi bị khớp nhầm (học phí 0.19, lab day 27 0.12, giảng viên 0.11) |
| 0.15 | 26 / 27 (96%) | Còn 1 câu ngoài phạm vi khớp nhầm (học phí 0.19) |
| **0.20 (chốt)** | **27 / 27 (100%)** | 22/22 trong phạm vi đúng, 5/5 ngoài phạm vi ra `found=false` |
| 0.25 | 24 / 27 (89%) | Hết khớp nhầm ngoài phạm vi nhưng 3 câu đúng bị từ chối nhầm (tên repository, tuning mấy cấu hình, lỗi 429) |
| 0.30 | 22 / 27 (81%) | 5 câu trong phạm vi bị từ chối nhầm |

Lịch sử cải tiến retrieval (cùng ngưỡng 0.2, đo bằng `voice-agent eval`):

| Phiên bản | Kết quả | Thay đổi |
| --- | ---: | --- |
| KB v1 | 24 / 27 (89%) | Heading chưa có từ văn nói: "mình làm chung với bạn được không" và "xài chat gpt viết code" ra điểm 0 |
| KB v2 | 26 / 27 (96%) | Thêm "làm chung với bạn", "chat GPT", "viết code" vào heading tương ứng. Còn lỗi "lab day 27 học về chủ đề gì" khớp nhầm mục deadline Day 26 (0.24) vì trùng bigram "lab day" |
| KB v2 + phạt số | **27 / 27 (100%)** | `knowledge.py`: nếu câu hỏi có con số (27) mà mục không chứa số đó thì nhân điểm với `NUMBER_MISMATCH_PENALTY=0.5` → "lab day 27" còn 0.12 < 0.2 nên `found=false`. Câu có số nằm trong mục ("lỗi 429") không bị ảnh hưởng. Test: `tests/test_knowledge.py::test_number_in_query_missing_from_entry_is_penalized` |

Chọn 0.2 vì là điểm cân bằng: thấp hơn thì khớp nhầm câu ngoài phạm vi (nguy cơ bịa từ mục
không liên quan), cao hơn thì từ chối câu có trong tài liệu vì người dùng nói bằng từ đồng nghĩa
("repository" ↔ "repo", "cấu hình" ↔ "tuning"): sai kiểu an toàn nhưng làm agent kém hữu ích.
Prompt vẫn là lớp bảo vệ thứ hai: LLM chỉ được trả lời theo nội dung tool trả về.

### 4.2 Latency end-to-end bằng giọng nói

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot. Từ bài nâng cao C,
`LatencyObserver` tự ghi số này vào transcript cho mỗi lượt, xem bằng
`voice-agent latency logs/transcript-*.jsonl`, hoặc xem từng lượt + tổng kết mỗi phiên bằng
`voice-agent turns logs/transcript-<session>.jsonl --vad <VAD_STOP_SECS>` (cột latency đã cộng
sẵn `VAD_STOP_SECS`, đếm luôn số lượt bị ngắt). Số observer ghi tính từ lúc Pipecat chốt lượt
nói nên chưa gồm `VAD_STOP_SECS`; cộng thêm giá trị này khi điền cột latency. Mỗi cấu hình hỏi
cùng ≥ 5 câu.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | 2.51 (p90 3.01, 16 lượt, đã cộng VAD 0.2) | 0 lần bot cắt lời người dùng; 3 lượt người dùng ngắt bot | 2 / 10 trong phạm vi, 2 / 2 ngoài phạm vi | Đo thật, `transcript-670b5d23.jsonl`. Sai chủ yếu do lỗi retrieval "Lab Day 26" và STT, không do cấu hình (EVALUATION mục 4) |
| 1 | `VAD_STOP_SECS=0.6` | chưa đo | chưa đo | chưa đo | Hết giờ lab (key OpenAI hết credit, ổ C đầy, mic lỗi làm mất ~40 phút) |
| 2 | `LLM_MAX_TOKENS=150` | chưa đo | chưa đo | chưa đo | Như trên |
| 3 | `LLM_MODEL=gpt-4.1` | chưa đo | chưa đo | chưa đo | Như trên |

Kết luận: mới có số đo thật cho baseline, nên giữ baseline làm cấu hình chốt. Latency 2.5 s/lượt
chấp nhận được cho hỏi đáp; thành phần chậm là LLM + TTS realtime (xem TTFB trong log Pipecat).
Không bịa số cho cấu hình 1–3: sẽ đo bổ sung trong thời gian gia hạn. Cải thiện lớn nhất tìm được
không đến từ tham số mà từ sửa retrieval (`clean_query`, EVALUATION mục 4).

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Retrieval: 5/5 câu ngoài phạm vi ra `found=false` (`voice-agent eval`, sau khi thêm phạt số lệch). Bằng giọng nói: 2/2 câu ngoài phạm vi bị từ chối, 0 câu bịa (EVALUATION mục 2) |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn (quy tắc 6 của prompt) | Có: 5 lượt STT nhiễu, bot hỏi lại "bạn cần giúp gì về Lab Day 26" thay vì đoán (EVALUATION lượt 4, 9, 10, 13, 16) |
| Người dùng ngắt lời | Bot dừng phát ngay, lượt bị ngắt ghi `interrupted=true` trong transcript, nghe câu mới | Có: 3 lượt `interrupted=true`, bot nghe câu tiếp theo (EVALUATION lượt 3, 8, 9) |
| Provider lỗi 401/429/timeout | `voice-agent check --online` báo key bị từ chối/hết quota trước khi chạy; lỗi giữa phiên hiện trong log Pipecat | Unit test `tests/test_cli_robustness.py`. Gọi thật: key sai → `check --online` báo "key bị từ chối (HTTP 401)"; tài khoản hết credit → log Pipecat `insufficient_quota` (1013) ở TTS, bot im lặng, không crash |
| Người dùng im lặng lâu | Bot không tự nói (chưa làm bài nâng cao D), chờ câu hỏi tiếp | Có: các phiên chỉ có câu chào, bot chờ, không tự nói |

## 6. Reproducibility

- Python 3.12 (venv `.venv`), `pipecat-ai` (bản cài từ `pyproject.toml`), cài bằng `python -m pip install -e ".[dev]"`.
- Model: `gpt-4o-transcribe` / `gpt-4.1-mini` / `gpt-realtime-2.1-mini` (giọng `marin`).
- Lệnh: `voice-agent check --online`, `voice-agent run`, mở <http://localhost:7860/client>;
  offline: `voice-agent eval`, `voice-agent ask "<câu>"`, `voice-agent latency logs/*.jsonl`.
- Máy: Windows 11, CPU laptop, GPU 4 GiB (không dùng, mọi model gọi qua API), Python 3.12.7,
  venv đặt ở ổ D vì ổ C gần đầy. Mạng khi đo latency: Wi-Fi gia đình tại Việt Nam, gọi API OpenAI.
