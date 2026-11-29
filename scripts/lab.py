"""Công cụ thực hành Day 18."""
import argparse
import base64
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import random
import re
import shutil
from struct import error as StructError
import sys
from tempfile import TemporaryDirectory
from urllib.parse import quote

from cvat_io import BOX_CLASSES, TAGS, finite, parse_xml, write_xml

TASK_NAMES = {"t1": "Sửa box thật", "t2": "Duyệt lô synthetic", "t3": "Gắn thẻ điều kiện",
              "parents": "Duyệt ảnh gốc", "variants": "Duyệt biến thể"}
CUT_SIZES = {"t1": 6, "t2": 12, "t3": 12, "t5": 6}
SOURCES = ("synth", "real")
GAP_CLASSES = BOX_CLASSES[:2]
REPORTED_TAGS = (*TAGS, "mua_dem")
AUG_CLASSES = (*BOX_CLASSES, "mui_ten_trai", "mui_ten_phai")
PARENT_IMAGES = {"a001": "a001.jpg", "a002": "a002.jpg", "a003": "a003.png"}
OPERATIONS = ("flip", "brighten", "darken", "noise", "crop", "crop_strong")
CROPS = {"crop": (0.08, 0.06, 0.92, 0.94), "crop_strong": (0.38, 0.18, 0.82, 0.88)}
MASK_IDS = ("belt", "wheel")
REVIEW_ERRORS = ("dat", "che_het", "qua_nho", "om_vung_che", "sai_lop")
REVIEW_ACTIONS = ("xoa", "sua_box", "doi_lop")
AUDIT_CODES = ("total", "missing_label", "empty_label", "out_of_bounds", "tiny_box",
               "unknown_class", "non_finite", "bad_image", "bad_pair", "bad_row", "non_positive")
MIX_FILES = ("train_000", "train_050", "train_100", "train_400", "val", "test")
NO_SUPPORT = "Không đủ mẫu"
T1_MIN_AREA = 144
HEADERS = {
    "manifest": "id,file,role,source,scenario,width,height,group",
    "tasks": "task,order,id",
    "predictions": "domain,id,class,conf,x1,y1,x2,y2",
    "totals": "domain,class,support,unmatched_predictions",
    "parents": "id,class,x,y,w,h",
    "t1_gap": "class,synth_tp,synth_fn,synth_support,synth_recall_pct,real_tp,real_fn,real_support,real_recall_pct,gap_pp",
    "t2_format": "scenario,code,count,ids",
    "t2_review": "id,da_duyet,box_id,loai_loi,xu_ly,ghi_chu",
    "t3_coverage": "source,tag,count,reviewed,pct",
    "decisions": "id,quyet_dinh,ly_do",
    "t5_run": "id,parent,operation,route,image,label",
    "t5_masks": "id,occupant,part,truncated",
}
HEADERS = {key: tuple(value.split(",")) for key, value in HEADERS.items()}
CSV_CODES = {
    "t1_gap": ("class",),
    "t2_format": ("scenario", "code", "ids"),
    "t2_review": ("id", "da_duyet", "box_id", "loai_loi", "xu_ly"),
    "t3_coverage": ("source", "tag"),
    "decisions": ("id", "quyet_dinh"),
    "t5_run": ("id", "parent", "operation", "route"),
    "t5_masks": HEADERS["t5_masks"],
}
RESTORE = "Khôi phục tệp từ bản của lớp hoặc báo TA."
AUGMENT_COMMAND = ("Chạy lại `python scripts/lab.py augment --flip given` hoặc "
                   "`python scripts/lab.py augment --flip todo` nếu đã làm TODO.")
NORMALIZE_COMMANDS = {
    "t1": ("Tải XML rồi chạy `python scripts/lab.py normalize t1 work/t1_boxes.xml`. "
           "Thêm `--cut T1` nếu lớp rút gọn T1."),
    "t3": ("Tải XML rồi chạy `python scripts/lab.py normalize t3 work/t3_tags.xml`. "
           "Thêm `--cut T3` nếu lớp rút gọn T3."),
}
FILE_STEPS = {
    "submission/t1_boxes.xml": NORMALIZE_COMMANDS["t1"],
    "submission/t1_gap.csv": "Chạy lại `python scripts/lab.py gap`.",
    "submission/t2_format.csv": "Chạy lại `python scripts/lab.py intake`.",
    "submission/t2_review.csv": "Chạy `python scripts/lab.py editor t2` rồi tải lại CSV.",
    "submission/t3_tags.xml": NORMALIZE_COMMANDS["t3"],
    "submission/t3_coverage.csv": "Chạy lại `python scripts/lab.py coverage`. Thêm `--cut T3` nếu lớp rút gọn T3.",
    "submission/t5_parents.csv": "Chạy `python scripts/lab.py editor parents` rồi tải lại CSV.",
    "submission/t5_run.csv": AUGMENT_COMMAND,
    "submission/t5_review.csv": "Chạy `python scripts/lab.py editor variants` rồi tải lại CSV.",
    "submission/t5_masks.csv": "Mở bản mẫu của lớp và điền lại hai dòng theo GUIDE.md.",
    "submission/PHIEU_NHAN_LO.md": "Mở bản mẫu của lớp và điền lại phiếu.",
    **{f"submission/t5_{item}.png": "Chạy `python scripts/lab.py editor masks` rồi tải lại PNG."
       for item in MASK_IDS},
}
ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*", re.ASCII)


class ArgumentError(ValueError):
    pass


class FileInputError(ValueError):
    def __init__(self, path, detail, step=None):
        super().__init__(f"{shown(path)}: {detail} {file_step(path) if step is None else step}")


class Parser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._positionals.title = "đối số"
        self._optionals.title = "tùy chọn"
        for action in self._actions:
            if action.dest == "help":
                action.help = "Hiện trợ giúp."

    def format_usage(self):
        return super().format_usage().replace("usage:", "Cách dùng:", 1)

    def format_help(self):
        return super().format_help().replace("usage:", "Cách dùng:", 1)

    def error(self, message):
        raise ArgumentError(f"Lệnh hoặc đối số chưa đúng. Chạy {self.prog} --help để xem cách dùng.")


def configure_console():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def root_path():
    override = os.environ.get("DAY18_ROOT")
    return Path(override).resolve() if override else Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def has_reason(value):
    return any(character.isalnum() for character in value)


def shown(path):
    try:
        return path.relative_to(root_path()).as_posix()
    except ValueError:
        parts = path.parts
        for index, part in enumerate(parts[:-1]):
            if part in {"data", "cvat", "offline", "submission", "work"}:
                return PurePosixPath(*parts[index:]).as_posix()
        return path.name


def file_step(path):
    name = shown(path)
    if name.startswith(("data/", "cvat/", "offline/")):
        return RESTORE
    if name.startswith("submission/mix/"):
        return "Chạy lại `python scripts/lab.py mix`."
    if name.startswith("work/aug/"):
        return AUGMENT_COMMAND
    if name.startswith("work/"):
        task = path.stem
        if path.suffix == ".html" and task in {*TASK_NAMES, "masks"}:
            return f"Chạy lại `python scripts/lab.py editor {task}`."
        parts = PurePosixPath(name).parts
        if len(parts) > 2 and parts[1] in {"t1", "t2", "t3"}:
            return f"Chạy lại `python scripts/lab.py task {parts[1]}`."
        if path.name in {"t1_boxes.xml", "t3_tags.xml"}:
            return f"Chạy `python scripts/lab.py editor {task[:2]}` rồi tải XML vào work/."
    return FILE_STEPS.get(name, "Kiểm tra tên tệp và quyền truy cập rồi thử lại.")


def safe_path(root, value):
    path = PurePosixPath(value)
    require(value == path.as_posix() and not path.is_absolute() and
            all(part != ".." and ":" not in part and "\\" not in part and
                part.lower() != ".env" and not part.lower().startswith(".env.") for part in path.parts),
            "Đường dẫn trong tệp cần tương đối và dùng dấu /.")
    local = root.joinpath(*path.parts)
    require(local != root and local.resolve().is_relative_to(root), "Đường dẫn nằm ngoài thư mục bài.")
    return local


def read_csv(path, schema):
    header = HEADERS[schema]
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            first_line = stream.readline()
            stream.seek(0)
            reader = csv.reader(stream, delimiter=";" if ";" in first_line else ",", strict=True)
            require(tuple(next(reader, [])) == header, f"Cần dòng tiêu đề {','.join(header)}.")
            rows = []
            for values in reader:
                if not any(value.strip() for value in values):
                    continue
                require(len(values) == len(header), f"Dòng {reader.line_num} sai số cột.")
                row = dict(zip(header, (value.strip() for value in values)))
                for field in CSV_CODES.get(schema, ()):
                    row[field] = row[field].lower()
                if schema == "t2_review":
                    row["box_id"] = row["box_id"].upper()
                elif schema == "t2_format":
                    row["scenario"] = row["scenario"].upper()
                    row["ids"] = ";".join(item.strip() for item in row["ids"].split(";"))
                rows.append(row)
            return rows
    except OSError as error:
        raise FileInputError(path, read_problem(error)) from error
    except (csv.Error, ValueError) as error:
        detail = str(error) if type(error) is ValueError else "Định dạng CSV không đọc được."
        if shown(path) in {"submission/t2_review.csv", "submission/t5_parents.csv",
                           "submission/t5_review.csv", "submission/t5_masks.csv"}:
            raise FileInputError(path, detail, "Lưu lại CSV UTF-8 có đủ cột.") from error
        raise FileInputError(path, detail) from error


def read_text(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        raise FileInputError(path, read_problem(error)) from error


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_csv(path, schema, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=HEADERS[schema], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_json(path):
    text = read_text(path)
    try:
        return json.loads(text)
    except (ValueError, RecursionError) as error:
        raise FileInputError(path, "JSON không đọc được.") from error


def number_text(value):
    return str(value).strip().removesuffix("%").rstrip().replace(",", ".")


def number_value(value):
    return finite(number_text(value))


def count_value(value):
    match = re.fullmatch(r"([0-9]+)(?:\.0+)?", number_text(value))
    require(match is not None, "Cần số nguyên không âm. Kiểm tra lại ô số đếm.")
    return int(match[1])


def cut_values(value):
    if not value:
        return frozenset()
    items = [task.strip().lower() for task in value.split(",")]
    if len(items) != len(set(items)) or not set(items) <= set(f"t{i}" for i in range(1, 7)):
        raise ArgumentError("Dùng --cut với các mã T1 đến T6, cách nhau bằng dấu phẩy.")
    return frozenset(items)


def assigned(items, task, cuts):
    return items[:CUT_SIZES[task]] if task in cuts and task in CUT_SIZES else items


def manifest(root):
    found = {}
    for row in read_csv(root / "data/manifest.csv", "manifest"):
        item_id = row["id"]
        path = safe_path(root, row["file"])
        size = tuple(count_value(row[key]) for key in ("width", "height"))
        require(ID_PATTERN.fullmatch(item_id) and item_id not in found and item_id == path.stem
                and min(size) > 0 and row["source"] in SOURCES,
                f"data/manifest.csv: thông tin ID {item_id} sai hoặc trùng. {RESTORE}")
        found[item_id] = {**row, "path": path, "size": size}
    require(found, f"data/manifest.csv trống. {RESTORE}")
    return found


def task_rows(root, task, inventory=None):
    inventory = manifest(root) if inventory is None else inventory
    ordered = {}
    seen = set()
    for row in read_csv(root / "data/tasks.csv", "tasks"):
        if row["task"].lower() != task:
            continue
        order, item_id = count_value(row["order"]), row["id"]
        require(order not in ordered and item_id in inventory and item_id not in seen,
                f"data/tasks.csv: {task} có thứ tự hoặc ID sai: {item_id}. {RESTORE}")
        ordered[order] = inventory[item_id]
        seen.add(item_id)
    require(ordered and sorted(ordered) == list(range(1, len(ordered) + 1)),
            f"data/tasks.csv: thứ tự của {task} sai. {RESTORE}")
    return [ordered[index] for index in sorted(ordered)]


def task_images(rows):
    images = {row["path"].name: row["size"] for row in rows}
    require(len(images) == len(rows), "Task có tên ảnh trùng. Kiểm tra tasks.csv.")
    return images


def prelabels(root, task, images):
    path = root / f"cvat/{task}_prelabels.xml"
    try:
        return parse_xml(path, images, task)
    except OSError as error:
        raise FileInputError(path, read_problem(error)) from error
    except ValueError as error:
        raise FileInputError(path, "XML nhãn gợi ý sai định dạng.") from error


def doctor(root):
    from PIL import __version__ as pillow_version

    require(sys.version_info >= (3, 12), "Cần Python 3.12. Mở lại terminal rồi xem README.md.")
    require(tuple(map(int, pillow_version.split(".")[:2])) >= (11, 3),
            "Cần Pillow 11.3.0. Xem bước cài đặt trong README.md.")
    inventory = manifest(root)
    for task in ("t1", "t2", "t3"):
        task_rows(root, task, inventory)
    sample = next(iter(inventory.values()))
    with open_image(sample["path"]) as image:
        require(image.size == sample["size"], f"Ảnh mẫu sai kích thước. {RESTORE}")
    assets = ("data/gap/predictions.csv", "data/gap/totals.csv", "data/gap/model.json",
              "data/mix/ratio_reference.csv", "data/curve/curve_reference.csv",
              "data/aug/parents.csv", "data/aug/masks.json", "cvat/labels.json",
              "cvat/t1_prelabels.xml", "cvat/t2_prelabels.xml", "offline/editor.html", "offline/masks.html")
    missing = [item for item in assets if not (root / item).is_file()]
    require(not missing, f"Thiếu tệp: {', '.join(missing)}. {RESTORE}")
    print(f"Python {sys.version.split()[0]}, Pillow {pillow_version}. Đã kiểm tra bộ dữ liệu.")


def prepare_task(root, task):
    rows = task_rows(root, task)
    target = root / "work" / task / "images"
    for row in rows:
        with open_image(row["path"]) as image:
            if image.size != row["size"]:
                raise FileInputError(row["path"], "Ảnh sai kích thước.")
    task_images(rows)
    target.mkdir(parents=True, exist_ok=True)
    for row in rows:
        shutil.copyfile(row["path"], target / row["path"].name)
    print(f"Đã chép {len(rows)} ảnh vào {shown(target)}. Chọn thư mục này khi tạo task CVAT.")


def normalize(root, task, source, cuts):
    rows = task_rows(root, task)
    images = task_images(rows)
    required = task_images(assigned(rows, task, cuts))
    try:
        found = parse_xml(source, images, task, required)
    except OSError as error:
        raise FileInputError(source, read_problem(error),
                             file_step(root / "work" / ("t1_boxes.xml" if task == "t1" else "t3_tags.xml"))) from error
    except ValueError as error:
        raise ValueError(f"{error} Kiểm tra ảnh và nhãn trong task {task.upper()}.") from error
    output = root / "submission" / ("t1_boxes.xml" if task == "t1" else "t3_tags.xml")
    write_xml(output, TASK_NAMES[task], images, found, task)
    print(f"Đã lưu {len(found)} ảnh vào {shown(output)}.")


def pct(numerator, denominator):
    return 100 * numerator / denominator if denominator else None


def display_pct(value):
    return f"{value:.4f}" if value is not None else NO_SUPPORT


def gap_rows(predictions, totals):
    keys = {(domain, label) for domain in SOURCES for label in GAP_CLASSES}
    counts = Counter()
    for row in predictions:
        key = (row["domain"], row["class"])
        confidence = finite(row["conf"])
        x, y, r, b = (finite(row[part]) for part in ("x1", "y1", "x2", "y2"))
        require(key in keys and row["id"] and 0 <= confidence <= 1 and 0 <= x < r and 0 <= y < b,
                "Dòng predictions.csv không hợp lệ.")
        counts[key] += 1
    aggregate = {}
    for row in totals:
        key = (row["domain"], row["class"])
        support = count_value(row["support"])
        tp = counts[key] - count_value(row["unmatched_predictions"])
        require(key in keys and key not in aggregate and 0 <= tp <= support,
                "Dòng totals.csv sai hoặc không khớp predictions.csv.")
        aggregate[key] = (tp, support)
    require(aggregate.keys() == keys, "totals.csv thiếu lớp hoặc nguồn.")
    for label in GAP_CLASSES:
        result = {"class": label}
        rates = {}
        for domain in SOURCES:
            tp, support = aggregate[domain, label]
            rates[domain] = pct(tp, support)
            result.update({f"{domain}_tp": tp, f"{domain}_fn": support - tp,
                           f"{domain}_support": support, f"{domain}_recall_pct": display_pct(rates[domain])})
        result["gap_pp"] = display_pct(rates["synth"] - rates["real"] if None not in rates.values() else None)
        yield result


def gap(root):
    folder = root / "data/gap"
    predictions = read_csv(folder / "predictions.csv", "predictions")
    totals = read_csv(folder / "totals.csv", "totals")
    try:
        rows = list(gap_rows(predictions, totals))
    except ValueError as error:
        raise ValueError(f"Cache data/gap/ sai. {error} {RESTORE}") from error
    write_csv(root / "submission/t1_gap.csv", "t1_gap", rows)
    for row in rows:
        parts = [row["class"]]
        for source in SOURCES:
            recall = row[f"{source}_recall_pct"]
            parts.append(f"{source} {recall + '%' if recall != NO_SUPPORT else recall} "
                         f"(n={row[f'{source}_support']})")
        gap_value = row["gap_pp"]
        parts.append(f"gap {float(gap_value):+.4f} pp" if gap_value != NO_SUPPORT else f"gap {NO_SUPPORT}")
        print(" | ".join(parts))
    print("Đã lưu submission/t1_gap.csv.")


def yolo_findings(fields, classes, min_area=0):
    if len(fields) != 5:
        return {"bad_row"}
    try:
        label, cx, cy, width, height = map(float, fields)
    except ValueError:
        return {"bad_row"}
    if not all(math.isfinite(number) for number in (label, cx, cy, width, height)):
        return {"non_finite"}
    findings = set()
    if not label.is_integer() or not 0 <= label < classes:
        findings.add("unknown_class")
    if min(width, height) <= 0:
        findings.add("non_positive")
    else:
        if (min(cx - width / 2, cy - height / 2) < -1e-9
                or max(cx + width / 2, cy + height / 2) > 1 + 1e-9):
            findings.add("out_of_bounds")
        if width * height < min_area - 1e-12:
            findings.add("tiny_box")
    return findings


def open_image(path):
    from PIL import Image, ImageOps

    try:
        with Image.open(path) as image:
            image.load()
            return ImageOps.exif_transpose(image)
    except (OSError, SyntaxError, ValueError, OverflowError, StructError, EOFError,
            Image.DecompressionBombError) as error:
        raise FileInputError(path, read_problem(error, "ảnh")) from error


def lot_rows(root):
    rows = [row for row in manifest(root).values() if row["path"].parent == root / "data/lot"]
    require(rows and all(row["scenario"] for row in rows), f"data/manifest.csv thiếu lô hoặc mã scenario. {RESTORE}")
    return rows


def intake_rows(root):
    grouped = defaultdict(set)
    lot = lot_rows(root)
    lot_paths = {row["path"] for row in lot}
    label_paths = {path.with_suffix(".txt") for path in lot_paths}
    for row in lot:
        item = row["id"]
        scenario = row["scenario"]
        grouped[scenario, "total"].add(item)
        image_path = row["path"]
        label_path = image_path.with_suffix(".txt")
        findings = set()
        try:
            with open_image(image_path) as image:
                if image.size != row["size"]:
                    findings.add("bad_image")
        except ValueError:
            findings.add("bad_image")
        if image_path.suffix.lower() not in (".jpg", ".jpeg", ".png") or not re.fullmatch(r"s[0-9]+", item):
            findings.add("bad_pair")
        try:
            lines = label_path.read_text(encoding="utf-8-sig").splitlines()
            records = [line.split() for line in lines if line.strip()]
            if not records:
                findings.add("empty_label")
            for record in records:
                findings.update(yolo_findings(record, len(BOX_CLASSES), 0.0004))
        except FileNotFoundError:
            findings.add("missing_label")
        except (UnicodeError, OSError):
            findings.add("bad_row")
        for code in findings:
            grouped[scenario, code].add(item)
    for path in (root / "data/lot").iterdir():
        if ((path.suffix.lower() in (".jpg", ".jpeg", ".png") and path not in lot_paths)
                or (path.suffix.lower() == ".txt" and path not in label_paths)):
            scenario = next((row["scenario"] for row in lot if row["id"] == path.stem), "NA")
            grouped[scenario, "bad_pair"].add(path.stem)
    for (scenario, code), ids in sorted(grouped.items(), key=lambda entry: (entry[0][0], AUDIT_CODES.index(entry[0][1]))):
        yield {"scenario": scenario, "code": code, "count": len(ids), "ids": ";".join(sorted(ids))}


def intake(root):
    rows = list(intake_rows(root))
    write_csv(root / "submission/t2_format.csv", "t2_format", rows)
    print("Đã lưu submission/t2_format.csv. Xem mã lỗi và ID theo từng scenario.")
    if any(row["code"] == "bad_image" for row in rows):
        print(f"Có ảnh trong data/lot/ bị thiếu hoặc không đọc được. {RESTORE}")


def coverage_rows(rows, found):
    counts = Counter()
    reviewed = Counter()
    for row in rows:
        tags = set(found.get(row["path"].name, ()))
        if not tags:
            continue
        source = row["source"]
        reviewed[source] += 1
        if {"mua", "dem"} <= tags:
            tags.add("mua_dem")
        for tag in tags:
            counts[source, tag] += 1
    for source in SOURCES:
        for tag in REPORTED_TAGS:
            count = counts[source, tag]
            total = reviewed[source]
            yield {"source": source, "tag": tag, "count": count, "reviewed": total,
                   "pct": display_pct(pct(count, total))}


def coverage(root, cuts):
    rows = task_rows(root, "t3")
    required = task_images(assigned(rows, "t3", cuts))
    path = root / "submission/t3_tags.xml"
    try:
        found = parse_xml(path, task_images(rows), "t3", required)
    except OSError as error:
        raise FileInputError(path, read_problem(error)) from error
    except ValueError as error:
        raise FileInputError(path, str(error)) from error
    write_csv(root / "submission/t3_coverage.csv", "t3_coverage", coverage_rows(rows, found))
    print("Đã lưu submission/t3_coverage.csv. Đọc số ảnh đã duyệt theo từng nguồn.")


def mix_lists(inventory):
    by_role = defaultdict(list)
    for item in sorted(inventory.values(), key=lambda row: row["id"]):
        by_role[item["source"], item["role"]].append(item["file"])
    base = by_role["real", "train"]
    synthetic = by_role["synth", "train"]
    val, test = by_role["real", "val"], by_role["real", "test"]
    require(base and val and test and len(synthetic) >= 4 * len(base),
            f"data/manifest.csv thiếu ảnh train, val hoặc test cho mix. {RESTORE}")
    random.Random(0).shuffle(synthetic)
    sizes = (0, len(base) // 2, len(base), 4 * len(base))
    result = {name: base + synthetic[:size] for name, size in zip(MIX_FILES[:4], sizes)}
    return {**result, "val": val, "test": test}


def mix(root):
    for name, paths in mix_lists(manifest(root)).items():
        write_text(root / f"submission/mix/{name}.txt", "\n".join(paths) + "\n")
    print("Đã lưu sáu danh sách vào submission/mix/.")


def parent_rows(root):
    records = {key: [] for key in PARENT_IMAGES}
    for row in read_csv(root / "data/aug/parents.csv", "parents"):
        item = row["id"]
        fields = [row[key] for key in ("class", "x", "y", "w", "h")]
        require(item in records and not yolo_findings(fields, len(AUG_CLASSES)),
                f"data/aug/parents.csv: YOLO sai ở {item}. {RESTORE}")
        label, *values = map(float, fields)
        records[item].append((int(label), *values))
    return records


def decision_rows(path, allowed_ids, choices, required_ids):
    records = {}
    seen = set()
    required = set(required_ids)
    for row in read_csv(path, "decisions"):
        item = row["id"]
        require(item in allowed_ids and item not in seen, f"ID lạ hoặc trùng: {item}.")
        seen.add(item)
        if item not in required and not (row["quyet_dinh"] or row["ly_do"]):
            continue
        require(row["quyet_dinh"] in choices and has_reason(row["ly_do"]),
                f"{item}: chọn {' hoặc '.join(choices)} và ghi lý do.")
        records[item] = row
    missing = required - records.keys()
    require(not missing, f"Thiếu quyết định cho {', '.join(sorted(missing))}.")
    return records


def approved_parents(root, complete=False):
    decisions = decision_rows(root / "submission/t5_parents.csv", PARENT_IMAGES,
                              ("giu", "loai"), PARENT_IMAGES if complete else ())
    selected = [item for item in PARENT_IMAGES if item in decisions and decisions[item]["quyet_dinh"] == "giu"]
    require(len(selected) <= 2, "Chọn tối đa hai ảnh gốc để chạy. Xem lại overlay và t5_parents.csv.")
    return selected


def variant_specs(selected):
    slots = dict(enumerate(selected)) if selected != ["a003"] else {1: "a003"}
    for index in range(12):
        operation = OPERATIONS[index % len(OPERATIONS)]
        slot = (index + index // len(OPERATIONS)) % 2
        if operation == "crop_strong":
            slot = 1 - slot
        parent = slots.get(slot)
        if parent:
            yield f"v{index + 1:02d}", parent, operation


def flip_given(class_id, cx, cy, w, h):
    return {3: 4, 4: 3}.get(class_id, class_id), 1 - cx, cy, w, h


def get_flip(route):
    if route == "given":
        return flip_given
    try:
        from flip_todo import flip_box
    except Exception as error:
        raise ValueError("Không mở được flip_todo.py. Kiểm tra cú pháp hoặc chạy --flip given.") from error

    def student_flip(*box):
        try:
            result = tuple(flip_box(*box))
            require(not yolo_findings(list(map(str, result)), len(AUG_CLASSES)), "Kết quả flip sai.")
            return int(float(result[0])), *map(float, result[1:])
        except Exception as error:
            raise ValueError("Hàm flip_box chưa trả về box YOLO hợp lệ. Sửa TODO hoặc chạy --flip given.") from error

    return student_flip


def crop_labels(boxes, image_size, crop):
    width, height = image_size
    left, top, right, bottom = crop
    crop_width, crop_height = right - left, bottom - top
    result = []
    for label, cx, cy, w, h in boxes:
        x1 = max(left, (cx - w / 2) * width)
        y1 = max(top, (cy - h / 2) * height)
        x2 = min(right, (cx + w / 2) * width)
        y2 = min(bottom, (cy + h / 2) * height)
        kept_w, kept_h = x2 - x1, y2 - y1
        if min(kept_w, kept_h) > 0 and kept_w * kept_h >= 0.30 * w * width * h * height - 1e-9:
            result.append((label, ((x1 + x2) / 2 - left) / crop_width,
                           ((y1 + y2) / 2 - top) / crop_height,
                           kept_w / crop_width, kept_h / crop_height))
    return result


def transform_variant(image, boxes, operation, flip):
    from PIL import Image, ImageChops, ImageEnhance, ImageOps

    if operation == "flip":
        return ImageOps.mirror(image), [flip(*box) for box in boxes]
    if operation in ("brighten", "darken"):
        return ImageEnhance.Brightness(image).enhance(1.20 if operation == "brighten" else 0.07), boxes
    if operation == "noise":
        rng = random.Random(0)
        noise = bytes(max(0, min(255, 128 + round(rng.gauss(0, 7))))
                      for _ in range(image.width * image.height))
        gray = Image.frombytes("L", image.size, noise)
        additive = Image.merge("RGB", (gray, gray, gray))
        return ImageChops.add(image, additive, offset=-128), boxes
    crop = tuple(round(fraction * size) for fraction, size in zip(CROPS[operation], image.size * 2))
    require(crop[0] < crop[2] and crop[1] < crop[3], "Ảnh gốc quá nhỏ để crop.")
    return image.crop(crop), crop_labels(boxes, image.size, crop)


def yolo_text(boxes):
    return "".join(f"{label} " + " ".join(f"{number:.10f}" for number in values) + "\n"
                   for label, *values in boxes)


def run_row(item, parent, operation, route):
    return {"id": item, "parent": parent, "operation": operation, "route": route,
            "image": f"work/aug/{item}.png", "label": f"work/aug/{item}.txt"}


def augment(root, route):
    selected = approved_parents(root)
    require(selected, "Chưa có ảnh gốc được giữ. Duyệt overlay và điền t5_parents.csv.")
    records = parent_rows(root)
    flip = get_flip(route)
    inputs = {item: open_image(root / "data/aug" / PARENT_IMAGES[item]).convert("RGB") for item in selected}
    target = root / "work/aug"
    target.mkdir(parents=True, exist_ok=True)
    rows = []
    with TemporaryDirectory(prefix=".aug-", dir=target) as directory:
        temporary = Path(directory)
        for item, parent, operation in variant_specs(selected):
            result, boxes = transform_variant(inputs[parent], records[parent], operation, flip)
            result.save(temporary / f"{item}.png")
            write_text(temporary / f"{item}.txt", yolo_text(boxes))
            rows.append(run_row(item, parent, operation, route))
        for path in temporary.iterdir():
            path.replace(target / path.name)
    write_csv(root / "submission/t5_run.csv", "t5_run", rows)
    editor(root, "variants")
    print(f"Đã lưu {len(rows)} biến thể và submission/t5_run.csv.")


def load_yolo(path):
    records = []
    for line in read_text(path).splitlines():
        if line.strip():
            fields = line.split()
            if yolo_findings(fields, len(AUG_CLASSES)):
                raise FileInputError(path, "Box YOLO sai định dạng.")
            label, *values = map(float, fields)
            records.append((int(label), *values))
    return records


def overlay_boxes(records, dimensions):
    width, height = dimensions
    return [{"label": AUG_CLASSES[label], "occluded": "0", "attributes": {},
             "bounds": [(cx - w / 2) * width, (cy - h / 2) * height,
                        (cx + w / 2) * width, (cy + h / 2) * height]}
            for label, cx, cy, w, h in records]


def mask_specs(root):
    path = root / "data/aug/masks.json"
    specs = read_json(path)
    if not isinstance(specs, dict) or specs.keys() != set(MASK_IDS):
        raise FileInputError(path, "Cần hai mục belt và wheel.")
    for item in MASK_IDS:
        spec = specs[item]
        if not isinstance(spec, dict):
            raise FileInputError(path, f"Mục {item} sai định dạng.")
        dimensions = (spec.get("width"), spec.get("height"))
        require(all(type(value) is int and value > 0 for value in dimensions),
                f"data/aug/masks.json: kích thước {item} sai. {RESTORE}")
        transform = spec.get("transform")
        require(isinstance(transform, dict) and transform.get("type") == ("flip" if item == "belt" else "crop"),
                f"data/aug/masks.json: phép biến đổi {item} sai. {RESTORE}")
        require(spec.get("image") == f"data/aug/{item}.jpg" and spec.get("draft") == f"data/aug/{item}_start.png",
                f"data/aug/masks.json: đường dẫn {item} sai. {RESTORE}")
    return specs


def mask_png(path, dimensions):
    from PIL import Image, ImageChops

    try:
        with Image.open(path, formats=("PNG",)) as image:
            require(image.size == dimensions, "Cần PNG đúng kích thước đích.")
            image.verify()
    except (SyntaxError, OSError, EOFError, StructError, OverflowError, Image.DecompressionBombError) as error:
        raise FileInputError(path, read_problem(error, "PNG")) from error
    except ValueError as error:
        raise FileInputError(path, str(error)) from error
    with open_image(path) as image:
        if image.size != dimensions or image.mode not in {"1", "L", "RGB", "RGBA"}:
            raise FileInputError(path, "Cần PNG trắng đen đúng kích thước đích.")
        if image.mode in {"RGB", "RGBA"}:
            r, g, b, *alpha = image.split()
            if (ImageChops.difference(r, g).getbbox() or ImageChops.difference(r, b).getbbox()
                    or (alpha and alpha[0].getextrema() != (255, 255))):
                raise FileInputError(path, "Cần mask trắng đen với nền đục.")
        gray = image.convert("L")
        if any(gray.histogram()[1:255]):
            gray.close()
            raise FileInputError(path, "Chỉ nhận pixel đen hoặc trắng.")
        return gray


def data_url(image, kind):
    with io.BytesIO() as stream:
        image.save(stream, format=kind)
        encoded = base64.b64encode(stream.getvalue()).decode("ascii")
    return f"data:image/{kind.lower()};base64,{encoded}"


def editor_masks(root):
    from PIL import ImageOps

    frames = []
    specs = mask_specs(root)
    for item in MASK_IDS:
        spec = specs[item]
        image = open_image(safe_path(root, spec["image"])).convert("RGB")
        if item == "belt":
            target = ImageOps.mirror(image)
        else:
            crop = spec["transform"].get("box")
            require(isinstance(crop, list) and len(crop) == 4 and all(type(value) is int for value in crop)
                    and 0 <= crop[0] < crop[2] <= image.width and 0 <= crop[1] < crop[3] <= image.height,
                    f"data/aug/masks.json: vùng crop wheel sai. {RESTORE}")
            target = image.crop(crop)
        dimensions = (spec["width"], spec["height"])
        require(target.size == dimensions, f"data/aug/masks.json: sai kích thước đích của {item}. {RESTORE}")
        draft = mask_png(safe_path(root, spec["draft"]), dimensions)
        frames.append({"id": item, "width": target.width, "height": target.height,
                       "src": data_url(target, "JPEG"), "draft": data_url(draft, "PNG"),
                       "original": quote(os.path.relpath(safe_path(root, spec["image"]), root / "work")
                                         .replace(os.sep, "/"), safe="/")})
    return {"images": frames}


def editor_review(root, mode):
    if mode == "parents":
        return [(item, root / "data/aug" / PARENT_IMAGES[item], boxes, "") for item, boxes in parent_rows(root).items()]
    return [(row["id"], safe_path(root, row["image"]), load_yolo(safe_path(root, row["label"])),
             f"{row['parent']} · {row['operation']}")
            for row in read_csv(root / "submission/t5_run.csv", "t5_run")]


def editor(root, mode):
    output = root / f"work/{mode}.html"
    if mode == "masks":
        config = editor_masks(root)
    else:
        config = {"task": mode, "title": TASK_NAMES[mode], "classes": list(GAP_CLASSES),
                  "errors": REVIEW_ERRORS, "actions": REVIEW_ACTIONS, "tags": TAGS, "images": []}
        if mode in ("parents", "variants"):
            for item, path, boxes, detail in editor_review(root, mode):
                with open_image(path) as image:
                    width, height = image.size
                config["images"].append({"id": item, "name": path.name, "width": width, "height": height,
                                         "src": quote(os.path.relpath(path, output.parent).replace(os.sep, "/"), safe="/"),
                                         "boxes": overlay_boxes(boxes, (width, height)), "detail": detail})
        else:
            rows = task_rows(root, mode)
            boxes = prelabels(root, mode, task_images(rows)) if mode != "t3" else {}
            for row in rows:
                path, (width, height) = row["path"], row["size"]
                with open_image(path) as image:
                    if image.size != (width, height):
                        raise FileInputError(path, "Ảnh sai kích thước.")
                config["images"].append({"id": row["id"], "name": path.name, "width": width, "height": height,
                                         "src": quote(os.path.relpath(path, output.parent).replace(os.sep, "/"), safe="/"),
                                         "boxes": boxes.get(path.name, []), "tags": [],
                                         "detail": row["scenario"] if mode == "t2" else ""})
    require(config["images"], f"Chưa có ảnh để mở. {AUGMENT_COMMAND if mode == 'variants' else RESTORE}")
    serialized = json.dumps(config, ensure_ascii=False)
    config["draft"] = hashlib.sha256(serialized.encode("utf-8")).hexdigest()[:20]
    template = (root / ("offline/masks.html" if mode == "masks" else "offline/editor.html"))
    html = read_text(template)
    if html.count("__DATA__") != 1:
        raise FileInputError(template, "Mẫu HTML sai định dạng.")
    write_text(output, html.replace("__DATA__", json.dumps(config, ensure_ascii=False).replace("<", "\\u003c")))
    print(f"Mở {shown(output)} trong trình duyệt.")


def setup_parser():
    parser = Parser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True, title="lệnh", metavar="lệnh")
    descriptions = {"doctor": "Kiểm tra cài đặt và dữ liệu.", "task": "Chép ảnh để nạp CVAT.",
                    "editor": "Tạo trang offline.", "normalize": "Chuẩn hóa XML hoặc ZIP từ CVAT.",
                    "gap": "Tính khoảng cách recall.", "intake": "Kiểm định định dạng lô ảnh.",
                    "coverage": "Đếm độ phủ tag.", "mix": "Tạo danh sách tỉ lệ trộn.",
                    "augment": "Tạo biến thể và overlay.", "pack": "Kiểm tra và đóng gói bài nộp."}
    subs = {key: commands.add_parser(key, help=value, description=value) for key, value in descriptions.items()}
    subs["task"].add_argument("task", choices=("t1", "t2", "t3"), metavar="t1|t2|t3")
    subs["editor"].add_argument("task", choices=("t1", "t2", "t3", "masks", "parents", "variants"),
                                metavar="t1|t2|t3|masks|parents|variants")
    subs["normalize"].add_argument("task", choices=("t1", "t3"), metavar="t1|t3")
    subs["normalize"].add_argument("source", type=Path, metavar="TỆP")
    subs["augment"].add_argument("--flip", choices=("given", "todo"), required=True, help="Chọn cách lật.")
    subs["pack"].add_argument("--id", required=True, metavar="MSHV", help="Mã học viên.")
    for key in ("normalize", "coverage", "pack"):
        subs[key].add_argument("--cut", default="", metavar="T1,T2,…", help="Các bài được rút gọn theo thông báo.")
    return parser


def read_problem(error, kind="tệp"):
    if isinstance(error, FileNotFoundError):
        return f"Thiếu {kind}."
    if isinstance(error, UnicodeError):
        return "Tệp cần dùng mã hóa UTF-8."
    if isinstance(error, PermissionError):
        return f"Không mở được {kind}. Đóng tệp nếu đang mở trong ứng dụng khác."
    return f"Không đọc được {kind}."


def input_error(error):
    if isinstance(error, ModuleNotFoundError) and error.name == "PIL":
        return "Thiếu Pillow. Xem bước cài đặt trong README.md."
    if isinstance(error, PermissionError):
        path = Path(error.filename) if error.filename else None
        target = f" {shown(path)}" if path else ""
        return f"Không mở hoặc lưu được tệp{target}. Đóng tệp trong Excel hoặc ứng dụng đang dùng. Kiểm tra quyền ghi rồi thử lại."
    if isinstance(error, FileNotFoundError) and error.filename:
        return str(FileInputError(Path(error.filename), read_problem(error)))
    if isinstance(error, OSError):
        path = Path(error.filename) if error.filename else None
        target = f" {shown(path)}" if path else ""
        return f"Không mở hoặc lưu được tệp{target}. Kiểm tra đường dẫn và quyền truy cập."
    if isinstance(error, UnicodeError):
        return "Tệp sai mã hóa. Lưu lại dưới dạng UTF-8."
    return str(error)


def main(argv=None):
    configure_console()
    try:
        args = setup_parser().parse_args(argv)
        cuts = cut_values(getattr(args, "cut", ""))
        root = root_path()
        if args.command == "task":
            prepare_task(root, args.task)
        elif args.command == "editor":
            editor(root, args.task)
        elif args.command == "normalize":
            normalize(root, args.task, args.source, cuts)
        elif args.command == "coverage":
            coverage(root, cuts)
        elif args.command == "augment":
            augment(root, args.flip)
        elif args.command == "pack":
            from check_submission import pack

            if not (len(args.id) <= 32 and ID_PATTERN.fullmatch(args.id)):
                raise ArgumentError("Mã học viên cần 1–32 ký tự ASCII, bắt đầu bằng chữ hoặc số.")
            return pack(root, cuts, args.id)
        else:
            {"doctor": doctor, "gap": gap, "intake": intake, "mix": mix}[args.command](root)
    except ArgumentError as error:
        print(f"Lỗi định dạng. {error}", file=sys.stderr)
        return 3
    except (OSError, ValueError, ModuleNotFoundError) as error:
        print(f"Lỗi định dạng. {input_error(error)}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
