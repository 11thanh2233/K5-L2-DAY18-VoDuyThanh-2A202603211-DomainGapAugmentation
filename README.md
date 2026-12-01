# Day 18 · Domain gap và augmentation

Bài lab **cá nhân** · **Thứ Tư 02/12/2026, 13:30–17:30** · hạn nộp **12:00 trưa Thứ Năm 03/12/2026** (giờ Việt Nam) · **100 điểm**.

Dùng ảnh đường thật và ảnh mô phỏng (synthetic) từ CARLA để cải thiện khả năng phát hiện `car` và `person` của **YOLO26n** trên ảnh thật.

1. **Rà nhãn** 24 ảnh thật để so cấu hình (`test_real`) và 30 ảnh thật để train. YOLO26x đã gán nhãn sơ bộ.
2. Chạy hai **baseline** (mốc so sánh), một lượt chỉ dùng ảnh thật và một lượt chỉ dùng ảnh mô phỏng.
3. Trộn hai nguồn ảnh và thử **augmentation** (biến đổi ảnh huấn luyện).
4. Ghi kết quả trong [REPORT.md](REPORT.md) rồi làm theo [hướng dẫn nộp bài](SUBMISSION.md).

## 1. Fork repo

1. Mở repo lớp: `https://github.com/VinUni-AI20k/K5-L2L3-Lab-Day18-DomainGap-Augmentation`.
2. Bấm **Fork**, đặt tên theo [mẫu K5 cho Level của bạn](SUBMISSION.md#tên-repo).
3. Giữ repo ở chế độ **public**.

## 2. Nơi chạy

| Việc | Ở đâu |
|---|---|
| Rà nhãn, lọc ảnh synthetic | Máy cá nhân, mở file trong `offline/` bằng Chrome hoặc Edge. Không cần cài gì |
| Train | **Google Colab** hoặc **Kaggle** có GPU, dùng [day18.ipynb](day18.ipynb). Máy có GPU/chip Apple cũng được |

Mở notebook (cả hai đều miễn phí):

- **Colab:** *File → Open notebook → GitHub*, dán link fork, chọn `day18.ipynb`. Bật *Runtime → Change runtime type → T4 GPU*.
- **Kaggle:** tải `day18.ipynb` về, tạo notebook mới, *File → Import Notebook*. Ở *Settings* chọn *Accelerator → GPU T4 x2* và bật *Internet*. Cần xác minh số điện thoại trước, nên làm **trước buổi học**.

Clone fork về máy để mở công cụ rà nhãn và nộp bài. Thay `TAI_KHOAN` và `TEN_REPO` bằng thông tin fork của bạn.

```sh
git clone https://github.com/TAI_KHOAN/TEN_REPO.git
cd TEN_REPO
```

Để train trên máy cá nhân, cài Python 3.12 và chạy khối lệnh phù hợp ở gốc repo. Nếu train trên Colab hoặc Kaggle, ô setup sẽ cài thư viện trong notebook.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/lab.py doctor
```

**macOS hoặc Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/lab.py doctor
```

## 3. Làm bài

Theo [hướng dẫn thực hành](GUIDE.md) và [checkpoint](CHECKPOINTS.md) để biết đầu ra từng bước. Điểm ở [RUBRIC.md](RUBRIC.md), quy tắc ở [RULES.md](RULES.md), nộp ở [SUBMISSION.md](SUBMISSION.md).

## Dữ liệu

Ảnh cỡ 480×300, hai lớp `person` và `car`.

| Thư mục | Số lượng | Nhãn | Dùng để |
|---|---:|---|---|
| `data/images/test_real` | 24 | gán sẵn, **bạn rà** | So và chọn cấu hình |
| `data/images/real_train` | 30 | gán sẵn, **bạn rà** | Train |
| `data/images/synth` | 448 | có sẵn (từ simulator) | Train, bạn chọn lọc |
| `data/images/test_synth` | 24 | có sẵn | Đo gap |
| `data/objects` | 161 car, 442 person | | Vật thể cắt sẵn từ simulator để dán vào ảnh |
| `data/synth.csv` | 448 dòng | | Map, ngày/đêm, mưa, sương, số vật thể của từng ảnh synthetic |

## Góp ý bài lab (30 giây)

[Mở form góp ý bài lab](https://docs.google.com/forms/d/e/1FAIpQLSd8Mh7YkGEn-hnaePgbli4KqJ8-rkzCrFOIjr3YyCcrDs1UHA/viewform)
