"""Công cụ thực hành Day 18: rà nhãn ảnh thật, augmentation, trộn synthetic, train YOLO26n và đánh giá."""
import argparse
import csv
import hashlib
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw

from augment import OFFLINE, STYLES, build_copies
from cvat_io import parse_xml

ROOT = Path(__file__).resolve().parents[1]
CLASSES = ("person", "car")
SIZE = (480, 300)
SPLITS = {"synth": 448, "real_train": 30, "test_real": 24, "test_synth": 24}
SIM_SPLITS = ("synth", "test_synth")  # có sẵn nhãn
REAL = {"test_real": ("results/test_labels.xml", "data/prelabel/test.xml", "offline/label_test.html"),
        "real_train": ("results/train_labels.xml", "data/prelabel/train.xml", "offline/label_train.html")}
BATCH, CONF, IOU, MIN_AREA = 8, 0.25, 0.5, 144
MIN_ITERATIONS, MAX_ITERATIONS, MIN_EXPERIMENTS = 100, 1600, 4
BASELINES = ("real_only", "synth_only")
# Augmentation của Ultralytics: mặc định tắt hết, học viên bật từng mục trong file cấu hình. Số là giá trị lớn nhất.
ONLINE = {"hsv_h": 0.5, "hsv_s": 1, "hsv_v": 1, "degrees": 45, "translate": 0.5, "scale": 0.9, "shear": 20,
          "perspective": 0.001, "fliplr": 1, "flipud": 1, "mosaic": 1, "mixup": 1, "cutmix": 1}
ADVANCED_ONLINE = ("mosaic", "mixup", "cutmix")
OFF = dict({key: 0 for key in ONLINE}, bgr=0, copy_paste=0, erasing=0, auto_augment=None, augmentations=[])
CONFIG_DEFAULTS = {"note": "", "real": 1, "synth": {"count": 0}, "augment": {}, "offline": {},
                   "iterations": 400, "imgsz": 480, "freeze": 10}
SYNTH_KEYS = {"count", "night", "rain", "fog", "min_car", "min_person", "exclude"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def images(split):
    return sorted((ROOT / "data/images" / split).glob("*.jpg"))


def doctor():
    for split, count in SPLITS.items():
        require(len(images(split)) == count, f"data/images/{split} cần {count} ảnh. Lấy lại dữ liệu từ repo lớp.")
        if split in SIM_SPLITS:
            for path in images(split):
                require((ROOT / "data/labels" / split / f"{path.stem}.txt").is_file(), f"Thiếu nhãn của {path.name}.")
    print("Dữ liệu đủ.")
    try:
        import torch
        import ultralytics
        print(f"ultralytics {ultralytics.__version__} · thiết bị train: {device(torch)}")
    except ImportError:
        print("Chưa cài ultralytics: chưa train được. Xem README.md.")


# ---------------------------------------------------------------- Nhãn ảnh thật đã rà

def read_xml(path, split):
    found = parse_xml(path, {p.name: SIZE for p in images(split)})
    return {Path(name).stem: [(b["label"], tuple(b["bounds"])) for b in boxes
                              if area(b["bounds"]) >= MIN_AREA] for name, boxes in found.items()}


def real_labels(split):
    """Nhãn học viên đã rà. Trả về {stem: [(class, (x1, y1, x2, y2))]}."""
    xml, _, page = REAL[split]
    require((ROOT / xml).is_file(), f"Chưa có {xml}. Mở {page}, rà nhãn, bấm Tải XML.")
    labels = read_xml(ROOT / xml, split)
    count = {c: sum(label == c for boxes in labels.values() for label, _ in boxes) for c in CLASSES}
    require(all(count.values()), f"{xml}: cần có cả person và car (đang có {count}).")
    return labels


def edits(split, labels):
    """So nhãn đã rà với nhãn gán sẵn: giữ nguyên, chỉnh (box hoặc lớp), thêm, xóa."""
    before = read_xml(ROOT / REAL[split][1], split)
    count = {"giữ nguyên": 0, "chỉnh": 0, "thêm": 0, "xóa": 0}
    for stem, boxes in labels.items():
        left = list(before[stem])
        rest = []
        for item in boxes:
            same = next((o for o in left if o[0] == item[0]
                         and all(abs(a - b) <= 1 for a, b in zip(o[1], item[1]))), None)
            if same:
                left.remove(same)
                count["giữ nguyên"] += 1
            else:
                rest.append(item)
        for label, box in rest:
            best = max(left, key=lambda o: iou(o[1], box), default=None)
            if best and iou(best[1], box) >= IOU:
                left.remove(best)
                count["chỉnh"] += 1
            else:
                count["thêm"] += 1
        count["xóa"] += len(left)
    return count


def labels_hash():
    data = {split: real_labels(split) for split in REAL}
    text = json.dumps([[split, stem, sorted((c, [round(v) for v in box]) for c, box in data[split][stem])]
                       for split in sorted(data) for stem in sorted(data[split])])
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def draw(path, boxes):
    image = Image.open(path).convert("RGB")
    pen = ImageDraw.Draw(image)
    for label, box in boxes:
        pen.rectangle(box, outline=(40, 220, 90) if label == "car" else (255, 200, 0), width=2)
    pen.text((6, 6), path.stem, fill=(255, 255, 255))
    return image


def sheet(tiles, columns, path):
    page = Image.new("RGB", (SIZE[0] * columns, SIZE[1] * math.ceil(len(tiles) / columns)))
    for index, tile in enumerate(tiles):
        page.paste(tile, (SIZE[0] * (index % columns), SIZE[1] * (index // columns)))
    page.save(path, quality=85)


def export_real(split):
    """Ghi tập ảnh thật đã rà ra datasets/<tên>/ ở định dạng YOLO."""
    labels = real_labels(split)
    folder = ROOT / "datasets" / split
    (folder / "images").mkdir(parents=True, exist_ok=True)
    (folder / "labels").mkdir(exist_ok=True)
    files = []
    for path in images(split):
        shutil.copy(path, folder / "images" / path.name)
        write_yolo(folder / "labels" / f"{path.stem}.txt", labels[path.stem])
        files.append(folder / "images" / path.name)
    return files


def check_labels():
    (ROOT / "results").mkdir(exist_ok=True)
    for split, name in (("test_real", "test"), ("real_train", "train")):
        labels = real_labels(split)
        export_real(split)
        sheet([draw(p, labels[p.stem]) for p in images(split)], 4, ROOT / f"results/{name}_labels.jpg")
        count = {c: sum(label == c for boxes in labels.values() for label, _ in boxes) for c in CLASSES}
        change = ", ".join(f"{k} {v}" for k, v in edits(split, labels).items())
        print(f"{name}: {count['car']} car, {count['person']} person · so với gán sẵn: {change}")
    print("Mở results/test_labels.jpg và train_labels.jpg để soát (xanh = car, vàng = person).")


# ---------------------------------------------------------------- Cấu hình thử nghiệm

def number(value, low, high, name):
    require(isinstance(value, (int, float)) and not isinstance(value, bool) and low <= value <= high,
            f"{name} cần là số từ {low} đến {high}.")
    return value


def load_config(name):
    require(name.replace("_", "").replace("-", "").isalnum() and name.isascii(),
            "Tên thử nghiệm chỉ gồm chữ không dấu, số, gạch ngang, gạch dưới.")
    require(name not in ("real_train", "test_real"), "Tên này dành cho tập dữ liệu. Chọn tên khác.")
    path = ROOT / f"experiments/{name}.json"
    require(path.is_file(), f"Chưa có experiments/{name}.json.")
    try:
        given = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as error:
        raise ValueError(f"experiments/{name}.json sai cú pháp ở dòng {error.lineno}.") from error
    require(isinstance(given, dict) and not set(given) - set(CONFIG_DEFAULTS),
            f"Chỉ dùng các mục: {', '.join(CONFIG_DEFAULTS)}.")
    config = {**CONFIG_DEFAULTS, **given}
    require(isinstance(config["note"], str) and len(config["note"].strip()) >= 20,
            "Mục note: viết một câu nêu bạn thử gì và vì sao (ít nhất 20 ký tự).")
    config["real"] = int(number(config["real"], 0, 10, "real"))
    synth = config["synth"]
    require(isinstance(synth, dict) and not set(synth) - SYNTH_KEYS, f"synth chỉ nhận: {', '.join(sorted(SYNTH_KEYS))}.")
    number(synth.get("count", 0), 0, SPLITS["synth"], "synth.count")
    for key, value in config["augment"].items():
        require(key in ONLINE, f"augment không có mục {key}. Dùng: {', '.join(ONLINE)}.")
        number(value, 0, ONLINE[key], key)
    offline = config["offline"]
    for key, value in offline.items():
        if key == "style":
            require(value in (None, *STYLES), f"style là {' hoặc '.join(STYLES)}.")
        elif key == "apply_to":
            require(value in ("all", "real", "synth"), "apply_to là all, real hoặc synth.")
        else:
            require(key in OFFLINE, f"offline không có mục {key}. Dùng: style, apply_to, {', '.join(OFFLINE)}.")
            number(value, *OFFLINE[key], key)
    require(not offline or offline.get("copies", 0) >= 1, "Muốn dùng offline thì đặt offline.copies ít nhất 1.")
    config["iterations"] = int(number(config["iterations"], MIN_ITERATIONS, MAX_ITERATIONS, "iterations"))
    require(config["imgsz"] in (480, 640), "imgsz là 480 hoặc 640.")
    config["freeze"] = int(number(config["freeze"], 0, 22, "freeze"))
    require(config["real"] or synth.get("count", 0), "Cần có ảnh train: real hoặc synth.count lớn hơn 0.")
    return config


def pick_synth(options, seed):
    """Lọc ảnh synthetic theo điều kiện rồi lấy `count` ảnh, cố định theo seed."""
    count = int(options.get("count", 0))
    if not count:
        return []
    excluded = set()
    if options.get("exclude"):
        path = ROOT / options["exclude"]
        require(path.is_file(), f"Không thấy file loại ảnh {options['exclude']}.")
        excluded = set(path.read_text(encoding="utf-8-sig").split())
    with open(ROOT / "data/synth.csv", encoding="utf-8", newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["id"] not in excluded
                and all(options.get(k) is None or int(r[k]) == int(options[k]) for k in ("night", "rain", "fog"))
                and int(r["n_car"]) >= options.get("min_car", 0) and int(r["n_person"]) >= options.get("min_person", 0)]
    require(count <= len(rows), f"Sau khi lọc chỉ còn {len(rows)} ảnh synthetic, cần {count}.")
    rows.sort(key=lambda r: hashlib.sha256(f"{seed}:{r['id']}".encode()).hexdigest())
    return [ROOT / "data/images/synth" / f"{r['id']}.jpg" for r in rows[:count]]


# ---------------------------------------------------------------- Train và đo

def device(torch):
    if torch.cuda.is_available():
        return "0"
    return "mps" if torch.backends.mps.is_available() else "cpu"


def write_yolo(path, boxes):
    path.write_text("".join(
        f"{CLASSES.index(label)} {(b[0] + b[2]) / 2 / SIZE[0]:.6f} {(b[1] + b[3]) / 2 / SIZE[1]:.6f} "
        f"{(b[2] - b[0]) / SIZE[0]:.6f} {(b[3] - b[1]) / SIZE[1]:.6f}\n" for label, b in boxes), encoding="utf-8")


def truth(stem):
    boxes = []
    for line in (ROOT / f"data/labels/test_synth/{stem}.txt").read_text().splitlines():
        if line.strip():
            label, cx, cy, w, h = map(float, line.split())
            boxes.append((CLASSES[int(label)], ((cx - w / 2) * SIZE[0], (cy - h / 2) * SIZE[1],
                                               (cx + w / 2) * SIZE[0], (cy + h / 2) * SIZE[1])))
    return boxes


def area(box):
    return max(0, box[2] - box[0]) * max(0, box[3] - box[1])


def iou(a, b):
    inter = area((max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])))
    return inter / (area(a) + area(b) - inter) if inter else 0.0


def score(predictions, truths):
    """predictions: {stem: [(conf, class, box)]}. truths: {stem: [(class, box)]}.

    AP50: diện tích dưới đường precision–recall. Recall và precision tính ở ngưỡng tin cậy CONF.
    Mỗi box chuẩn được ghép tối đa một lần. Dự đoán thừa nhỏ hơn MIN_AREA không bị tính.
    """
    result = {}
    for label in CLASSES:
        support = sum(c == label for boxes in truths.values() for c, _ in boxes)
        ranked = sorted(((conf, stem, box) for stem, items in predictions.items()
                         for conf, c, box in items if c == label), reverse=True)
        used, outcomes = set(), []
        for conf, stem, box in ranked:
            best, index = max(((iou(box, other), i) for i, (c, other) in enumerate(truths[stem])
                               if c == label and (stem, i) not in used), default=(0, None))
            if best >= IOU:
                used.add((stem, index))
                outcomes.append((conf, 1))
            elif area(box) >= MIN_AREA:
                outcomes.append((conf, 0))
        curve, tp = [], 0
        for rank, (_, hit) in enumerate(outcomes, 1):
            tp += hit
            curve.append((tp / support if support else 0, tp / rank))
        ap, previous = 0.0, 0.0
        for i, (recall, _) in enumerate(curve):
            if recall > previous:
                ap += (recall - previous) * max(p for _, p in curve[i:])
                previous = recall
        kept = [hit for conf, hit in outcomes if conf >= CONF]
        result[label] = {"support": support, "tp": sum(kept), "fp": len(kept) - sum(kept),
                         "ap50": round(100 * ap, 1),
                         "recall": round(100 * sum(kept) / support, 1) if support else 0,
                         "precision": round(100 * sum(kept) / len(kept), 1) if kept else None}
    tp, support, fp = (sum(result[c][k] for c in CLASSES) for k in ("tp", "support", "fp"))
    result["all"] = {"support": support, "tp": tp, "fp": fp,
                     "ap50": round(sum(result[c]["ap50"] for c in CLASSES) / len(CLASSES), 1),
                     "recall": round(100 * tp / support, 1) if support else 0,
                     "precision": round(100 * tp / (tp + fp), 1) if tp + fp else None}
    return result


def predict(model, split, run_device, imgsz):
    found = {}
    for path in images(split):
        output = model.predict(str(path), imgsz=imgsz, conf=0.01, max_det=100, verbose=False, device=run_device)[0]
        found[path.stem] = [(round(conf, 4), model.names[int(cls)], [round(v, 1) for v in box])
                            for conf, cls, box in zip(output.boxes.conf.tolist(), output.boxes.cls.tolist(),
                                                      output.boxes.xyxy.tolist())
                            if model.names[int(cls)] in CLASSES]
    return found


def misses_sheet(predictions, truths, path):
    """6 ảnh thật bị bỏ sót nhiều nhất: xanh = tìm được, đỏ = bỏ sót, vàng = dự đoán."""
    rows = []
    for image_path in images("test_real"):
        shown = [(c, box) for conf, c, box in predictions[image_path.stem] if conf >= CONF]
        missed = [b for b in truths[image_path.stem]
                  if not any(c == b[0] and iou(box, b[1]) >= IOU for c, box in shown)]
        rows.append((len(missed), image_path, shown, missed))
    tiles = []
    for _, image_path, shown, missed in sorted(rows, key=lambda r: (-r[0], r[1]))[:6]:
        image = Image.open(image_path).convert("RGB")
        pen = ImageDraw.Draw(image)
        for _, box in shown:
            pen.rectangle(box, outline=(255, 215, 0), width=1)
        for item in truths[image_path.stem]:
            pen.rectangle(item[1], outline=(255, 50, 50) if item in missed else (40, 220, 90), width=2)
        pen.text((6, 6), image_path.stem, fill=(255, 255, 255))
        tiles.append(image)
    sheet(tiles, 2, path)


def train(name, seed):
    config = load_config(name)
    truths = real_labels("test_real")  # rà nhãn xong mới được train, để không bị dự đoán của model dẫn dắt
    real_labels("real_train")
    try:
        import torch
        from ultralytics import YOLO
    except ImportError as error:
        raise ValueError("Chưa cài ultralytics. Chạy `pip install -r requirements.txt`.") from error
    work, results, dataset = ROOT / "work", ROOT / "results", ROOT / "datasets" / name
    work.mkdir(exist_ok=True)
    results.mkdir(exist_ok=True)
    export_real("test_real")
    real = export_real("real_train")
    synth = pick_synth(config["synth"], seed)
    if dataset.exists():
        shutil.rmtree(dataset)
    dataset.mkdir(parents=True)
    files = real * config["real"] + synth
    copies = []
    offline = config["offline"]
    (results / f"{name}_augmented.jpg").unlink(missing_ok=True)
    if offline.get("copies"):
        target = offline.get("apply_to", "all")
        sources = (real if target != "synth" else []) + (synth if target != "real" else [])
        require(sources, "apply_to không chọn được ảnh nào.")
        copies = build_copies(sources, ROOT, dataset, offline, seed)
        step = max(1, len(sources) // 3)
        sheet([Image.open(p).convert("RGB") for i in (0, step, 2 * step) if i < len(sources)
               for p in (sources[i], copies[i])], 2, results / f"{name}_augmented.jpg")
        files = files + copies
    listing = dataset / "train.txt"
    # đường dẫn tương đối để repo public vẫn đọc được trên máy khác
    listing.write_text("".join(f"./{os.path.relpath(p, dataset)}\n" for p in files).replace(os.sep, "/"), encoding="utf-8")
    full = work / f"{name}.txt"
    full.write_text("".join(f"{p}\n" for p in files), encoding="utf-8")
    data = work / f"{name}.yaml"
    # Ultralytics bắt buộc có mục val. Lab không chọn model theo val: luôn lấy trọng số cuối.
    data.write_text(json.dumps({"path": str(ROOT), "train": str(full), "val": str(full), "names": list(CLASSES)}),
                    encoding="utf-8")
    run_device = device(torch)
    epochs = math.ceil(config["iterations"] / math.ceil(len(files) / BATCH))
    mix = {"real": len(real) * config["real"], "synth": len(synth), "augmented": len(copies)}
    print(f"Train {name}: {mix} = {len(files)} ảnh, {epochs} epoch, seed {seed}, thiết bị {run_device}.")
    os.chdir(work)  # trọng số tải về nằm trong work/, không bị commit
    model = YOLO(str(work / "yolo26n.pt"))
    started = time.time()
    model.train(data=str(data), epochs=epochs, imgsz=config["imgsz"], batch=BATCH, seed=seed, deterministic=True,
                device=run_device, workers=2, project=str(work / "runs"), name=name, exist_ok=True,
                val=False, plots=True, freeze=config["freeze"] or None, close_mosaic=min(5, epochs // 4),
                **{**OFF, **config["augment"]})
    seconds = round(time.time() - started)
    output = Path(model.trainer.save_dir)
    if (output / "train_batch0.jpg").is_file():  # ảnh thật sự đưa vào model, sau augmentation
        shutil.copy(output / "train_batch0.jpg", results / f"{name}_batch.jpg")
    trained = YOLO(str(output / "weights/last.pt"))
    found = predict(trained, "test_real", run_device, config["imgsz"])
    synth_found = predict(trained, "test_synth", run_device, config["imgsz"])
    record = {"name": name, "seed": seed, "config": config, "train_images": mix, "device": run_device,
              "train_seconds": seconds, "labels": labels_hash(),
              "metrics": {"test_real": score(found, truths),
                          "test_synth": score(synth_found, {s: truth(s) for s in synth_found})}}
    (results / f"{name}.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (results / f"{name}_pred.json").write_text(json.dumps(found) + "\n")
    misses_sheet(found, truths, results / f"{name}_misses.jpg")
    show([record])
    print(f"Đã lưu results/{name}.json, {name}_misses.jpg, {name}_batch.jpg và datasets/{name}/.")


def records():
    found = []
    for path in sorted((ROOT / "results").glob("*.json")):
        if not path.stem.endswith("_pred"):
            found.append(json.loads(path.read_text(encoding="utf-8")))
    return sorted(found, key=lambda r: (r["name"] not in BASELINES, -r["metrics"]["test_real"]["all"]["ap50"]))


def show(rows):
    print("\n| Thử nghiệm | Thật+Synth+Aug | Bước | imgsz | freeze | AP50 thật | car | person | Recall | Precision | AP50 synth |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for row in rows:
        real, synth, c, n = (row["metrics"]["test_real"], row["metrics"]["test_synth"], row["config"], row["train_images"])
        precision = "–" if real["all"]["precision"] is None else real["all"]["precision"]
        print(f"| {row['name']} | {n['real']}+{n['synth']}+{n['augmented']} | {c['iterations']} | {c['imgsz']} | {c['freeze']} "
              f"| {real['all']['ap50']} | {real['car']['ap50']} | {real['person']['ap50']} | {real['all']['recall']} "
              f"| {precision} | {synth['all']['ap50']} |")


def compare():
    rows = records()
    require(rows, "Chưa có kết quả. Chạy `python scripts/lab.py train real_only` trước.")
    show(rows)


# ---------------------------------------------------------------- Kiểm repo trước khi nộp

def problems():
    found = []
    try:
        current = labels_hash()
        for split in REAL:
            change = edits(split, real_labels(split))
            if not change["chỉnh"] + change["thêm"] + change["xóa"]:
                found.append(f"{REAL[split][0]} giống hệt nhãn gán sẵn. Rà từng ảnh: có người đi xe, box thiếu, box thừa.")
    except (ValueError, OSError) as error:
        return [str(error)]
    runs = {row["name"]: row for row in records()}
    for name in BASELINES:
        if name not in runs:
            found.append(f"Thiếu results/{name}.json. Chạy `python scripts/lab.py train {name}`.")
    others = [row for name, row in runs.items() if name not in BASELINES]
    if len(others) < MIN_EXPERIMENTS:
        found.append(f"Cần ít nhất {MIN_EXPERIMENTS} thử nghiệm của bạn ngoài hai baseline (đang có {len(others)}).")
    if others:
        configs = [row["config"] for row in others]
        if not any(c["real"] and c["synth"].get("count") for c in configs):
            found.append("Chưa có thử nghiệm trộn ảnh thật với synthetic.")
        if len({c["synth"].get("count", 0) for c in configs}) < 2:
            found.append("Cần thử ít nhất hai số lượng ảnh synthetic khác nhau.")
        advanced = lambda c: (any(c["augment"].get(k) for k in ADVANCED_ONLINE)
                              or any(c["offline"].get(k) for k in ("paste_car", "paste_person", "style")))
        if not any(advanced(c) for c in configs):
            found.append("Chưa thử augmentation nâng cao (mosaic, mixup, cutmix, dán vật thể hoặc đổi phong cách).")
        if not any((c["augment"] or c["offline"]) and not advanced(c) for c in configs):
            found.append("Chưa thử augmentation đơn giản riêng (màu, lật, dịch, thu phóng, mờ, nhiễu).")
    for name, row in runs.items():
        if row["labels"] != current:
            found.append(f"{name}: train hoặc đo bằng bộ nhãn cũ. Train lại vì bạn đã sửa nhãn.")
        for path in (f"experiments/{name}.json", f"results/{name}_pred.json", f"results/{name}_misses.jpg",
                     f"datasets/{name}/train.txt"):
            if not (ROOT / path).is_file():
                found.append(f"Thiếu {path}.")
    report = ROOT / "REPORT.md"
    text = report.read_text(encoding="utf-8-sig") if report.is_file() else ""
    sections = text.split("\n## ")[1:]
    if len(sections) != 4:
        found.append("REPORT.md cần đúng 4 mục bắt đầu bằng ##.")
    for section in sections:
        title, _, body = section.partition("\n")
        written = "".join(line for line in body.splitlines()
                          if line.strip() and not line.lstrip().startswith((">", "|", "#")))
        if "…" in body or len(written.strip()) < 80:
            found.append(f"REPORT.md mục “{title.strip()}” chưa điền xong.")
    large = [p for p in ROOT.rglob("*") if p.suffix in (".pt", ".onnx", ".zip")
             and not {"work", ".venv", ".git"} & set(p.relative_to(ROOT).parts)]
    if large:
        found.append("Bỏ file trọng số hoặc nén khỏi repo: " + ", ".join(str(p.relative_to(ROOT)) for p in large))
    return found


def check():
    found = problems()
    for line in found:
        print("-", line)
    require(not found, f"Còn {len(found)} việc cần sửa trước khi nộp.")
    print("Đạt kiểm tra. Commit, push, đặt repo ở chế độ public rồi dán link lên LMS.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="Kiểm dữ liệu và môi trường")
    commands.add_parser("labels", help="Kiểm nhãn bạn đã rà và ghi datasets/")
    training = commands.add_parser("train", help="Train theo experiments/<tên>.json rồi đo")
    training.add_argument("name")
    training.add_argument("--seed", type=int, default=0)
    commands.add_parser("compare", help="In bảng so các thử nghiệm")
    commands.add_parser("check", help="Kiểm repo trước khi push")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        if args.command == "train":
            train(args.name, args.seed)
        else:
            {"doctor": doctor, "labels": check_labels, "compare": compare, "check": check}[args.command]()
    except (ValueError, OSError) as error:
        print(f"Lỗi: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
