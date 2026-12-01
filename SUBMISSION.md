# Nộp bài Day 18 · K5 L2–L3

Nộp link fork GitHub cá nhân ở mục Day 18 trên LMS trước **12:00 trưa Thứ Năm 03/12/2026, giờ Việt Nam**. Coach chấm commit cuối trước hạn. Giữ fork ở chế độ public theo yêu cầu của lớp và dùng email noreply khi commit.

## Tên repo

Chọn mẫu theo Level đang học. Day 18 dùng chung cho L2 và L3.

| Level | Mẫu tên fork |
|---|---|
| L2 | `K5-L2-DAY18-<HoVaTen>-<MSSV>-DomainGapAugmentation` |
| L3 | `K5-L3-DAY18-<HoVaTen>-<MSSV>-DomainGapAugmentation` |

Viết họ tên không dấu, liền nhau và điền đúng MSSV. Dán URL HTTPS đầy đủ của fork vào ô đầu tiên của notebook nếu train trên Colab hoặc Kaggle.

## 1. Đưa kết quả về bản clone

Nếu train trên Colab hoặc Kaggle, tải `ket_qua.zip` từ ô cuối notebook sau mỗi đợt chạy. Vào thư mục gốc bản clone của fork, rồi giải nén đè. Đổi đường dẫn nếu lưu ZIP ở nơi khác.

**PowerShell**

```powershell
Expand-Archive -LiteralPath "$HOME/Downloads/ket_qua.zip" -DestinationPath . -Force
```

**Bash**

```bash
unzip -o "$HOME/Downloads/ket_qua.zip" -d .
```

Giữ ZIP ngoài repo. Nếu train local, dùng ngay kết quả trong bản clone.

## 2. Đối chiếu tệp trước khi nộp

| Tệp hoặc thư mục | Nội dung |
|---|---|
| `results/test_labels.xml`, `results/train_labels.xml` | Nhãn đã rà của 24 ảnh thật để so cấu hình và 30 ảnh thật để train. |
| `datasets/test_real/`, `datasets/real_train/` | Ảnh và nhãn YOLO do lệnh `labels` xuất. |
| `experiments/` | Hai cấu hình baseline, ít nhất bốn cấu hình thử và tệp loại ảnh synthetic nếu có dùng. |
| `datasets/<tên>/train.txt` | Danh sách ảnh của từng lượt, kể cả hai baseline. Giữ thêm `images/` và `labels/` nếu dùng augmentation offline. |
| `results/<tên>*` | JSON kết quả, `*_pred.json` trên ảnh thật, `*_misses.jpg` và `*_batch.jpg` của từng lượt. Giữ `*_augmented.jpg` nếu có `offline.copies`. |
| `results/test_synth/<tên>_pred.json` | Dự đoán trên 24 ảnh mô phỏng của từng lượt, kể cả hai baseline. |
| `REPORT.md` ở gốc repo, cùng cấp với `README.md` | Báo cáo đủ bốn mục và tên cấu hình đã chọn theo AP50 trên 24 ảnh thật. |

Ảnh synthetic gốc nằm trong `data/`. Augmentation lúc train được minh họa bằng `*_batch.jpg`. Nếu sửa cấu hình, seed hoặc danh sách ảnh sau khi chạy, hãy chạy lại lượt có thay đổi. Nếu sửa XML, chạy lại `labels` và các lượt train để kết quả dùng cùng bộ nhãn.

## 3. Kiểm, push và gửi link

Máy chỉ kiểm bài có thể cài `python -m pip install Pillow numpy`. Lệnh kiểm tra dùng CPU:

```bash
python scripts/lab.py check
```

Lệnh tính lại AP50 trên ảnh thật và ảnh mô phỏng, rồi đối chiếu dòng domain gap trong mục 2 của `REPORT.md`. Nếu kết quả cũ thiếu tệp dự đoán synth, chạy lại lượt đó với bản lab đã cập nhật và dùng cùng seed.

Khi thấy **Đạt kiểm tra**, kiểm `origin` đang trỏ về fork của bạn và kiểm danh sách file trước khi commit:

```bash
git remote -v
git add REPORT.md experiments results datasets scripts/augment.py
git diff --cached --name-only
```

Giữ trọng số, `work/` và `ket_qua.zip` trên máy. Sau đó:

```bash
git commit -m "Day 18: nộp bài"
git push
```

Mở link fork trong cửa sổ ẩn danh để kiểm quyền xem, rồi dán link vào mục Day 18 trên LMS.
