# Hướng dẫn thực hành

Chạy lệnh ở gốc repo.

| Giờ (02/12) | Phần |
|---|---|
| 13:30–13:50 | 0. Fork, tải repo, mở Colab hoặc Kaggle |
| 13:50–14:45 | 1. Rà nhãn test và train |
| 14:45–15:05 | 2. Baseline và đo gap |
| 15:05–15:15 | Nghỉ |
| 15:15–16:35 | 3. Augmentation và trộn synthetic |
| 16:35–17:15 | 4. Đánh giá và viết report |
| 17:15–17:30 | Kiểm repo và push |

Chưa xong trên lớp thì làm tiếp, push trước **12:00 trưa 03/12**.

## 1. Rà nhãn

Mở bằng Chrome hoặc Edge, từ thư mục repo đã tải về:

- `offline/label_test.html`: 24 ảnh test
- `offline/label_train.html`: 30 ảnh train

Nhãn do YOLO26x gán sẵn. **Xem từng ảnh một.** Model hay bỏ sót vật nhỏ hoặc bị che, gán thừa, và gán người đang đi xe thành `person`.

Quy tắc nhãn:

- `car`: ô tô con, SUV, bán tải, van, xe tải.
- `person`: người đi bộ hoặc đứng.
- Bỏ: xe buýt, người đang đi xe đạp hoặc xe máy, vật nhỏ hơn khoảng 12×12 pixel.
- Box sát **phần nhìn thấy**.

Thao tác: kéo chuột vùng trống để vẽ, bấm vào box để chọn, kéo góc vàng để sửa, `Delete` để xóa, phím `C` / `P` đổi lớp, lăn chuột để phóng to. Trang lưu nháp trong trình duyệt.

Xong mỗi trang: bấm **Tải XML** và chép vào `results/` (`test_labels.xml`, `train_labels.xml`).

```sh
python scripts/lab.py labels
```

Lệnh in số box bạn đã giữ, chỉnh, thêm, xóa, ghi ảnh soát `results/test_labels.jpg`, `train_labels.jpg` và tạo `datasets/test_real/`, `datasets/real_train/`. **Chốt nhãn trước khi train.** Sửa nhãn sau đó thì phải train lại tất cả.

Nếu train trên Colab hoặc Kaggle: commit và push hai file XML lên fork **trước** khi chạy notebook.

## 2. Baseline và gap

```sh
python scripts/lab.py train real_only
```

```sh
python scripts/lab.py train synth_only
```

- **AP50** (0–100): chỉ số chính, đúng khi cùng lớp và IoU ≥ 0,5. Recall và precision tính ở ngưỡng tin cậy 0,25.
- **Gap** của `synth_only` = AP50 trên `test_synth` − AP50 trên `test_real`.

Mở `results/synth_only_misses.jpg` (xanh: tìm được, đỏ: bỏ sót, vàng: dự đoán). Ảnh thật khác ảnh simulator ở đâu: màu, độ nét, kích thước vật, số vật mỗi ảnh, bối cảnh?

## 3. Augmentation và trộn synthetic

Mỗi thử nghiệm là một file `experiments/<tên>.json`:

```json
{
  "note": "Trộn ảnh thật với 200 ảnh synthetic ban ngày vì ảnh test chủ yếu là ban ngày.",
  "real": 3,
  "synth": {"count": 200, "night": 0},
  "augment": {"fliplr": 0.5, "hsv_v": 0.4, "scale": 0.5},
  "offline": {},
  "iterations": 400,
  "imgsz": 480,
  "freeze": 10
}
```

```sh
python scripts/lab.py train <tên>
```

```sh
python scripts/lab.py compare
```

### Chọn và trộn dữ liệu

| Mục | Ý nghĩa |
|---|---|
| `real` | Số lần lặp 30 ảnh thật (0–10). `3` = 90 lượt ảnh thật |
| `synth.count` | Số ảnh synthetic lấy vào (0–448) |
| `synth.night`, `rain`, `fog` | `0` hoặc `1`: lọc theo điều kiện |
| `synth.min_car`, `min_person` | Chỉ lấy ảnh có ít nhất từng ấy vật |
| `synth.exclude` | File danh sách ảnh bỏ đi, ví dụ `"experiments/synth_exclude.txt"` |

Mở `offline/synth.html` để xem 448 ảnh, bấm loại những ảnh bạn cho là không giúp ích rồi tải `synth_exclude.txt`.

### Augmentation

| Mức | Mục trong file | Làm gì |
|---|---|---|
| Đơn giản, lúc train | `augment` | `hsv_h`, `hsv_s`, `hsv_v`, `fliplr`, `flipud`, `degrees`, `translate`, `scale`, `shear`, `perspective` |
| Đơn giản, tạo thêm ảnh | `offline` | `copies` (1–2), `brightness`, `contrast`, `saturation`, `grayscale`, `gamma`, `blur`, `noise`, `jpeg` |
| Nâng cao, ghép ảnh | `augment` | `mosaic`, `mixup`, `cutmix` |
| Nâng cao, dán vật thể | `offline` | `paste_car`, `paste_person`: cắt vật từ simulator, dán cỡ nhỏ vào ảnh |
| Nâng cao, đổi phong cách | `offline` | `style`: `"hist"` hoặc `"fda"`, mượn màu từ ảnh train thật |

`offline` cần `copies` ≥ 1. `offline.apply_to` chọn ảnh được biến đổi: `"all"`, `"real"` hoặc `"synth"`.

Cấu hình train: `iterations` (100–1600), `imgsz` (480 hoặc 640), `freeze` (0–22: số tầng đầu của model giữ nguyên).

Sau mỗi lần train, mở:

- `results/<tên>_batch.jpg`: ảnh **thật sự** đưa vào model. Vật thể còn nhận ra không, box còn đúng không?
- `results/<tên>_augmented.jpg`: trái là gốc, phải là bản biến đổi.
- `results/<tên>_misses.jpg`: còn bỏ sót gì?

### Cần có

Ngoài hai baseline, ít nhất **4 thử nghiệm**, trong đó:

- trộn ảnh thật với synthetic, và thử ít nhất **hai số lượng** synthetic khác nhau;
- một thử nghiệm chỉ dùng augmentation **đơn giản**;
- một thử nghiệm dùng augmentation **nâng cao**.

Viết giả thuyết vào `note` **trước khi** chạy. Mỗi lần chỉ đổi một thứ so với một lần trước, rồi mới ghép những thứ có ích.

Test chỉ có 24 ảnh nên chênh vài điểm có thể là nhiễu. Kiểm bằng `--seed 1` (kết quả cũ bị ghi đè, ghi số lại trước):

```sh
python scripts/lab.py train <tên> --seed 1
```

## 4. Đánh giá và report

Điền [REPORT.md](REPORT.md) rồi:

```sh
python scripts/lab.py check
```

## Khi gặp lỗi

| Dấu hiệu | Cách xử lý |
|---|---|
| `Chưa cài ultralytics` | `pip install -r requirements.txt` |
| Train rất chậm, thiết bị `cpu` | Colab: *Runtime → Change runtime type → T4 GPU*. Kaggle: *Settings → Accelerator → GPU T4 x2* |
| Kaggle không `git clone` hoặc `pip install` được | *Settings* → bật *Internet* |
| Kaggle báo lỗi CUDA `no kernel image` | Đổi *Accelerator* sang *GPU T4 x2* thay vì P100 |
| Hết bộ nhớ GPU | Đóng notebook khác, hoặc dùng `imgsz` 480 |
| Trang rà nhãn không hiện ảnh | Mở file trong thư mục repo đã tải đủ, không mở trên web GitHub |
| Muốn làm lại nhãn đã tải | Mở trang, bấm **Mở XML đã lưu** |
