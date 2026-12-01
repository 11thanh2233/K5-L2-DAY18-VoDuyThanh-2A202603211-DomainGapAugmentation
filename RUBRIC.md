# Rubric · 100 điểm

Chấm theo **chất lượng nhãn, cách thử và cách giải thích**. Một cách không hiệu quả mà được phân tích đúng vẫn đạt điểm.

| Hạng mục | Điểm | Bằng chứng |
|---|---:|---|
| Nhãn test đã rà đúng | 15 | `results/test_labels.xml` |
| Nhãn train đã rà đúng | 10 | `results/train_labels.xml` |
| Hai baseline, đo gap, mô tả lỗi bỏ sót có dẫn ảnh | 10 | `results/real_only*`, `synth_only*`, mục 1–2 |
| Augmentation từ đơn giản đến nâng cao, soát ảnh sau biến đổi | 20 | `experiments/`, `*_batch.jpg`, `*_augmented.jpg` |
| Chọn lọc và trộn synthetic, thử nhiều số lượng | 15 | `experiments/`, `datasets/<tên>/train.txt` |
| Report quá trình: giả thuyết, kết quả, quyết định tiếp theo | 15 | Mục 3 |
| Kết luận có số liệu, giới hạn của bằng chứng | 10 | Mục 4 |
| Cấu hình tốt nhất hơn `real_only` trên test thật (giảng viên chấm lại bằng nhãn chuẩn) | 5 | `results/*_pred.json` |

Mục cuối: trọn 5 điểm khi hơn ít nhất **15 điểm AP50**; ít hơn thì tính theo tỉ lệ.

Giữ nguyên nhãn gán sẵn không được điểm hai mục đầu.
