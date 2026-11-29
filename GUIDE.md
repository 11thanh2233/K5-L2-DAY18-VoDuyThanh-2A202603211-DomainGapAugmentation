# Hướng dẫn thực hành · Day 18

Chạy lệnh ở gốc repo với Python trong `.venv`. Chuẩn bị theo [README.md](README.md). Sau mỗi bài, điền ô tương ứng trong [Phiếu nhận lô](submission/PHIEU_NHAN_LO.md). Xem giờ và số ảnh khi rút gọn ở [CHECKPOINTS.md](CHECKPOINTS.md).

## Dùng editor

- Chạy lệnh `editor` của bài rồi mở trang HTML tương ứng trong `work/` bằng Chrome hoặc Edge. Giữ HTML trong `work/`. Dùng danh sách ảnh, **Trước** và **Sau** để chuyển ảnh. Bấm **+**, **−**, **Toàn ảnh** hoặc **Kéo ảnh** khi cần nhìn sát.
- **Tải XML**, **Tải CSV** và **Tải PNG** lưu tệp qua trình duyệt. Tìm tệp trong Downloads và chuyển theo thông báo trên trang. XML vào `work/`. CSV và PNG vào `submission/`. Nếu tên có hậu tố như ` (1)`, đổi tên bản mới về tên được yêu cầu rồi chọn thay tệp cũ. Trên Windows, có thể bật **View → Show → File name extensions** trong File Explorer để thấy đuôi tệp. Đóng CSV trong Excel trước khi thay tệp.
- Mỗi bài chỉ mở một tab editor. Tải tệp trước khi đóng hoặc tải lại trang. Nếu trình duyệt báo không lưu được nháp, các chỉnh sửa vẫn dùng được trong tab đang mở. Khi có hai tab, tải bản cần giữ và đóng tab còn lại. Hai bản nháp không tự gộp.
- Nếu mở trang chỉ thấy hướng dẫn, mở đúng tệp trong `work/` do lệnh tạo. Nếu thiếu ảnh, giữ nguyên vị trí HTML và kiểm tra dữ liệu. Nếu không tìm thấy tệp đã tải, mở danh sách tải xuống của trình duyệt. Nếu CSV thiếu dòng, điền hết các trường của ảnh được giao rồi bấm **Tải CSV** lại.
- Có thể dùng [CVAT cục bộ](cvat/SETUP.md) ở T1–T3. Nếu vướng quá 3 phút, dùng editor. Với lệnh báo lỗi, kiểm tra tên tệp trong thông báo. Dùng `python scripts/lab.py --help` để xem lại cú pháp.

## T1 · Đo khoảng cách · 25 phút · 20 điểm

1. **Sửa 10 ảnh thực hành.** Chạy `python scripts/lab.py editor t1` và mở `work/t1.html`. Rà từng ảnh để thêm box thiếu, xóa box thừa, chỉnh biên và đổi lớp. Dùng rectangle sát phần nhìn thấy. Chỉ gán `person` cho người đi bộ và `car` cho ô tô, xe tải, xe van. Bỏ qua người đang đi xe, xe buýt và đối tượng ngoài hai lớp. Box cần chiếm ít nhất 0,1% diện tích ảnh, bằng 144 px² ở ảnh 480 × 300. Giữ cả ảnh đã rà mà không có đối tượng cần gán.
2. **Lưu box.** Kéo vùng trống để vẽ. Dùng **Vẽ box mới** nếu cần bắt đầu trong một box khác. Chọn box trên ảnh hoặc ở **Box**. Đổi **Lớp**, kéo box hoặc kéo góc vàng. Có thể nhập các cạnh rồi bấm **Áp dụng tọa độ**. Dùng **Xóa box**, **Hoàn tác** và **Ẩn box** / **Hiện box** khi cần. Bấm **Tải XML**, chuyển `t1_boxes.xml` vào `work/` và chạy hai lệnh sau. Nếu dùng CVAT, chuẩn hóa ZIP theo [SETUP.md](cvat/SETUP.md) rồi chạy `gap`.

   ```sh
   python scripts/lab.py normalize t1 work/t1_boxes.xml
   python scripts/lab.py gap
   ```

3. **Đọc kết quả.** `submission/t1_boxes.xml` chứa box của ảnh thực hành. `submission/t1_gap.csv` có hai dòng `person` và `car`. TP là số đối tượng được phát hiện đúng. FN là số đối tượng bị bỏ sót. Support là số đối tượng có trong nhãn chuẩn, bằng TP + FN. Recall là tỉ lệ đối tượng được phát hiện đúng, tính bằng 100 × TP / support. Script dùng hai tập test riêng, mỗi tập 24 ảnh, và cache của cùng một model. Cache là các dự đoán và số đếm đã lưu để dùng lại. `gap_pp` = recall synthetic trừ recall real, tính bằng điểm phần trăm. Nếu support bằng 0, đọc **Không đủ mẫu**.
4. **Ô ①.** Ghi recall, support và gap có dấu cho mỗi lớp. Nêu phạm vi hai mẫu test và một khác biệt quan sát được. Dẫn tên tệp hoặc ID. Đọc `data/gap/model.json` để biết tuyến model. Với `finetune`, model khởi đầu từ trọng số COCO, được fine-tune trên 270 khung hình CARLA và dùng 30 khung hình CARLA riêng cho validation. Với `frozen`, model giữ nguyên trọng số COCO. Nếu gap rất lớn, đọc dấu và support của từng lớp. Diễn giải mức chênh lệch cho model và hai mẫu test này. Xem điều kiện ánh sáng, loại đối tượng và kích thước đối tượng khi giải thích. Chênh lệch có thể chịu ảnh hưởng của nhiều yếu tố.

Khi T1 được rút gọn, thêm `--cut T1` vào lệnh `normalize`. Nếu XML báo box sai lớp hoặc vượt biên, chỉnh rectangle rồi tải lại. Nếu `gap` báo cache thiếu hoặc không khớp, giữ nguyên `data/gap/` và báo TA.

## T2 · Kiểm nhãn synthetic · 35 phút · 30 điểm

1. **Kiểm định dạng cả 240 ảnh.** Chạy `python scripts/lab.py intake`. Mở `submission/t2_format.csv`. Mỗi scenario có một dòng `total`. Các dòng phát hiện ghi `scenario,code,count,ids`. Trong cột `ids`, các ID cách nhau bằng dấu chấm phẩy. Một ảnh có thể xuất hiện ở nhiều mã lỗi.

   YOLO dùng `class cx cy w h` theo kích thước ảnh, với lớp 0 `person`, 1 `car`, 2 `bus`. `missing_label` và `empty_label` báo nhãn thiếu hoặc trống. `out_of_bounds` và `tiny_box` báo box vượt biên hoặc dưới ngưỡng định dạng 0,04%. `unknown_class` và `non_finite` báo sai lớp hoặc số không hữu hạn. Các kiểm tra khác gồm ảnh, cặp ảnh–nhãn, dòng YOLO và cạnh box (`bad_image`, `bad_pair`, `bad_row`, `non_positive`).
2. **Duyệt nội dung 24 ảnh có box.** Đây là bộ ảnh được chọn sẵn để thực hành. Khi lớp rút gọn, duyệt 12 ID đầu theo cột `order` của T2. Chạy `python scripts/lab.py editor t2` và mở `work/t2.html`. So sánh box với pixel. Lăn chuột ngay trên box nhỏ để phóng to vùng đó, rồi dùng **Ẩn box** / **Hiện box** để xem đối tượng. Chọn **Đã duyệt** và **Loại lỗi** cho từng ảnh.

   | Mục trong editor | Dấu hiệu cần xem |
   |---|---|
   | **Đạt** (`dat`) | Box và lớp phù hợp với phần nhìn thấy. |
   | **Che hết** (`che_het`) | Đối tượng bị che hoàn toàn. |
   | **Quá nhỏ** (`qua_nho`) | Phần nhìn thấy có box từ 0,04% đến dưới 0,1% diện tích ảnh. |
   | **Ôm vùng che** (`om_vung_che`) | Box trùm phần đối tượng đã bị che. |
   | **Sai lớp** (`sai_lop`) | Lớp ghi trên box khác đối tượng thấy trong ảnh. |

   Với dòng có lỗi, chọn **Box ID**, **Cách xử lý** (**Xóa** `xoa`, **Sửa box** `sua_box` hoặc **Đổi lớp** `doi_lop`) và ghi lý do ở **Ghi chú**. Với `dat`, để trống box và cách xử lý. Bấm **Tải CSV** rồi lưu vào `submission/t2_review.csv`. Tuyến CVAT xem overlay và thuộc tính `box_id` rồi điền một dòng cho mỗi ảnh, với `da_duyet=co`. Giữ các cột `id,da_duyet,box_id,loai_loi,xu_ly,ghi_chu`. [Cách lưu CSV bằng Excel](SUBMISSION.md#lưu-csv-bằng-excel)
3. **Ô ②.** Với lỗi định dạng, chia số ID ảnh khác nhau có lỗi cho 240. Bỏ dòng `total` và chỉ đếm mỗi ID lỗi một lần. Với lỗi nội dung, chia số ảnh có lỗi cho số ảnh thực tế đã duyệt. Mẫu ấn định này không được lấy ngẫu nhiên. Tỉ lệ duyệt chỉ mô tả các ảnh đã xem. Không áp trực tiếp ngưỡng 2% ở slide 21 cho tỉ lệ đó.

   Dẫn hai số liệu và một ID minh họa. Đề xuất một thay đổi ở generator, tức công cụ tạo ảnh và nhãn synthetic, để xử lý lỗi đã thấy. Chọn một quyết định và giải thích:

   - **Trả lô.** Nêu lỗi cản trở việc dùng lô, việc cần sửa và cách kiểm lại trước khi nhận.
   - **Nhận có điều kiện.** Nêu phần dùng được, phần cần giữ lại để sửa và điều kiện kiểm đạt để cho dùng phần đó.
   - **Nhận lô.** Nêu mục đích sử dụng, vì sao lỗi đã thấy vẫn chấp nhận được cho mục đích đó và giới hạn của bằng chứng từ mẫu.

Khi `intake` tạo CSV có dòng lỗi, đọc và dùng kết quả đó. Khi lệnh không tạo tệp, xem thông báo và kiểm tra bản dữ liệu. Nếu CVAT thiếu box hoặc `box_id`, dùng overlay trong editor.

## T3 · Đếm độ phủ · 15 phút · 10 điểm

1. Chạy `python scripts/lab.py editor t3` và mở `work/t3.html`. Gắn thẻ 10 ảnh thật và 10 ảnh synthetic. Chọn đúng một trong **Ngày** (`ngay`) và **Đêm** (`dem`) cho mỗi ảnh. Cảnh xám hoặc có sương vẫn có thể là ngày hoặc đêm. Dùng `ngay` nếu còn ánh sáng trời tỏa đều lên đường và cảnh xung quanh, kể cả lúc chạng vạng. Dùng `dem` nếu nền thiếu ánh sáng trời và cảnh chủ yếu sáng nhờ nguồn nhân tạo, như vệt sáng của đèn đường hoặc đèn xe. Thêm **Mưa** (`mua`) khi có dấu hiệu như mặt đường ướt và vũng nước. Dùng **Sương** (`suong`) khi màn sương làm mờ cảnh ở xa.
2. Bấm **Tải XML**, chuyển `t3_tags.xml` vào `work/`, rồi chạy các lệnh sau. Với CVAT, chuẩn hóa ZIP rồi chạy `coverage`. Khi T3 được rút gọn, thêm `--cut T3` vào cả hai lệnh.

   ```sh
   python scripts/lab.py normalize t3 work/t3_tags.xml
   python scripts/lab.py coverage
   ```

3. **Ô ③.** Dùng `submission/t3_coverage.csv` để đề xuất một điều kiện thật cần thu thêm. Bảng có các cột `source,tag,count,reviewed,pct` và đủ năm điều kiện cho từng nguồn, kể cả số đếm 0. Dẫn `count` và `reviewed` của nguồn liên quan. Mỗi điều kiện đếm ID ảnh duy nhất. Mẫu số là số ảnh đã gắn thẻ ngày hoặc đêm của nguồn đó. `mua_dem` đếm ảnh có cả `mua` và `dem`. Nêu phạm vi của mẫu khi liên hệ số đếm 0 hoặc ví dụ độ phủ dưới 1% trên slide.

Nếu lệnh báo cần một tag ngày hoặc đêm, sửa đúng ảnh đó và tải XML lại. Kết quả gồm `submission/t3_tags.xml` và `submission/t3_coverage.csv`.

## T4 · Chọn tỉ lệ trộn · 10 phút · 10 điểm

1. Chạy `python scripts/lab.py mix`. Mở sáu danh sách TXT trong `submission/mix/`. Bốn danh sách `train_000`, `train_050`, `train_100` và `train_400` có cùng 24 ảnh thật ở đầu, rồi thêm lần lượt 0, 12, 24 và 96 ảnh synthetic. Kiểm tra danh sách ngắn là phần đầu của danh sách dài hơn. `val.txt` và `test.txt` chỉ dùng ảnh thật theo vai trò trong `data/manifest.csv`. Mỗi dòng dùng một đường dẫn tương đối trong repo.
2. **Ô ④.** Đọc slide 41 hoặc `data/mix/ratio_reference.csv`. Chọn **tỉ lệ cao nhất** có recall tổng thể trên real val bằng hoặc cao hơn mốc 0%. Ghi tỉ lệ và dẫn recall tổng thể của lựa chọn cùng mốc 0%. Đọc cột đêm mưa theo điều kiện minh họa của bảng.

Nếu tệp thiếu hoặc danh sách sai, chạy lại `mix`. Nếu lệnh báo thiếu ảnh theo vai trò, kiểm tra bản dữ liệu và báo TA. Giữ đủ sáu tệp.

## T5 · Kiểm augmentation · 30 phút · 20 điểm

1. **Duyệt ảnh gốc.** Chạy `python scripts/lab.py editor parents`, mở `work/parents.html` và xem cả ba overlay. Kiểm lớp và biên box trước khi biến đổi. Chọn **Giữ** (`giu`) hoặc **Loại** (`loai`) ở **Cách xử lý** và điền **Lý do** cho mỗi ảnh. Bấm **Tải CSV** rồi lưu `submission/t5_parents.csv`. Lệnh chạy tối đa hai ảnh gốc được giữ.
2. **Chạy augmentation.** Chọn một lệnh. Với TODO, chỉ điền hàm `flip_box` trong `scripts/flip_todo.py`. Hàm trả về năm giá trị YOLO sau khi lật ngang. Tính `cx` mới bằng `1 - cx`, giữ `cy, w, h` và đổi lớp mũi tên trái 3 với mũi tên phải 4. Nếu sau 4 phút chưa chạy được TODO, dùng `given` và tiếp tục. Hai cách cùng điểm.

   ```sh
   python scripts/lab.py augment --flip given
   python scripts/lab.py augment --flip todo
   ```

   Lệnh tạo `submission/t5_run.csv` với `id,parent,operation,route,image,label`, tệp PNG và TXT trong `work/aug/`, cùng `work/variants.html`. Nếu báo chưa có ảnh gốc, kiểm tra dòng `giu` và đường dẫn CSV. Nếu hàm TODO lỗi, sửa hàm hoặc dùng `given`.
3. **Duyệt biến thể.** Mở `work/variants.html` và duyệt các biến thể mà lần chạy tạo ra, đủ 12 khi có hai ảnh gốc được giữ. Chọn **Giữ** (`giu`) nếu dùng được, **Sửa** (`sua`) nếu có thể sửa nhãn để dùng, hoặc **Loại** (`loai`) nếu ảnh không phù hợp. Ghi **Lý do** dựa trên pixel và overlay. Khi crop, script cắt box theo biên và bỏ box còn dưới 30% diện tích gốc. Vẫn cần kiểm tra khả năng nhận ra đối tượng sau crop, lật, đổi sáng hoặc thêm noise. Bấm **Tải CSV** rồi lưu `submission/t5_review.csv`. Giữ ID do lần chạy cấp, kể cả khi có khoảng trống. Sau khi đổi quyết định ảnh gốc, chạy lại augmentation, mở lại `work/variants.html` và lưu CSV theo lần chạy mới.
4. **Sửa hai mask cabin.** Chạy `python scripts/lab.py editor masks` và mở `work/masks.html`. Chọn `belt` hoặc `wheel` ở **Ảnh**. Dùng **Xem ảnh gốc** để so với ảnh đích, **Cọ** để thêm vùng mask, **Tẩy** để bỏ vùng sai, **Bán kính (px)** để chỉnh nét và **Hoàn tác** để lùi một nét. Kiểm lại bằng **Ảnh và mask**, **Ảnh đích** và **Mask trắng đen** trong **Hiển thị**.
   - **Belt.** Ảnh này do AI tạo nên hướng dây có thể khác xe thật. Để xác định `occupant` trong bài này, mở **Xem ảnh gốc** và chỉ dùng vị trí cửa sổ hoặc cửa xe bên cạnh người ngồi để xác định phía ghế. Camera nhìn từ phía trước nên bên phải ảnh tương ứng với bên trái xe và ngược lại. Theo quy ước xe tay lái bên trái, ghế trước bên trái là ghế lái. Giữ vai trò của ghế khi lật ảnh. Sửa mask nháp trên ảnh lật theo phần dây đang thấy. Chừa vùng cánh tay che dây.
   - **Wheel.** Trên ảnh crop, sửa mask theo phần vô lăng đang thấy. Chừa bàn tay và các lỗ. Kiểm tra phần vành chạm mép crop.
   - Bấm **Tải PNG** cho từng ảnh. Lưu `submission/t5_belt.png` và `submission/t5_wheel.png` đúng kích thước đích. Điền `submission/t5_masks.csv` với hai ID `belt` và `wheel`. Với `belt`, chọn `occupant` là `driver` hoặc `passenger`, `part` là `diagonal` (chéo qua ngực) hoặc `lap` (qua hông). Với `wheel`, để trống hai cột đó. Trong bài này, ghi `truncated=true` nếu phép biến đổi tạo mép mới cắt qua đối tượng. Các trường hợp còn lại dùng `false`. Nếu PNG lỗi, mở lại đúng `work/masks.html`, kiểm tra ảnh và tải lại bằng **Tải PNG**.
5. **Ô ⑤.** Dẫn ID và lý do của một quyết định QC. Nêu khi nào ảnh cabin lật không phù hợp với bố cục xe đích. Dẫn hai tệp mask và ghi ngắn phần đã sửa.

## T6 · Gán thêm ở đâu · 15 phút gồm nộp bài · 10 điểm

1. Đọc slide 65–70 và mở `data/curve/curve_reference.csv`. Lấy `recall_sau_pct` trừ `recall_truoc_pct` cho mỗi dòng. Với hai đoạn 1K–2K và 10K–11K, chia mức tăng cho `so_anh_them` rồi nhân 1.000 để được mức tăng trên 1.000 ảnh. Chia `so_anh_them` cho mức tăng để được chi phí theo ảnh trên một điểm phần trăm. Với hai lựa chọn 300 ảnh ở slide 70, dùng chênh lệch recall của từng dòng để so sánh.
2. **Ô ⑥.** Thay từng dấu `…` trong bảng bằng một số. Viết liền phần nguyên, không dùng dấu tách hàng nghìn. Dùng dấu phẩy hoặc dấu chấm cho phần thập phân, với tối đa 2 chữ số sau dấu. Trên slide 67, “1.667” nghĩa là 1667 ảnh. Dưới bảng, dẫn nguồn số liệu, chọn đợt gán tiếp theo với điều kiện và số ảnh, rồi nêu quy tắc dừng theo mức tăng trên 1.000 ảnh và ngân sách.
3. Kiểm đủ sáu ô, mỗi ô có tên tệp, ID hoặc nguồn số liệu làm bằng chứng. Dành ít nhất ba phút cuối chạy checker, tạo ZIP và nộp trước **17:30**. [Lệnh kiểm, đóng gói và nộp](SUBMISSION.md)

## Đối chiếu với slide và video

- Slide và video minh họa lô 5.000 ảnh, mẫu 200 và lần kiểm v2. Bài này kiểm lô 240 ảnh, duyệt mẫu 24 ảnh và chốt một lần bằng số đo của bài.
- 94% và 71% là số minh họa. Ghi kết quả cache thực tế và đọc nguồn model trong `data/gap/model.json`.
- Tập test ảnh thật của T1 chỉ có ban ngày hoặc nắng thấp. Đọc số độ phủ trong mẫu T3 và bảng tỉ lệ minh hoạ theo từng nguồn.
- Slide 33–34 tạo thẻ `mua_dem` và chia theo số thẻ. Trong lab, gắn `mua` và `dem` khi phù hợp. Bảng tự đếm ảnh có cả hai thẻ để tính `mua_dem` rồi chia cho số ảnh đã duyệt của từng nguồn. Dùng `suong` khi thấy màn sương làm mờ cảnh ở xa.
- Slide 61 crop ở 64% chiều rộng. Trong lab, đường cắt ở `x=1120`. Dùng ảnh đích trong editor của lab để sửa mask.
- Slide 74 dùng sai số ±10 px ở mức zoom 200% để tự kiểm. Điểm mask dựa vào IoU và tỉ lệ pixel sai của bản nháp đã sửa đúng. Xem [RUBRIC.md](RUBRIC.md).
- Đường cong và mức tăng recall là số minh hoạ để chọn nơi gán thêm và điều kiện dừng.
- Bài này sửa hai mặt nạ trên ảnh AI của khoá học và nộp Phiếu nhận lô sáu ô vào 17:30 trong buổi học.
