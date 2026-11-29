# Nộp bài · Day 18

Nộp một tệp **`day18_MSHV.zip` trước 17:30 ngày 02/12/2026 (giờ Việt Nam)**. Nộp lên mục Day 18 trên LMS của lớp. Nếu LMS không dùng được, chuyển cùng tệp ZIP cho TA trước hạn.

## Kiểm và tạo ZIP

1. Điền cả sáu ô trong `submission/PHIEU_NHAN_LO.md`. Viết câu trả lời bên dưới dòng gợi ý bắt đầu bằng `>`. Ở ô ⑥, điền cả bảng số liệu. Giữ nguyên sáu đề mục ①–⑥. Dẫn tên tệp, ID hoặc nguồn số liệu ở mỗi ô.
2. Đóng tệp CSV trong Excel sau khi lưu. Kiểm tra tên và vị trí các tệp đã tải từ editor. Chạy hai lệnh bằng Python trong `.venv`, tại gốc repo. Thay `MSHV` bằng mã học viên, dài 1–32 ký tự ASCII, bắt đầu bằng chữ hoặc số. Các ký tự còn lại có thể là chữ, số, gạch ngang hoặc gạch dưới.

   ```sh
   python scripts/check_submission.py
   python scripts/lab.py pack --id MSHV
   ```

3. Nếu lớp được thông báo rút gọn, thêm cùng danh sách mã bài vào hai lệnh. Ví dụ cú pháp khi lớp rút gọn T1 và T3.

   ```sh
   python scripts/check_submission.py --cut "T1,T3"
   python scripts/lab.py pack --id MSHV --cut "T1,T3"
   ```

4. Checker hiện **Đạt kiểm tra định dạng** khi tệp và các trường cần thiết đã hợp lệ. Khi thấy **Lỗi định dạng**, đọc tên tệp và dòng lỗi, sửa rồi chạy lại. Nếu lỗi ở đầu vào của pack hoặc vẫn vướng sát giờ, báo TA ngay. Checker chạy trên máy và kiểm tệp cùng phần đã điền. Xem [RUBRIC.md](RUBRIC.md) để biết điểm được tính theo nội dung nào.
5. Khi thấy **Đã tạo day18_…zip**, tìm tệp ở gốc repo và nộp bản vừa tạo. Nếu có bản ZIP từ lần trước, kiểm tra tên và thời gian sửa để chọn đúng bản. Kiểm tra LMS đã nhận tệp.

## Lưu CSV bằng Excel

- Giữ dòng tiêu đề theo mẫu. Đặt cột ID và các mã dạng text nếu Excel tự đổi giá trị. Nếu mở ra một cột, dùng **Data → From Text/CSV**, chọn UTF-8 và đúng dấu phân cột.
- Dùng **Save As** và chọn loại **CSV UTF-8**. Nếu Excel hỏi có giữ định dạng CSV không, chọn giữ CSV. Một số máy dùng dấu chấm phẩy để ngăn cột. Script đọc được cả dấu phẩy và dấu chấm phẩy, BOM ở đầu tệp và kiểu xuống dòng Windows. Giữ nguyên phần mở rộng `.csv` và tên tệp.
- Chấp nhận chữ hoa và khoảng trắng quanh ID và mã lựa chọn, ví dụ ` TRUE `. Trong ô phần trăm, có thể ghi `%` sau số. Số đếm nguyên có thể dùng dạng `26,0` hoặc `26.0`.
- Với báo lỗi số cột, mở lại CSV và kiểm tra tiêu đề cùng dấu phân cột. Với báo lỗi mã hóa, lưu lại dạng CSV UTF-8. Đóng Excel rồi chạy checker lại. Các bảng do script tính có thể tạo lại bằng lệnh của bài nếu bị đổi cột hoặc số.

## Các tệp có trong ZIP

```text
meta.json
submission/
  PHIEU_NHAN_LO.md
  t1_boxes.xml
  t1_gap.csv
  t2_format.csv
  t2_review.csv
  t3_tags.xml
  t3_coverage.csv
  mix/
    train_000.txt
    train_050.txt
    train_100.txt
    train_400.txt
    val.txt
    test.txt
  t5_parents.csv
  t5_run.csv
  t5_review.csv
  t5_belt.png
  t5_wheel.png
  t5_masks.csv
work/aug/
  vNN.txt
scripts/
  flip_todo.py
```

`vNN.txt` đại diện cho các TXT được dẫn trong `t5_run.csv`. Giữ chúng ở vị trí do lần chạy tạo. `scripts/flip_todo.py` chỉ được đóng gói khi dùng `--flip todo`. `meta.json` do lệnh `pack` tạo với mã học viên và danh sách bài rút gọn. Lệnh `pack` lưu CSV ở UTF-8 và chuẩn hóa hai mask về PNG một kênh. Dùng ZIP do lệnh tạo để nộp.
