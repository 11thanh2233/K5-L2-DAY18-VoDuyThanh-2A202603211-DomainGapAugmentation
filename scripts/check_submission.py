"""Kiểm tra định dạng và tệp còn thiếu trong submission/."""
from collections import Counter
import csv
import io
import json
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile

from cvat_io import parse_xml
from lab import (
    AUDIT_CODES, AUGMENT_COMMAND, GAP_CLASSES, HEADERS, MASK_IDS, MIX_FILES, NO_SUPPORT,
    REPORTED_TAGS, REVIEW_ACTIONS, REVIEW_ERRORS, SOURCES, FileInputError, Parser,
    approved_parents, assigned, configure_console, count_value, cut_values, decision_rows,
    file_step, has_reason, input_error, load_yolo, lot_rows, manifest, mask_png, mask_specs,
    mix_lists, number_value, prelabels, read_csv, read_problem, read_text,
    require, root_path, run_row, safe_path, task_images, task_rows, variant_specs,
)

FILE_LIMIT = 90_000_000
PHIEU = "PHIEU_NHAN_LO.md"
SECTIONS = "①②③④⑤⑥"
CURVE_FIELDS = (
    "1K–2K tăng (pp/1.000 ảnh)", "1K–2K chi phí (ảnh/pp)",
    "10K–11K tăng (pp/1.000 ảnh)", "10K–11K chi phí (ảnh/pp)",
    "Ca 300 ảnh mưa đêm tăng (pp)", "Ca 300 ảnh ban ngày tăng (pp)",
)
GROUPED_NUMBER = re.compile(r"[+-]?[1-9][0-9]{0,2}(?:\.[0-9]{3})+(?:,[0-9]+)?"
                            r"|[+-]?[1-9][0-9]{0,2}(?:,[0-9]{3})+(?:\.[0-9]+)?")
CSV_FILES = {
    "t1_gap.csv": "t1_gap", "t2_format.csv": "t2_format", "t2_review.csv": "t2_review",
    "t3_coverage.csv": "t3_coverage", "t5_parents.csv": "decisions", "t5_run.csv": "t5_run",
    "t5_review.csv": "decisions", "t5_masks.csv": "t5_masks",
}


def form_sections(text):
    sections = list(re.finditer(r"^##\s+([①②③④⑤⑥])(?:\s[^\n]*)?$", text, re.MULTILINE))
    require("".join(section[1] for section in sections) == SECTIONS, "Giữ đủ sáu đề mục ①–⑥.")
    bodies = {}
    for index, section in enumerate(sections):
        end = sections[index + 1].start() if index + 1 < len(sections) else len(text)
        bodies[section[1]] = re.sub(r"<!--.*?-->", "", text[section.end():end], flags=re.DOTALL)
    return bodies


def curve_answers(section):
    fields = {}
    issues = []
    for name in CURVE_FIELDS:
        rows = re.findall(rf"^[ \t]*\|[ \t]*{re.escape(name)}[ \t]*\|([^|\n]*)\|[ \t]*$",
                          section, re.MULTILINE)
        if len(rows) != 1:
            continue
        value = rows[0].strip().removesuffix("%").rstrip()
        if GROUPED_NUMBER.fullmatch(value):
            issues.append(f"Ô ⑥, dòng «{name}» có số dễ nhầm với dấu tách hàng nghìn. "
                          "Viết 1667 liền nếu là số nguyên, hoặc dùng tối đa 2 chữ số thập phân.")
        elif re.fullmatch(r"[+-]?[0-9]{1,8}(?:[.,][0-9]{1,8})?", value):
            fields[name] = number_value(value)
    return fields, issues


def check_form(path):
    sections = form_sections(read_text(path))
    for section, answer in sections.items():
        require(any(re.search(r"[^\W_]", line) for line in answer.splitlines()
                    if not line.lstrip().startswith((">", "|")) and line.strip() not in {"...", "…"}),
                f"Điền câu trả lời ở ô {section}. Dòng bắt đầu bằng > không được tính. Viết ở dòng bên dưới.")
    fields, issues = curve_answers(sections["⑥"])
    if issues:
        raise ValueError(" ".join(issues))
    require(len(fields) == len(CURVE_FIELDS),
            "Điền một số vào mỗi dòng kết quả trong bảng ở ô ⑥.")


def rate(value, lower=0):
    require(lower <= number_value(value) <= 100, "Giá trị phần trăm vượt phạm vi. Kiểm tra lại ô số.")


def check_gap(path):
    rows = read_csv(path, "t1_gap")
    require(Counter(row["class"] for row in rows) == Counter(GAP_CLASSES), "Cần hai dòng person và car.")
    for row in rows:
        zero = False
        for source in SOURCES:
            tp, fn, support = (count_value(row[f"{source}_{key}"]) for key in ("tp", "fn", "support"))
            require(tp + fn == support, "TP và FN phải cộng thành support.")
            value = row[f"{source}_recall_pct"]
            if support:
                rate(value)
            else:
                zero = True
                require(value == NO_SUPPORT, f"Ghi {NO_SUPPORT} khi support bằng 0.")
        if zero:
            require(row["gap_pp"] == NO_SUPPORT, f"Ghi {NO_SUPPORT} khi thiếu support.")
        else:
            rate(row["gap_pp"], -100)


def check_audit(path, lot):
    scopes = {row["id"]: row["scenario"] for row in lot}
    seen = set()
    totals = set()
    for row in read_csv(path, "t2_format"):
        scenario, code = row["scenario"], row["code"]
        key = scenario, code
        require(code in AUDIT_CODES and key not in seen and
                (scenario in scopes.values() or (scenario == "NA" and code == "bad_pair")),
                "Mã scenario hoặc mã lỗi sai hoặc trùng.")
        seen.add(key)
        ids = row["ids"].split(";") if row["ids"] else []
        require(len(ids) == len(set(ids)) == count_value(row["count"]), "Cột count cần khớp danh sách ID.")
        require(all(scopes.get(item, "NA") == scenario or (code == "bad_pair" and item not in scopes)
                    for item in ids), "ID trong cột ids thuộc scenario khác hoặc nằm ngoài lô.")
        if code == "total":
            totals.add(scenario)
            require(set(ids) == {item for item, group in scopes.items() if group == scenario},
                    "Dòng total cần đủ ảnh của scenario.")
    require(totals == set(scopes.values()), "Cần một dòng total cho mỗi scenario. Chạy lại intake.")


def check_t2(path, box_ids, required):
    seen = set()
    completed = set()
    for row in read_csv(path, "t2_review"):
        item = row["id"]
        require(item in box_ids and item not in seen, f"ID lạ hoặc trùng: {item}.")
        seen.add(item)
        if item not in required and not any(value for key, value in row.items() if key != "id"):
            continue
        error, action = row["loai_loi"], row["xu_ly"]
        require(row["da_duyet"] == "co" and error in REVIEW_ERRORS,
                f"{item}: đánh dấu co và chọn loại lỗi hoặc dat.")
        if error == "dat":
            require(not row["box_id"] and not action, f"{item}: dòng dat để trống box_id và xu_ly.")
        else:
            require(row["box_id"] in box_ids[item] and action in REVIEW_ACTIONS and has_reason(row["ghi_chu"]),
                    f"{item}: chọn box_id trong ảnh, cách xử lý và ghi chú.")
        completed.add(item)
    require(required <= completed, f"Thiếu dòng đã duyệt: {', '.join(sorted(required - completed))}.")


def check_coverage(path, roster):
    expected = {(source, tag) for source in SOURCES for tag in REPORTED_TAGS}
    seen = set()
    counts = Counter(item["source"] for item in roster)
    denominators = {}
    for row in read_csv(path, "t3_coverage"):
        source, tag = row["source"], row["tag"]
        key = source, tag
        require(key in expected and key not in seen, "Dòng nguồn hoặc tag sai hoặc trùng.")
        seen.add(key)
        numerator, denominator = count_value(row["count"]), count_value(row["reviewed"])
        require(numerator <= denominator <= counts[source] and denominators.setdefault(source, denominator) == denominator,
                "Số ảnh hoặc mẫu số sai phạm vi.")
        if denominator:
            rate(row["pct"])
        else:
            require(row["pct"] == NO_SUPPORT, f"Ghi {NO_SUPPORT} khi chưa có ảnh được duyệt.")
    require(seen == expected, "Cần đủ năm tag cho mỗi nguồn. Chạy lại coverage.")


def check_mix(directory, inventory):
    for name, expected in mix_lists(inventory).items():
        path = directory / f"{name}.txt"
        if path.stat().st_size >= FILE_LIMIT:
            raise FileInputError(path, "Tệp cần nhỏ hơn 90 MB.")
        if read_text(path).splitlines() != expected:
            raise FileInputError(path, "Danh sách khác kết quả của lệnh mix.")


def check_run(root, path):
    rows = read_csv(path, "t5_run")
    routes = {row["route"] for row in rows}
    require(len(routes) == 1 and routes <= {"given", "todo"}, f"Route không hợp lệ. {AUGMENT_COMMAND}")
    route = routes.pop()
    specs = list(variant_specs(approved_parents(root)))
    require(rows == [run_row(*spec, route) for spec in specs], f"Run chưa khớp các ảnh giữ lại. {AUGMENT_COMMAND}")
    for row in rows:
        label = safe_path(root, row["label"])
        if not label.is_file() or label.stat().st_size >= FILE_LIMIT:
            raise FileInputError(label, "Tệp thiếu hoặc vượt 90 MB.")
        load_yolo(label)
    if route == "todo":
        script = root / "scripts/flip_todo.py"
        require(script.is_file() and script.stat().st_size < FILE_LIMIT,
                f"Thiếu scripts/flip_todo.py hoặc tệp vượt giới hạn. {AUGMENT_COMMAND}")
    return rows, route


def check_mask_rows(path):
    seen = set()
    for row in read_csv(path, "t5_masks"):
        item = row["id"]
        require(item in MASK_IDS and item not in seen, f"ID lạ hoặc trùng: {item}.")
        seen.add(item)
        if item == "belt":
            require(row["occupant"] in ("driver", "passenger") and row["part"] in ("diagonal", "lap"),
                    "Điền occupant và part cho belt.")
        else:
            require(not row["occupant"] and not row["part"], "Để trống occupant và part cho wheel.")
        require(row["truncated"] in ("true", "false"), f"{item}: điền truncated là true hoặc false.")
    require(seen == set(MASK_IDS), "Cần cả hai dòng belt và wheel.")


def inspect_submission(root, cuts):
    inventory = manifest(root)
    t1, t2, t3 = (task_rows(root, task, inventory) for task in ("t1", "t2", "t3"))
    t2_boxes = prelabels(root, "t2", task_images(t2))
    box_ids = {row["id"]: {box["attributes"]["box_id"] for box in t2_boxes[row["path"].name]} for row in t2}
    lot = lot_rows(root)
    masks = mask_specs(root)
    folder = root / "submission"
    issues = []

    def check(name, operation):
        path = folder / name
        try:
            if path.is_file():
                if path.stat().st_size >= FILE_LIMIT:
                    raise FileInputError(path, "Tệp cần nhỏ hơn 90 MB.")
            return operation(path)
        except FileInputError as error:
            if str(error) not in issues:
                issues.append(str(error))
            return None
        except OSError as error:
            issues.append(input_error(error))
            return None
        except ValueError as error:
            detail = f"submission/{name}: {error}"
            if name in {"t1_gap.csv", "t2_format.csv", "t3_coverage.csv"}:
                detail += f" {file_step(path)}"
            issues.append(detail)
            return None

    def xml(path, task, rows):
        try:
            parse_xml(path, task_images(rows), task, task_images(assigned(rows, task, cuts)))
        except OSError as error:
            raise FileInputError(path, read_problem(error)) from error
        except ValueError as error:
            raise FileInputError(path, str(error)) from error

    check(PHIEU, check_form)
    check("t1_boxes.xml", lambda path: xml(path, "t1", t1))
    check("t1_gap.csv", check_gap)
    check("t2_format.csv", lambda path: check_audit(path, lot))
    check("t2_review.csv", lambda path: check_t2(path, box_ids, {row["id"] for row in assigned(t2, "t2", cuts)}))
    check("t3_tags.xml", lambda path: xml(path, "t3", t3))
    check("t3_coverage.csv", lambda path: check_coverage(path, t3))
    check("mix", lambda path: check_mix(path, inventory))
    check("t5_parents.csv", lambda path: approved_parents(root, complete=True))
    run = check("t5_run.csv", lambda path: check_run(root, path))
    if run:
        valid = [row["id"] for row in run[0]]
        check("t5_review.csv", lambda path: decision_rows(path, valid, ("giu", "sua", "loai"),
                                                        assigned(valid, "t5", cuts)))
    else:
        check("t5_review.csv", lambda path: read_csv(path, "decisions"))
    check("t5_masks.csv", check_mask_rows)
    for item, spec in masks.items():
        check(f"t5_{item}.png", lambda path: mask_png(path, (spec["width"], spec["height"])).close())
    return issues, run, masks


def report(issues):
    if issues:
        print("Lỗi định dạng")
        for issue in issues:
            print(f"- {issue}")
        return 2
    print("Đạt kiểm tra định dạng")
    return 0


def canonical_csv(path, schema):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=HEADERS[schema], lineterminator="\n")
    writer.writeheader()
    writer.writerows(read_csv(path, schema))
    return output.getvalue().encode("utf-8")


def pack(root, cuts, student_id):
    issues, run, masks = inspect_submission(root, cuts)
    if issues:
        return report(issues)
    rows, route = run
    output = root / f"day18_{student_id}.zip"
    with NamedTemporaryFile(dir=root, prefix=".day18-", suffix=".zip", delete=False) as stream:
        temporary = Path(stream.name)
    try:
        with ZipFile(temporary, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr("meta.json", json.dumps({"id": student_id, "cut": sorted(item.upper() for item in cuts)},
                                                   ensure_ascii=False) + "\n")
            for name, schema in CSV_FILES.items():
                path = root / "submission" / name
                archive.writestr(f"submission/{name}", canonical_csv(path, schema))
            evidence = [PHIEU, "t1_boxes.xml", "t3_tags.xml", *(f"mix/{name}.txt" for name in MIX_FILES)]
            for name in evidence:
                archive.write(root / "submission" / name, f"submission/{name}")
            for item, spec in masks.items():
                name = f"submission/t5_{item}.png"
                with mask_png(root / name, (spec["width"], spec["height"])) as mask, io.BytesIO() as stream:
                    mask.save(stream, format="PNG")
                    archive.writestr(name, stream.getvalue())
            for row in rows:
                archive.write(root / row["label"], row["label"])
            if route == "todo":
                archive.write(root / "scripts/flip_todo.py", "scripts/flip_todo.py")
        require(temporary.stat().st_size < FILE_LIMIT, "ZIP cần nhỏ hơn 90 MB. Kiểm tra các tệp trong submission/.")
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
    report([])
    print(f"Đã tạo {output.name}. Nộp tệp ZIP theo SUBMISSION.md.")
    return 0


def main(argv=None):
    configure_console()
    parser = Parser(description=__doc__)
    parser.add_argument("--cut", default="", metavar="T1,T2,…", help="Các bài được rút gọn theo thông báo.")
    try:
        args = parser.parse_args(argv)
        issues, _, _ = inspect_submission(root_path(), cut_values(args.cut))
    except (ValueError, OSError, ModuleNotFoundError) as error:
        print(f"Lỗi định dạng. {input_error(error)}", file=sys.stderr)
        return 3
    return report(issues)


if __name__ == "__main__":
    raise SystemExit(main())
