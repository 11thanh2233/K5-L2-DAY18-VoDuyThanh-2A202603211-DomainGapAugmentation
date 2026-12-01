# Checkpoint Day 18 · K5 L2–L3

Chạy lệnh ở gốc repo. Xem [hướng dẫn thực hành](GUIDE.md) để biết lệnh đầy đủ.

| Giờ Việt Nam, 02/12 | Hoàn thành | Tự kiểm |
|---|---|---|
| 13:30–13:50 | Tạo fork, clone và mở notebook nếu train trên Colab hoặc Kaggle. | Mở hai trang rà nhãn và chạy `python scripts/lab.py doctor`. Xác nhận dữ liệu đủ và thiết bị train phù hợp. |
| 13:50–14:45 | Rà 24 ảnh thật để so cấu hình và 30 ảnh thật để train. Xuất hai XML vào `results/`. | Train trên máy thì chạy `python scripts/lab.py labels`. Train trên cloud thì push hai XML lên fork, chạy setup rồi chạy ô rà nhãn. Xem hai ảnh soát và số box giữ, chỉnh, thêm, xóa. |
| 14:45–15:05 | Chạy `real_only` và `synth_only` trên cùng bộ nhãn đã chốt. | Mở bảng `compare` và ảnh `synth_only_misses.jpg`. Tính gap của `synth_only` và giải thích một trường hợp bỏ sót. |
| 15:15–16:35 | Chạy ít nhất bốn thử nghiệm ngoài hai baseline. Có hai lượng synthetic khác nhau khi trộn với ảnh thật, một lượt augmentation đơn giản riêng và một lượt nâng cao. | Kiểm `datasets/<tên>/train.txt`, `*_batch.jpg` và `*_augmented.jpg` nếu dùng `offline.copies`. Ghi điều đã đổi và kết quả trước khi chuyển lượt. |
| 16:35–17:15 | Chọn cấu hình theo AP50 trên 24 ảnh thật và hoàn thành bốn mục `REPORT.md`. | Dùng `compare` để lấy số liệu. Ghi tên cấu hình, chênh lệch AP50 so với `real_only` và giới hạn khi dùng chung tập ảnh để so nhiều lượt. |
| 17:15–17:30 | Đồng bộ kết quả từ notebook, kiểm repo và push. | Chạy `python scripts/lab.py check`. Xem danh sách file đã stage và thực hiện [hướng dẫn nộp](SUBMISSION.md). |

Nếu còn việc sau giờ lab, hạn nộp là **12:00 trưa 03/12/2026, giờ Việt Nam**.
