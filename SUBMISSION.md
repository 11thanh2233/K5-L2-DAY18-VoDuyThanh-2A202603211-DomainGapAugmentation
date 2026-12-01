# Nộp bài

Nộp **link repo GitHub public** lên mục Day 18 trên LMS trước **12:00 trưa Thứ Năm 03/12/2026** (giờ Việt Nam). Không nộp ZIP. Chấm theo **commit cuối cùng trước hạn**.

## Trong repo cần có

| Nội dung | Ở đâu |
|---|---|
| Nhãn test và train đã rà | `results/test_labels.xml`, `results/train_labels.xml` |
| Tập test và train thật đã chỉnh (định dạng YOLO) | `datasets/test_real/`, `datasets/real_train/` |
| Ảnh đã augmentation và danh sách trộn của từng thử nghiệm | `datasets/<tên>/` (`images/`, `labels/`, `train.txt`) |
| Cấu hình các thử nghiệm, danh sách ảnh đã loại | `experiments/` |
| Số đo, dự đoán, ảnh minh họa | `results/` |
| Quá trình train và kết quả | `REPORT.md` |

`train.txt` liệt kê đúng các ảnh đưa vào train. Ảnh synthetic gốc đã có trong `data/` nên không chép lại.
`mosaic`, `mixup`, `cutmix` và các phép trong `augment` sinh ảnh ngay lúc train, không lưu thành file; `results/<tên>_batch.jpg` là mẫu của chúng.

Mỗi thử nghiệm có `offline` thêm khoảng 5–20 MB. Chỉ giữ các thử nghiệm bạn nhắc tới trong report: muốn bỏ một thử nghiệm thì xóa cả `experiments/<tên>.json`, `results/<tên>*` và `datasets/<tên>/`.

## Kiểm và push

Train trên Colab hoặc Kaggle: tải `ket_qua.zip` (ô cuối notebook), chép vào gốc bản clone trên máy rồi giải nén đè:

```sh
unzip -o ket_qua.zip && rm ket_qua.zip
```

Windows PowerShell: `Expand-Archive ket_qua.zip -DestinationPath . -Force; Remove-Item ket_qua.zip`.

Lệnh `check` chạy trên máy bạn, không cần GPU. Nếu máy chưa cài gì:

```sh
pip install Pillow numpy
```

```sh
python scripts/lab.py check
```

Khi thấy **Đạt kiểm tra**:

```sh
git add REPORT.md experiments results datasets scripts/augment.py
git commit -m "Day 18: nộp bài"
git push
```

Cuối cùng mở link repo trong cửa sổ ẩn danh để chắc chắn người khác xem được, rồi dán link lên LMS.
