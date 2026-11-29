# CVAT cục bộ · Day 18

Tuyến mặc định là editor trong trình duyệt. CVAT là lựa chọn cho T1–T3 nếu đã sẵn sàng trên máy. Thiết lập và vòng xuất–nhập CVAT **cần kiểm tra** trước khi dùng. Sau 3 phút bị vướng, tiếp tục bằng editor. T5 dùng editor trên cả hai tuyến. [Hướng dẫn dùng editor](../GUIDE.md#dùng-editor)

## 0. Chuẩn bị CVAT trước buổi học

1. **Windows.** Cài Docker Desktop và khởi động lại máy nếu trình cài đặt yêu cầu. Mở Docker Desktop. Vào **Settings → General**, bật **Use the WSL 2 based engine**. Nếu chạy lệnh trong Ubuntu trên WSL2, bật bản Ubuntu đó ở **Settings → Resources → WSL Integration**.
2. **macOS.** Cài Docker Desktop đúng bản cho chip Apple hoặc Intel. Mở ứng dụng để cấp quyền lần đầu. Trên máy Apple Silicon, kiểm tra Docker Desktop chạy được image `linux/amd64` nếu image yêu cầu. Bật **Use Rosetta for x86/amd64 emulation** trong **Settings → General** nếu tùy chọn có sẵn. Nếu gặp lỗi kiến trúc, chuyển sang editor.
3. Mở lại terminal sau khi cài. Chạy `docker --version` và `docker compose version` để kiểm tra cả hai lệnh. Với máy 8 GB RAM, đóng ứng dụng và tab thừa trước khi mở CVAT.
4. Chọn thư mục cha có quyền ghi, **bên ngoài repo Day 18**. Dùng PowerShell hoặc Terminal để clone CVAT tại tag của bài và chạy Compose. Lần đầu cần chờ Compose lấy image. Làm việc này trước buổi học nếu chọn CVAT.

   ```sh
   git clone --branch v2.81.0 https://github.com/cvat-ai/cvat.git cvat-local
   cd cvat-local
   docker compose up -d
   docker exec -it cvat_server bash -ic 'python3 ~/manage.py createsuperuser'
   ```

5. Mở `http://localhost:8080` rồi đăng nhập bằng tài khoản cục bộ vừa tạo. Giữ thông tin đăng nhập ngoài bài nộp. Khi kết thúc, chạy `docker compose down` từ `cvat-local`. Để mở lại, chạy `docker compose up -d` tại đó.

Nếu Docker chưa phản hồi, mở Docker Desktop và đợi engine khởi động. Nếu Windows báo lỗi virtualization, kiểm tra WSL2, **Virtual Machine Platform** và tùy chọn ảo hóa trong BIOS/UEFI. Nếu CVAT chưa mở, chạy `docker compose ps` để xem dịch vụ đã lên, rồi tải lại trang. Nếu cổng 8080 bận hoặc máy thiếu RAM, dùng editor nếu chưa xử lý xong sau 3 phút.

## 1. Tạo task và nạp nhãn

Quay lại gốc repo Day 18, dùng Python trong `.venv`. Chạy lệnh ứng với task cần làm.

```sh
python scripts/lab.py task t1
python scripts/lab.py task t2
python scripts/lab.py task t3
```

| Bài | Tên task | Thư mục ảnh | Số ảnh | Nhãn nháp |
|---|---|---|---:|---|
| T1 | Sửa box thật | `work/t1/images/` | 10 | `cvat/t1_prelabels.xml` |
| T2 | Duyệt lô synthetic | `work/t2/images/` | 24 | `cvat/t2_prelabels.xml` |
| T3 | Gắn thẻ điều kiện | `work/t3/images/` | 20 | Task trống |

1. Trong **Tasks**, chọn **Create new task**. Nhập tên theo bảng. Ở **Labels → Raw**, dán toàn bộ nội dung `cvat/labels.json`, rồi bấm **Done**. File tạo các lớp rectangle, thuộc tính `box_id` và các lớp tag cần cho bài.
2. Thêm các ảnh trong đúng thư mục ở bảng vào **Select files**, rồi **Submit**. Giữ số ảnh của task theo bảng kể cả khi lớp làm phần rút gọn. Chọn các ID cần làm theo `data/tasks.csv`.
3. Từ trang task T1 hoặc T2, chọn **Actions → Upload annotations → CVAT 1.1**. Chọn tệp XML thô tương ứng. Đợi import xong rồi mở job. Kiểm tra số ảnh và box ở ảnh đầu. Ở T2, chọn một box và kiểm tra có giá trị `box_id` trong thuộc tính.
4. **T1** dùng rectangle `person` và `car` trong chế độ **Shape**. Chỉnh theo [hướng dẫn T1](../GUIDE.md#t1--đo-khoảng-cách--25-phút--20-điểm). **T2** xem overlay và `box_id`, rồi điền `submission/t2_review.csv` trực tiếp. **T3** dùng công cụ **Tag** để đặt thẻ cho ảnh. Chọn đúng một trong `ngay` hoặc `dem`, rồi thêm thẻ thời tiết khi thấy.

Nếu số ảnh sai, tạo đúng task từ thư mục tương ứng. Nếu upload lỗi hoặc không thấy box hay `box_id`, kiểm tra task, nhãn Raw và đúng tệp XML. Nếu vẫn vướng, dùng editor của bài.

## 2. Xuất và chuẩn hóa T1, T3

1. Lưu thay đổi trong job. Về trang task và chọn **Actions → Export task dataset → CVAT for images 1.1**. Tắt **Save images**. Vào **Requests** và chọn **Download** khi yêu cầu đã xong.
2. Chuyển ZIP tải về vào `work/`. Đặt tên `t1_export.zip` hoặc `t3_export.zip` theo bài. Giữ ZIP nguyên để script đọc `annotations.xml` ở gốc của ZIP. Chạy lệnh tương ứng tại gốc repo.

   ```sh
   python scripts/lab.py normalize t1 work/t1_export.zip
   python scripts/lab.py normalize t3 work/t3_export.zip
   ```

3. Kết quả là `submission/t1_boxes.xml` hoặc `submission/t3_tags.xml`. Với T1 rút gọn, thêm `--cut T1` vào lệnh T1. Với T3 rút gọn, thêm `--cut T3` vào lệnh T3 và dùng cùng cờ khi chạy `coverage`. Tiếp tục tính bảng theo [GUIDE.md](../GUIDE.md).

Nếu chưa tải được, đợi yêu cầu hoàn tất rồi mở lại **Requests**. Nếu script báo sai định dạng, xuất lại bằng **CVAT for images 1.1**. Nếu báo thiếu hoặc trùng ảnh, kiểm tra tên và số ảnh của đúng task rồi xuất lại. Giữ ảnh đã rà không có box dưới dạng ảnh trống trong XML T1. Nếu CVAT bỏ ảnh trống khi xuất và script báo thiếu ảnh, chuyển sang editor để lưu XML của bài.
