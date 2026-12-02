# Báo cáo Day 18

Giữ đúng bốn mục dưới đây. Mỗi mục cần ít nhất 80 ký tự văn xuôi. Bảng, tiêu đề và dòng gợi ý không được tính. Thay các dấu `…` ở chỗ cần điền.

Mã số: 2A202603211
Link fork GitHub: https://github.com/11thanh2233/K5-L2-DAY18-VoDuyThanh-2A202603211-DomainGapAugmentation
Nơi train và thiết bị (CPU/GPU): Google Colab, GPU T4. Rà nhãn và kiểm bài trên máy cá nhân (CPU).

## 1. Dữ liệu và rà nhãn

> Ghi số box giữ, chỉnh, thêm và xóa từ lệnh `labels`. Nêu lỗi gán nhãn và một trường hợp khó quyết định. Dẫn ít nhất hai tên ảnh.

Lệnh `labels` cho kết quả: tập so cấu hình (`test_real`, 24 ảnh) có 113 car và 27 person, giữ nguyên 131 box, chỉnh 0, thêm 9, xóa 12; tập train (`real_train`, 30 ảnh) có 143 car và 15 person, giữ nguyên 148, chỉnh 0, thêm 10, xóa 29. Tôi xem từng ảnh ở cỡ phóng to, tăng sáng những vùng tối để soát vật nhỏ.

Lỗi gán sẵn hay gặp nhất là YOLO26x gán nắp capo của chính xe quay (dải tối ở đáy ảnh, y khoảng 268–300) thành `car`: gần như mọi ảnh train đều có, ví dụ r047, r050, r058, r068, và trong tập so cấu hình có r019, r030. Lỗi thứ hai là người đang đi xe đạp bị gán `person`, tôi xóa theo quy tắc ở r011 (hai người), r018, r025, r029, r031, r033, r034. Ngoài ra có box thừa trên biển báo xanh ở r031, một box trùng với xe Prius ở r077 (tôi thu lại thành phần xe phía trước còn nhìn thấy), và nhiều vật bị bỏ sót: người đi bộ ở r015, r026, r027, r032, r058, r068, r079, ô tô bị che một phần ở r011, r012, r021, r056, r064 và xe đầu kéo bên trái r053. Vì box chỉnh đều lệch IoU dưới 0,5 so với box cũ nên lệnh đếm là thêm và xóa, không phải chỉnh.

Trường hợp khó quyết định là r014: người mặc áo trắng ở khoảng x 58–68 cúi người về phía trước, không thấy rõ chân bước. Tôi cho là người đang đạp xe nên xóa, nhưng không chắc chắn. Ở r030, vật màu trắng sau gốc cây (x 341–351) tôi giữ là `car` vì thấy giống đầu xe. Vật thấp hơn khoảng 12 pixel tôi bỏ theo quy tắc, nên các xe rất xa trong bãi đỗ (r049, r059) không có nhãn.

## 2. Baseline và domain gap

> Lấy số liệu từ hàng `synth_only` trong `compare`. Điền AP50 synth trừ AP50 thật vào dòng dưới, làm tròn đến một chữ số thập phân. Dẫn tên ảnh có vật bị bỏ sót và nêu một khác biệt giữa ảnh thật với ảnh mô phỏng.

Domain gap (điểm AP50): 63.7

| Baseline | AP50 thật | AP50 car (ảnh thật) | AP50 person (ảnh thật) | AP50 synth |
|---|---:|---:|---:|---:|
| real_only | 38.1 | 58.4 | 17.8 | 88.0 |
| synth_only | 36.3 | 49.2 | 23.4 | 100.0 |

Model chỉ học ảnh mô phỏng đạt 100.0 AP50 trên 24 ảnh mô phỏng nhưng chỉ 36.3 trên ảnh thật, nên gap là 100.0 − 36.3 = 63.7 điểm. Recall trên ảnh thật của `synth_only` chỉ 32.9% dù precision 83.6%: model ít đoán sai nhưng bỏ sót rất nhiều. Trong `results/synth_only_misses.jpg`, ảnh r028 và r032 có gần hết các xe đỗ nhỏ ở xa và người đứng trên vỉa hè bị đánh đỏ (bỏ sót), chỉ chiếc xe bán tải trắng lớn ở r028 được tìm thấy. Ở r011 model còn đặt một dự đoán lên nắp capo xe quay, đúng loại lỗi mà nhãn gán sẵn mắc phải.

Khác biệt rõ nhất giữa hai miền: ảnh CARLA sạch, màu đều, ít vật trên mỗi ảnh và lặp lại nhiều bối cảnh (cùng một xe buýt, cùng đoạn đường, xem `results/synth_only_batch.jpg`), còn ảnh thật có nhiều xe đỗ nhỏ chồng lên nhau, bóng cây, ngược sáng và nắp capo ở đáy khung hình. Model học từ ảnh mô phỏng vì vậy quen với vật to, rõ, và không nhận ra vật nhỏ bị che trong ảnh thật.

## 3. Quá trình thử nghiệm

> Với mỗi lượt, ghi giả thuyết, thay đổi, kết quả và quyết định cho lượt sau. Nêu cách lọc và số ảnh mô phỏng đã dùng. Dẫn ảnh để nhận xét vật thể và box sau biến đổi.

Tôi không lọc ảnh mô phỏng theo điều kiện (không dùng `night`, `rain`, `fog`, `min_car`, `min_person` hay `synth.exclude`): mọi lượt trộn lấy ngẫu nhiên theo seed 0 từ 448 ảnh, gồm 200 ảnh (thu1) hoặc 100 ảnh (các lượt còn lại). Tất cả giữ 400 bước, imgsz 480, freeze 10 như baseline để chỉ so phần dữ liệu và augmentation. Mỗi lượt đổi một yếu tố so với lượt trước, sau đó mới gộp các thay đổi có ích.

**thu1 (30 thật + 200 synth, không augmentation).** Giả thuyết: thêm ảnh mô phỏng giúp model thấy nhiều person hơn vì tập train thật chỉ có 15 person. Kết quả AP50 thật 50.8 so với 38.1 của `real_only`, person tăng từ 17.8 lên 33.4, car từ 58.4 lên 68.1. Quyết định: giữ trộn synth nhưng thử ít ảnh hơn để ảnh thật chiếm phần lớn hơn trong mỗi batch.

**thu2 (30 thật + 100 synth).** Kết quả 48.3, thấp hơn thu1 2.5 điểm, chủ yếu do person (29.6). Với 24 ảnh so cấu hình, chênh 2–3 điểm nằm trong mức nhiễu nên tôi chưa kết luận 200 tốt hơn 100. Tôi giữ 100 ảnh vì train nhanh hơn và để các lượt augmentation sau so trực tiếp với thu2.

**thu3 (thu2 + `fliplr` 0.5), augmentation đơn giản.** Giả thuyết: lật ngang gấp đôi hướng nhìn của xe và người mà không làm sai box. AP50 thật tăng lên 54.8 (+6.5 so với thu2), person 40.9. Trong `results/thu3_batch.jpg` box vẫn ôm sát vật sau khi lật. Quyết định: lấy thu3 làm gốc cho các lượt sau.

**thu4 (thu3 + HSV, `translate` 0.1, `scale` 0.3), augmentation đơn giản.** Giả thuyết: đổi màu và cỡ giúp model bớt phụ thuộc màu sạch của CARLA. Kết quả 56.3 (+1.5 so với thu3), car 69.7. Trong `results/thu4_batch.jpg` nhiều ảnh bị thu nhỏ còn khoảng 60% khung và đệm xám, các xe đỗ xa ở r059 chỉ còn vài pixel. Đây có thể là lý do person không tăng nhiều (42.9). Quyết định: giữ augmentation màu, thử tiếp augmentation nâng cao.

**thu5 (thu3 + `mosaic` 1.0), augmentation nâng cao.** Giả thuyết: ghép 4 ảnh tạo nhiều vật nhỏ trong một khung, gần với ảnh thật. Kết quả 54.9, gần như bằng thu3. Car tăng nhẹ (70.6) nhưng person giảm còn 39.2. `results/thu5_batch.jpg` cho thấy mosaic lặp lại nhiều lần cùng cảnh xe buýt CARLA và cắt người ở mép ô ghép, nên ảnh thêm không mới. Quyết định: không dùng mosaic.

**thu6 (thu3 + 1 bản sao của 100 ảnh synth, `style: hist`), augmentation nâng cao.** Giả thuyết: đổi phân bố màu ảnh mô phỏng theo ảnh train thật làm hẹp gap về màu. Kết quả 59.0, cao nhất, person 50.6. `results/thu6_augmented.jpg` cho thấy bản sao có tông màu gần ảnh thật, nhưng ảnh đêm bị nổi hạt mạnh và ánh đèn bị gắt. Box không đổi vì phép này chỉ đổi màu. Quyết định: giữ style hist, kiểm độ nhiễu và thử gộp với thu4.

**thu7 (thu3, lặp ảnh thật 3 lần).** Giả thuyết: ảnh thật bị 100 ảnh synth lấn át. Kết quả 55.2, precision cao nhất (78.4) nhưng AP50 chỉ hơn thu3 0.4 điểm. Quyết định: lặp ảnh thật không giúp rõ.

**thu6s1 (đúng cấu hình thu6, seed 1).** Mục đích đo độ nhiễu. Kết quả 56.8, thấp hơn thu6 2.2 điểm, person 45.4. Như vậy chênh lệch khoảng 2 điểm giữa các lượt chỉ do seed, và mọi chênh nhỏ hơn mức này tôi coi là chưa chắc chắn.

**thu8 (thu6 + augmentation của thu4).** Giả thuyết: gộp hai thay đổi có ích nhất sẽ cộng dồn. Kết quả 57.4, car tăng lên 70.9 nhưng person giảm còn 43.8, thấp hơn thu6 1.6 điểm, nằm trong mức nhiễu. **thu9 (thu8, lặp ảnh thật 3 lần)** đạt 54.1. Quyết định: gộp không cộng dồn, nên tôi dừng và chọn cấu hình đơn giản hơn là thu6.

## 4. Kết quả và kết luận

> Dán bảng từ `python scripts/lab.py compare`. Ghi cấu hình đã chọn, chênh lệch AP50 so với `real_only` và một giới hạn của việc chọn cấu hình trên cùng 24 ảnh thật.

| Thử nghiệm | Thật+Synth+Aug | Bước | imgsz | freeze | AP50 thật | car | person | Recall | Precision | AP50 synth |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| real_only | 30+0+0 | 400 | 480 | 10 | 38.1 | 58.4 | 17.8 | 50.7 | 67.0 | 88.0 |
| synth_only | 0+448+0 | 400 | 480 | 10 | 36.3 | 49.2 | 23.4 | 32.9 | 83.6 | 100.0 |
| thu6 | 30+100+100 | 400 | 480 | 10 | 59.0 | 67.4 | 50.6 | 55.7 | 73.6 | 99.8 |
| thu8 | 30+100+100 | 400 | 480 | 10 | 57.4 | 70.9 | 43.8 | 55.7 | 72.2 | 100.0 |
| thu6s1 | 30+100+100 | 400 | 480 | 10 | 56.8 | 68.3 | 45.4 | 56.4 | 71.8 | 100.0 |
| thu4 | 30+100+0 | 400 | 480 | 10 | 56.3 | 69.7 | 42.9 | 56.4 | 72.5 | 100.0 |
| thu7 | 90+100+0 | 400 | 480 | 10 | 55.2 | 65.6 | 44.9 | 57.1 | 78.4 | 100.0 |
| thu5 | 30+100+0 | 400 | 480 | 10 | 54.9 | 70.6 | 39.2 | 55.0 | 77.0 | 100.0 |
| thu3 | 30+100+0 | 400 | 480 | 10 | 54.8 | 68.8 | 40.9 | 57.1 | 74.8 | 100.0 |
| thu9 | 90+100+100 | 400 | 480 | 10 | 54.1 | 68.0 | 40.3 | 57.1 | 75.5 | 100.0 |
| thu1 | 30+200+0 | 400 | 480 | 10 | 50.8 | 68.1 | 33.4 | 55.0 | 69.4 | 100.0 |
| thu2 | 30+100+0 | 400 | 480 | 10 | 48.3 | 67.1 | 29.6 | 54.3 | 70.4 | 99.8 |

Cấu hình tôi chọn là **thu6**: 30 ảnh thật + 100 ảnh mô phỏng + 100 bản sao ảnh mô phỏng đổi màu bằng `style: hist`, kèm `fliplr` 0.5. Trên 24 ảnh thật, thu6 đạt AP50 59.0, cao hơn `real_only` (38.1) 20.9 điểm. Car tăng từ 58.4 lên 67.4 và person từ 17.8 lên 50.6. Lần chạy lại với seed 1 (thu6s1) đạt 56.8, tức vẫn cao hơn `real_only` 18.7 điểm, nên mức cải thiện lớn là có thật dù con số chính xác dao động khoảng 2 điểm.

Kết luận theo số liệu: phần tăng lớn nhất đến từ việc trộn ảnh mô phỏng (từ 38.1 lên khoảng 48–51) và lật ngang (+6.5 so với thu2). Đổi màu ảnh mô phỏng theo ảnh thật giúp lớp person nhiều nhất. Mosaic, lặp ảnh thật và gộp thêm augmentation màu/thu phóng không cho kết quả tốt hơn ngoài mức nhiễu. Domain gap vẫn lớn: mọi cấu hình đạt 99.8–100 AP50 trên ảnh mô phỏng nhưng chỉ 48–59 trên ảnh thật. `results/thu6_misses.jpg` cho thấy model vẫn bỏ sót xe đỗ nhỏ ở xa (r028, r032) và người đứng xa trên vỉa hè (r015, r027).

Giới hạn của bằng chứng: tôi chọn cấu hình bằng cách so 12 lượt (kể cả hai baseline) trên cùng 24 ảnh thật, nên thu6 được chọn một phần vì may mắn trên đúng tập này, và con số 59.0 có thể cao hơn kết quả trên tập chấm riêng. Tập này chỉ có 27 person, nên một vài người được tìm thấy hay bỏ sót đã làm AP50 person lệch vài điểm. Mỗi cấu hình chỉ chạy một seed, trừ thu6, và độ lệch 2.2 điểm giữa hai seed cho thấy các thứ hạng liền kề trong bảng (ví dụ thu8, thu6s1, thu4) không phân biệt được. Nhãn test cũng do tôi tự rà, nên còn có thể sót vật nhỏ ở vùng tối.
