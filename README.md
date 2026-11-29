# Day 18 · Synthetic II: domain gap và augmentation

Bài thực hành trên lớp · **Thứ Tư, 02/12/2026, 13:30–17:30** · **100 điểm**.

Sửa box trên ảnh thật, đo chênh lệch recall giữa hai tập test, kiểm lô synthetic, gắn thẻ điều kiện và sửa nhãn sau augmentation. Điền sáu ô trong [Phiếu nhận lô](submission/PHIEU_NHAN_LO.md). Nộp một tệp ZIP trước **17:30** theo [SUBMISSION.md](SUBMISSION.md).

## 1. Chuẩn bị

- Cài Python 3.12 trước giờ học. Trên Windows, chọn **Windows installer (64-bit)** của bản 3.12.x. Trong bộ cài, bật **Add python.exe to PATH** và cài Python Launcher. Trên macOS, mở gói **macOS 64-bit universal2 installer** của bản 3.12.x rồi làm theo các bước cài. [Trang tải Python](https://www.python.org/downloads/)
- Cài Git cho hệ điều hành đang dùng. Đóng và mở lại PowerShell hoặc Terminal sau khi cài Python hay Git. [Trang tải Git](https://git-scm.com/downloads)
- Tuyến mặc định dùng trình duyệt Chrome hoặc Edge. Tuyến này chạy từ tệp HTML trên máy. Dữ liệu có sẵn trong repo. Máy 8–16 GB RAM dùng được và không cần GPU.
- Dùng trình soạn thảo văn bản để điền phiếu Markdown, ví dụ Notepad trên Windows hoặc TextEdit ở chế độ văn bản thuần trên macOS. Giữ tên tệp và mã hóa UTF-8 khi lưu.
- Với CVAT cục bộ đã sẵn sàng, có thể dùng cho T1–T3 và nhận cùng thang điểm. Nếu vướng quá 3 phút, chuyển sang editor. T5 dùng editor trên cả hai tuyến. [Cài và dùng CVAT cục bộ](cvat/SETUP.md)

## 2. Clone và cài Pillow

Chọn thư mục ngắn, có quyền ghi, ưu tiên tên không dấu và không có dấu cách. Ví dụ `C:\l23\day18` hoặc `~/l23/day18`. Nếu không ghi được vào `C:\l23`, dùng một thư mục ngắn trong thư mục người dùng. Đặt đường dẫn có dấu cách trong dấu ngoặc kép. Chạy từng dòng trong khối đúng hệ điều hành. Nếu một dòng báo lỗi, xem bảng bên dưới trước khi chạy tiếp.

URL repo lớp được đăng trên [LMS VinUni](https://aithucchien.vinuni.edu.vn/) trước giờ học. Trong lệnh clone bên dưới, thay cả phần `https://github.com/VinUni-AI20k/K5-L2L3-Lab-Day18-DomainGap-Augmentation.git`, gồm cả dấu `<` và `>`, bằng URL HTTPS đã đăng. Nếu đã clone, mở thư mục đó và bỏ qua lệnh clone. Chạy các lệnh làm bài tại thư mục có `requirements.txt`.

### Windows · PowerShell

```powershell
git --version
py -3.12 --version
New-Item -ItemType Directory -Force C:\l23
Set-Location C:\l23
git clone https://github.com/VinUni-AI20k/K5-L2L3-Lab-Day18-DomainGap-Augmentation.git day18
Set-Location day18
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.\.venv\Scripts\python.exe scripts/lab.py doctor
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

### macOS · Terminal

```sh
git --version
python3.12 --version
mkdir -p ~/l23
cd ~/l23
git clone https://github.com/VinUni-AI20k/K5-L2L3-Lab-Day18-DomainGap-Augmentation.git day18
cd day18
python3.12 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python scripts/lab.py doctor
.venv/bin/python -m unittest discover -s tests
```

Chạy lệnh tại thư mục `day18`, nơi có `requirements.txt` và `scripts/`. Để dán nguyên lệnh bắt đầu bằng `python` trong các trang còn lại, chạy `.\.venv\Scripts\Activate.ps1` trên Windows hoặc `source .venv/bin/activate` trên macOS. Mỗi khi mở terminal mới, vào lại `day18` và chạy lệnh này.

Nếu PowerShell chặn script kích hoạt, thay chữ `python` đầu mỗi lệnh bằng `.\.venv\Scripts\python.exe`. Trên macOS cũng có thể dùng `.venv/bin/python` theo cách này.

### Khi cài đặt gặp lỗi

| Dấu hiệu | Cách xử lý |
|---|---|
| Thiếu lệnh `git`, `py` hoặc `python3.12` | Mở lại terminal rồi kiểm tra đã cài đúng Git và Python 3.12. Nếu Windows thiếu `py` nhưng `python --version` hiện 3.12.x, dùng `python -m venv .venv` để tạo venv. |
| Clone bị từ chối hoặc báo thư mục đã tồn tại | Kiểm tra quyền vào repo lớp. Nếu đã clone đủ, vào thư mục đó và dùng lại. Nếu không lấy được repo, báo TA để nhận bản của lớp. Giữ bản đang làm khi chuyển thư mục. |
| Không tạo được venv, không có wheel hoặc thấy `Thiếu Pillow` | Kiểm tra bản Python 3.12 và quyền ghi vào thư mục. Chạy lại lệnh cài bằng Python trong `.venv`. Nếu vẫn lỗi, gửi dòng lỗi cho TA để kiểm tra môi trường. |
| `doctor` báo thiếu tệp, ảnh sai hoặc unittest báo lỗi | Kiểm tra đang ở gốc repo và đã lấy đủ bản lớp. Báo TA kèm dòng lỗi và tên tệp. Sao lưu `submission/` trước khi thay bản cài. |
| Tiếng Việt hiển thị sai trên Windows | Dùng PowerShell trong Windows Terminal. Nếu dùng Command Prompt, chạy `chcp 65001` rồi thử lại. Lưu CSV và Markdown bằng UTF-8. |

### Nếu dùng Git để lưu bản làm trên máy

Bài nộp là ZIP. Chỉ cần đặt thông tin tác giả nếu dùng `git commit` để lưu tiến độ. Thay `TEN_TAI_KHOAN` và `EMAIL_NOREPLY` bằng tên tài khoản GitHub và địa chỉ noreply trong **Settings → Emails**. Chạy tại gốc repo. Nếu Git báo thiếu danh tính, chạy ba lệnh này rồi thử commit lại.

```sh
git config --local user.name "TEN_TAI_KHOAN"
git config --local user.email "EMAIL_NOREPLY"
git var GIT_AUTHOR_IDENT
```

## 3. Bắt đầu làm bài

1. Mở [GUIDE.md](GUIDE.md) cùng [CHECKLIST.md](CHECKLIST.md).
2. Theo [CHECKPOINTS.md](CHECKPOINTS.md) để chuyển bài đúng giờ. Xem cách tính điểm trong [RUBRIC.md](RUBRIC.md).
3. Giữ dữ liệu gốc theo [RULES.md](RULES.md). Lưu các tệp của bài trong `submission/` và nộp theo [SUBMISSION.md](SUBMISSION.md).
