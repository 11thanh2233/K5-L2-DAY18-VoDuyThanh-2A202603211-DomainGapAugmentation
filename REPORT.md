# Day 18 · Report

Mã số: …
Link repo: …
Nơi train (GPU): …

## 1. Dữ liệu và rà nhãn

> Dán số liệu từ lệnh `labels` (giữ, chỉnh, thêm, xóa). Model gán sẵn hay sai kiểu gì? Dẫn ít nhất hai tên ảnh. Trường hợp nào khó quyết định?

…

## 2. Baseline và domain gap

> Bảng hai baseline. synth_only bỏ sót gì (dẫn tên ảnh)? Ảnh thật khác ảnh simulator ở đâu?

| Baseline | AP50 test thật | car | person | AP50 test synth |
|---|---:|---:|---:|---:|
| real_only | … | … | … | … |
| synth_only | … | … | … | … |

…

## 3. Quá trình thử nghiệm

> Theo thứ tự đã chạy: đổi gì, vì sao, kết quả, bạn kết luận gì trước khi chạy lần sau. Cách chọn lọc ảnh synthetic và số lượng. Nhận xét ảnh augmentation: vật còn rõ, box còn đúng không?

…

## 4. Kết quả và kết luận

> Dán bảng từ `python scripts/lab.py compare`. Cách nào giúp, cách nào không, cách nào làm tệ hơn? Cấu hình tốt nhất, hơn real_only bao nhiêu? Giới hạn của bằng chứng và việc làm tiếp.

…
