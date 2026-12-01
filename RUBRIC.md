# Rubric · 100 điểm

Chấm theo **chất lượng nhãn, cách thử và cách giải thích**. Một cách không hiệu quả mà được phân tích đúng vẫn đạt điểm.

| Hạng mục | Điểm | Bằng chứng |
|---|---:|---|
| Rà đúng nhãn của 24 ảnh thật dùng để so cấu hình | 15 | `results/test_labels.xml` |
| Nhãn train đã rà đúng | 10 | `results/train_labels.xml` |
| Hai baseline, đo gap, mô tả lỗi bỏ sót có dẫn ảnh | 10 | `results/real_only*`, `synth_only*`, mục 1–2 |
| Augmentation từ đơn giản đến nâng cao, soát ảnh sau biến đổi | 20 | `experiments/`, `*_batch.jpg`. Thêm `*_augmented.jpg` nếu dùng `offline.copies`. |
| Chọn lọc và trộn synthetic, thử nhiều số lượng | 15 | `experiments/`, `datasets/<tên>/train.txt` |
| Report quá trình: giả thuyết, kết quả, quyết định tiếp theo | 15 | Mục 3 |
| Kết luận có số liệu, giới hạn của bằng chứng | 10 | Mục 4 |
| Cấu hình đã chọn cải thiện so với `real_only` trên tập chấm riêng | 5 | Tập ảnh và nhãn riêng của Coach, cùng cấu hình đã chọn trong `REPORT.md` |

Mục 5 điểm áp dụng sau khi Coach xác nhận tập chấm riêng và cách chạy. Khi áp dụng, đủ 5 điểm nếu cải thiện ít nhất **15 điểm AP50**. Mức cải thiện dương thấp hơn được tính theo tỉ lệ.

Lab lưu dự đoán trên 24 ảnh thật ở `results/*_pred.json` và trên 24 ảnh mô phỏng ở `results/test_synth/`. Lệnh `check` dùng cả hai để đối chiếu domain gap ở mục 2 của báo cáo.

Giữ nguyên nhãn gán sẵn không được điểm hai mục đầu.
