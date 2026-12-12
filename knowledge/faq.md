# Trợ giảng Lab Day 26 — quy định, chấm điểm và cách nộp bài

Nguồn: README.md, RUBRIC.md, RULES.md, SUBMISSION.md, CHECKPOINTS.md và docs/02-tuning.md của
repo Day 26 Voice Agent. Mỗi mục bắt đầu bằng "## Câu hỏi"; phần bên dưới là câu trả lời agent
được phép dùng.

## Deadline hạn nộp bài lab Day 26 là khi nào?
Hạn nộp là 23 giờ 59 ngày làm lab, theo giờ Việt Nam GMT cộng 7. Coach có thể gia hạn tối đa 48 giờ. Bài nộp sau hạn, kể cả sau khi đã gia hạn, được xử lý theo quy định của coach và chương trình.

## Lab làm cá nhân hay làm nhóm, làm chung với bạn được không?
Lab được làm cá nhân hoặc theo nhóm 2 đến 3 người. Bài nhóm chỉ dùng một repo của trưởng nhóm, và mỗi thành viên phải ghi rõ phần việc của mình trong file TEAM.md.

## Nộp bài ở đâu và ai phải nộp link repo lên LMS?
Mỗi cá nhân tự nộp link repo lên LMS, kể cả khi làm nhóm. Các thành viên cùng nhóm nộp cùng một link. Ai không nộp trên LMS thì được tính là chưa nộp bài.

## Đặt tên repo theo mẫu nào?
Fork repo đề bài rồi đổi tên. Bài cá nhân đặt theo mẫu K5, gạch, L3A hoặc L3B, gạch, Track3, gạch, Day26, gạch, họ tên viết liền không dấu, gạch, mã số sinh viên, gạch, VoiceAgent. Bài nhóm thay họ tên và mã số bằng tên nhóm. Đặt sai tên repo bị trừ 5 điểm.

## Video demo cần quay những gì?
Video quay màn hình có tiếng, dài 1 đến 2 phút, gồm đủ ba tình huống: một câu hỏi được trả lời đúng theo tài liệu, một câu ngoài phạm vi bị từ chối, và một lần người dùng ngắt lời bot.

## Nộp video demo ở đâu, link video dán vào đâu?
Tải video lên Google Drive, đặt quyền bất kỳ ai có đường liên kết đều xem được, rồi dán link dạng drive.google.com slash file slash d vào file report README. Không commit file video hoặc ghi âm vào repo. Không có link video hoặc link không mở được thì mất toàn bộ điểm mục demo.

## Thang điểm và tiêu chí chấm bài gồm những gì?
Phần bắt buộc 100 điểm: chạy end-to-end và demo đủ ba tình huống 25 điểm, grounding trả lời đúng tài liệu và từ chối ngoài phạm vi 25 điểm, tuning có số liệu 20 điểm, tài liệu kiến trúc và đánh giá đầy đủ 15 điểm, chất lượng repo gồm test, CI xanh, không lộ secret 15 điểm.

## Điểm cộng bonus bài nâng cao được tính thế nào?
Bonus tối đa 10 điểm khi làm ít nhất một bài nâng cao, có code, test mới và số liệu trước sau. Bonus dùng để bù điểm bị mất ở phần bắt buộc, tổng điểm cuối cùng không vượt quá 100.

## Những lỗi nào bị trừ điểm?
Commit API key hoặc file env thì mất toàn bộ điểm chất lượng repo. Số liệu hoặc transcript bịa đặt thì mất điểm các mục dùng số liệu đó. Đặt sai tên repo trừ 5 điểm. Thiếu link video hoặc link không mở được thì mất điểm mục demo.

## Có được dùng AI như chat GPT, Copilot, Claude để viết code làm bài không?
Được dùng công cụ AI để viết code và tài liệu, nhưng phải khai báo công cụ nào dùng cho phần nào trong mục khai báo sử dụng AI của report README, và phải giải thích được mọi phần mình nộp. Số liệu latency, transcript và kết quả đánh giá phải đo thật, không được để AI tạo ra.

## Có được chép knowledge base, bộ câu hỏi hay số liệu của nhóm khác không?
Không. Được trao đổi ý tưởng và cách gỡ lỗi, nhưng không chép knowledge base, bộ câu hỏi eval, số liệu, tài liệu hay video của người khác. Bài mẫu trong thư mục docs examples chỉ để tham khảo, không nộp lại.

## Lỡ commit API key lên GitHub thì phải làm gì?
Thu hồi key đó ngay ở trang của nhà cung cấp, vì chỉ xoá commit là chưa đủ. API key chỉ được để trong file env, không commit file env hay API key.

## Checkpoint CP1 đến CP5 gồm những bước nào?
Lab dài 4 giờ. CP1 cài đặt và chạy baseline 30 phút. CP2 chọn domain và viết knowledge base 60 phút. CP3 viết bộ đánh giá 40 phút. CP4 tuning 60 phút. CP5 đánh giá bằng giọng nói và nộp bài 50 phút. Bài nâng cao làm sau CP5.

## Knowledge base cần tối thiểu bao nhiêu mục?
File knowledge faq md phải có ít nhất 15 mục, mỗi mục bắt đầu bằng hai dấu thăng và câu hỏi. Heading nên chứa từ khoá người dùng hay nói vì tìm kiếm so khớp heading nặng hơn phần trả lời.

## Bộ câu hỏi đánh giá eval cần bao nhiêu câu và đạt bao nhiêu phần trăm?
File eval questions json cần ít nhất 15 câu, trong đó ít nhất 3 câu ngoài phạm vi có expect bằng null. Câu hỏi nên diễn đạt khác heading như đồng nghĩa, không dấu, văn nói. Lệnh voice agent eval phải đạt từ 80 phần trăm trở lên.

## Thí nghiệm tuning CP4 cần làm những gì?
Thử ít nhất 3 cấu hình như VAD, model, giọng đọc, số token tối đa, mỗi cấu hình hỏi cùng ít nhất 5 câu. Mỗi lần chỉ đổi một tham số, đo latency và chất lượng thật, ghi vào mục 4 của file ARCHITECTURE và nêu kết luận chọn cấu hình nào.

## Lệnh submission check kiểm tra những gì trước khi nộp?
Lệnh voice agent submission check kiểm tra file ARCHITECTURE và EVALUATION không còn chữ TODO, knowledge base từ 15 mục, eval từ 15 câu với ít nhất 3 câu ngoài phạm vi, retrieval từ 80 phần trăm, report có link video Google Drive và file env không bị commit. Trước đó chạy ruff check và pytest.

## Cần chuẩn bị gì để cài đặt và chạy voice agent?
Cần Python 3.11 đến 3.14, trình duyệt Chrome hoặc Edge có micro và một OpenAI API key. Tạo môi trường ảo, cài bằng pip install chế độ editable kèm dev, chép env example thành env rồi điền key. Chạy voice agent run và mở localhost cổng 7860 đường dẫn client.

## Bot hay cắt lời khi mình ngập ngừng thì chỉnh tham số nào?
Tăng VAD stop secs dần từ mặc định 0.2 giây, thử 0.6 đến 1.0 giây. Giá trị nhỏ phản hồi nhanh nhưng dễ cắt lời, giá trị lớn chậm hơn nhưng tự nhiên hơn khi người dùng ngập ngừng.

## Bot tự ngắt lời vì nghe tiếng loa của chính nó thì xử lý sao?
Dùng tai nghe để mic không thu lại tiếng loa, hoặc đặt ALLOW INTERRUPTIONS bằng false để bỏ qua mic trong lúc bot đang nói. Cách thứ hai ổn định hơn ở môi trường ồn nhưng không ngắt lời được.

## Gặp lỗi 401 hoặc 429 từ API thì làm sao?
Lỗi 401 nghĩa là key sai hoặc bị từ chối, lỗi 429 nghĩa là hết quota hoặc bị giới hạn. Sửa key trong file env, kiểm tra tài khoản còn credit, rồi chạy voice agent check online để xác nhận key.
