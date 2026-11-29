# Rubric · Day 18

**100 điểm trong buổi học 02/12/2026.** CVAT và editor dùng cùng tiêu chí ở T1–T3. Flip `given` và `todo` dùng cùng tiêu chí ở T5.

| Bài | Hạng mục | Điểm | Bằng chứng trong ZIP |
|---|---|---:|---|
| T1 | Sửa lỗi thiếu box, box quá rộng, sai lớp và box thừa | 8 | `t1_boxes.xml` |
| T1 | Box đúng lớp và sát phần nhìn thấy, tính micro F1 | 4 | `t1_boxes.xml` |
| T1 | Đúng TP, FN, support, recall và gap có dấu cho hai lớp | 4 | `t1_gap.csv` |
| T1 | Diễn giải theo phạm vi hai mẫu test và nêu một khác biệt quan sát được | 4 | Ô ① |
| | **Tổng T1** | **20** | |
| T2 | Kết quả kiểm cả lô, đúng số đếm và ID theo scenario và mã | 8 | `t2_format.csv` |
| T2 | Duyệt đúng ảnh lỗi, gồm box, loại lỗi, cách xử lý và ghi chú ngắn | 12 | `t2_review.csv` |
| T2 | Duyệt đúng ảnh đạt | 4 | `t2_review.csv` |
| T2 | Quyết định nhận lô có số liệu và ví dụ, kèm thay đổi cấu hình generator phù hợp | 6 | Ô ② |
| | **Tổng T2** | **30** | |
| T3 | Tag điều kiện đúng theo ảnh | 6 | `t3_tags.xml` |
| T3 | Đếm đúng theo nguồn và tag, đúng mẫu số và phần trăm | 2 | `t3_coverage.csv` |
| T3 | Chọn một điều kiện thật cần thu thêm, có số đếm, mẫu số và phạm vi | 2 | Ô ③ |
| | **Tổng T3** | **10** | |
| T4 | Bốn danh sách train đúng và lồng nhau. Val và test chỉ gồm ảnh thật đúng vai trò | 6 | Sáu tệp TXT trong `mix/` |
| T4 | Chọn tỉ lệ cao nhất thỏa mốc recall tổng thể, có số liệu từ bảng | 4 | Ô ④ |
| | **Tổng T4** | **10** | |
| T5 | Duyệt ảnh gốc đúng, có lý do | 3 | `t5_parents.csv` |
| T5 | Lần chạy và nhãn flip đúng, gồm vị trí box và lớp hướng | 3 | `t5_run.csv` và TXT của các biến thể |
| T5 | Duyệt đúng biến thể cần sửa hoặc loại, có lý do dựa trên ảnh | 4 | `t5_review.csv` |
| T5 | Duyệt đúng biến thể có thể giữ, có lý do dựa trên ảnh | 2 | `t5_review.csv` |
| T5 | Hình dạng mask belt | 3 | `t5_belt.png` |
| T5 | Thuộc tính mask belt | 1 | `t5_masks.csv` |
| T5 | Hình dạng mask wheel | 3 | `t5_wheel.png` |
| T5 | Thuộc tính mask wheel | 1 | `t5_masks.csv` |
| | **Tổng T5** | **20** | |
| T6 | Tính mức tăng theo chi phí ở hai đoạn và so sánh hai lựa chọn trong ca slide 70 | 4 | Ô ⑥ |
| T6 | Chọn đợt gán có điều kiện ảnh, số ảnh và quy tắc dừng theo ngưỡng lợi ích hoặc ngân sách | 4 | Ô ⑥ |
| T6 | Hoàn thành sáu ô và dẫn bằng chứng ở mỗi ô | 2 | Ô ①–⑥ |
| | **Tổng T6** | **10** | |
| | **Tổng** | **100** | |

## Cách tính

- **Box T1.** Mỗi loại lỗi cần sửa có tối đa 2 điểm. Khi xóa box thừa, vẫn giữ box đúng trên ảnh nếu có. Box quá rộng cần thu về IoU ≥ 0,75 với box chuẩn. IoU là diện tích giao chia cho diện tích hợp. Khi tính micro F1, box cần đủ 144 px², đúng lớp và đạt IoU ≥ 0,50 trong cùng ảnh. Mỗi box chỉ ghép một lần. Điểm chất lượng bằng `4 × micro F1` trên các ảnh được giao. Bản nháp giữ nguyên chỉ có thể nhận điểm chất lượng box, tối đa 4 điểm.
- **Duyệt và tag.** Mỗi nhóm được tính theo tỉ lệ dòng hoặc ảnh đúng. Ở T2, ảnh đạt dùng `dat` và để trống box cùng cách xử lý. Ở T5, xét biến thể tương ứng với ảnh gốc đạt QC. Biến thể thiếu trong phần được giao tính là chưa duyệt. TA đối chiếu ghi chú và lý do bắt buộc với ảnh.
- **Quyết định T2.** Cả ba quyết định đều có thể đạt điểm tối đa nếu có số liệu đúng mẫu số, ví dụ, lý do phù hợp với quyết định và thay đổi generator gắn với lỗi. Dùng tỉ lệ duyệt để mô tả phần ảnh đã xem.
- **Số liệu và flip.** T1 có 2 điểm cho mỗi dòng lớp đúng. T2 có 2 điểm cho mỗi scenario kiểm định dạng đúng. T3 chia đều 2 điểm cho các dòng bảng đúng theo tag đã xuất. T4 có 1 điểm cho mỗi danh sách đúng theo kết quả lệnh `mix`. T5 có 1 điểm cho log khớp với lần chạy và 1 điểm cho TXT flip đúng của mỗi ảnh gốc đạt QC. Sai số cho phép là 0,1 điểm phần trăm với tỉ lệ, 1 ảnh cho mỗi điểm phần trăm với chi phí T6, và `1e-5` với tọa độ YOLO.
- **Mask T5.** Mỗi mask có 1 điểm thuộc tính và tối đa 3 điểm hình dạng. Hình dạng cần IoU toàn mask ≥ 0,75. Chấm phần pixel sai trong bản nháp đã sửa đúng, bỏ qua dải sát biên chuẩn vài pixel. Sửa đúng từ 75% được 3 điểm, từ 55% được 2 điểm, từ 35% được 1 điểm. Giữ nguyên nháp được 0 điểm hình dạng.
- **Phép tính T6.** Mỗi kết quả tăng hoặc chi phí ở hai đoạn được 0,75 điểm. Mỗi kết quả ở ca 300 ảnh được 0,5 điểm.
- **Rút gọn.** Chấm trên phần được giao sau thông báo chung. Mục giảm số ảnh vẫn có đủ điểm tối đa. Tệp thiếu ảnh hưởng đến mục dùng tệp đó.
- **Kiểm trên máy.** Checker kiểm định dạng, ID và phần đã điền. Điểm dựa trên nhãn, số liệu và lý do trong bài nộp.
