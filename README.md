# Day 18 · Domain gap và augmentation

Bài lab **cá nhân** · **Thứ Tư 02/12/2026, 13:30–17:30** · hạn nộp **12:00 trưa Thứ Năm 03/12/2026** (giờ Việt Nam) · **100 điểm**.

Bạn có ít ảnh đường thật và nhiều ảnh simulator (CARLA). Nhiệm vụ: làm cho **YOLO26n** phát hiện `car` và `person` trên ảnh thật tốt nhất có thể.

1. **Rà nhãn** 24 ảnh test và 30 ảnh train thật. Nhãn được model lớn (YOLO26x) gán sẵn và có lỗi.
2. Đo **baseline**: chỉ ảnh thật, chỉ ảnh synthetic.
3. Thử **augmentation** từ đơn giản đến nâng cao, **chọn lọc ảnh synthetic** và trộn với ảnh thật.
4. Đánh giá, kết luận trong [REPORT.md](REPORT.md) và nộp repo public kèm dữ liệu đã dùng.

## 1. Fork repo

1. Mở repo lớp: `https://github.com/VinUni-AI20k/K5-L2L3-Lab-Day18-DomainGap-Augmentation`.
2. Bấm **Fork**, đặt tên `Day18-<MSSV>`. Không đưa họ tên hay email vào tên repo hoặc nội dung bài.
3. Giữ repo ở chế độ **public**.

## 2. Nơi chạy

| Việc | Ở đâu |
|---|---|
| Rà nhãn, lọc ảnh synthetic | Máy cá nhân, mở file trong `offline/` bằng Chrome hoặc Edge. Không cần cài gì |
| Train | **Google Colab** hoặc **Kaggle** có GPU, dùng [day18.ipynb](day18.ipynb). Máy có GPU/chip Apple cũng được |

Mở notebook (cả hai đều miễn phí):

- **Colab:** *File → Open notebook → GitHub*, dán link fork, chọn `day18.ipynb`. Bật *Runtime → Change runtime type → T4 GPU*.
- **Kaggle:** tải `day18.ipynb` về, tạo notebook mới, *File → Import Notebook*. Ở *Settings* chọn *Accelerator → GPU T4 x2* và bật *Internet*. Cần xác minh số điện thoại trước, nên làm **trước buổi học**.

Tải repo về máy:

```sh
git clone https://github.com/<TAI_KHOAN>/Day18-<MSSV>.git
```

Train trên máy cá nhân (Python 3.12):

```sh
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/lab.py doctor
```

Windows PowerShell: `py -3.12 -m venv .venv` rồi `.\.venv\Scripts\Activate.ps1`.

## 3. Làm bài

Theo [GUIDE.md](GUIDE.md). Điểm ở [RUBRIC.md](RUBRIC.md), quy tắc ở [RULES.md](RULES.md), nộp ở [SUBMISSION.md](SUBMISSION.md).

## Dữ liệu

Ảnh cỡ 480×300, hai lớp `person` và `car`.

| Thư mục | Số lượng | Nhãn | Dùng để |
|---|---:|---|---|
| `data/images/test_real` | 24 | gán sẵn, **bạn rà** | Đánh giá model |
| `data/images/real_train` | 30 | gán sẵn, **bạn rà** | Train |
| `data/images/synth` | 448 | có sẵn (từ simulator) | Train, bạn chọn lọc |
| `data/images/test_synth` | 24 | có sẵn | Đo gap |
| `data/objects` | 161 car, 442 person | | Vật thể cắt sẵn từ simulator để dán vào ảnh |
| `data/synth.csv` | 448 dòng | | Map, ngày/đêm, mưa, sương, số vật thể của từng ảnh synthetic |
