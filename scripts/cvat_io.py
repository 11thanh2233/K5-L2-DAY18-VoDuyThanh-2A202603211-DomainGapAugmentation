"""Đọc và ghi XML CVAT for images 1.1."""
import math
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile
from zlib import error as ZlibError

XML_LIMIT = 16 * 1024 * 1024
COORDS = ("xtl", "ytl", "xbr", "ybr")
BOX_CLASSES = ("person", "car", "bus")
TAGS = ("ngay", "dem", "mua", "suong")


def xml_bytes(path):
    try:
        if path.suffix.lower() == ".zip":
            with ZipFile(path) as archive:
                members = [item for item in archive.infolist() if item.filename == "annotations.xml"]
                if len(members) == 1 and members[0].file_size <= XML_LIMIT:
                    return archive.read(members[0])
        elif path.suffix.lower() == ".xml" and path.stat().st_size <= XML_LIMIT:
            return path.read_bytes()
    except (BadZipFile, RuntimeError, NotImplementedError, ZlibError, EOFError) as error:
        raise ValueError("ZIP không đọc được. Xuất lại từ CVAT.") from error
    raise ValueError("Cần XML hoặc ZIP CVAT for images 1.1 có annotations.xml ở gốc.")


def finite(value):
    try:
        number = float(value)
    except (ValueError, TypeError) as error:
        raise ValueError("Cần giá trị số hợp lệ.") from error
    if not math.isfinite(number):
        raise ValueError("Cần giá trị số hữu hạn.")
    return number


def parse_box(element, dimensions, classes, ids):
    label = element.get("label")
    if label not in classes or finite(element.get("rotation", "0")) != 0:
        raise ValueError("Chỉ dùng rectangle không xoay và đúng lớp.")
    bounds = [finite(element.get(key)) for key in COORDS]
    x, y, r, b = bounds
    width, height = dimensions
    if not (0 <= x < r <= width and 0 <= y < b <= height):
        raise ValueError("Box rỗng hoặc vượt biên.")
    occluded = element.get("occluded", "0")
    if occluded not in ("0", "1"):
        raise ValueError("Thuộc tính occluded sai.")
    attributes = {}
    for child in element:
        if child.tag != "attribute" or child.get("name") != "box_id" or attributes or len(child):
            raise ValueError("Rectangle chỉ dùng thuộc tính box_id.")
        box_id = (child.text or "").strip()
        if box_id:
            if box_id in ids:
                raise ValueError("Trùng box_id trong cùng ảnh.")
            ids.add(box_id)
        attributes["box_id"] = box_id
    return {"label": label, "bounds": bounds, "occluded": occluded, "attributes": attributes}


def parse_xml(path, images, mode, required=None):
    """images maps roster basenames to (width, height). Returns records by basename."""
    raw = xml_bytes(path)
    if b"\x00" in raw or b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        raise ValueError("XML cần dùng UTF-8 và không có DTD. Xuất lại tệp.")
    try:
        doc = ET.fromstring(raw.decode("utf-8-sig"))
    except (ET.ParseError, UnicodeError) as error:
        raise ValueError("XML sai định dạng. Tải lại từ editor hoặc xuất lại từ CVAT.") from error
    if (doc.tag != "annotations" or doc.findtext("version") != "1.1"
            or any(item.tag not in {"version", "meta", "image"} for item in doc)):
        raise ValueError("Chọn định dạng CVAT for images 1.1.")
    by_stem = {name.rsplit(".", 1)[0]: name for name in images}
    required = set(images if required is None else required)
    found = {}
    for element in doc.findall("image"):
        basename = element.get("name", "").replace("\\", "/").rsplit("/", 1)[-1]
        name = by_stem.get(basename, basename)
        if name not in images or name in found:
            raise ValueError(f"Ảnh lạ hoặc trùng: {basename}. Mở đúng task rồi xuất lại.")
        width, height = images[name]
        try:
            if (int(element.get("width", "")), int(element.get("height", ""))) != (width, height):
                raise ValueError("Kích thước ảnh sai.")
            if mode == "t3":
                records = []
                for tag in element:
                    label = tag.get("label")
                    if tag.tag != "tag" or label not in TAGS or label in records or len(tag):
                        raise ValueError("Chỉ dùng tag trong danh sách và mỗi tag một lần.")
                    records.append(label)
                if (records or name in required) and sum(tag in records for tag in ("ngay", "dem")) != 1:
                    raise ValueError("Chọn đúng một tag ngay hoặc dem.")
            else:
                classes = BOX_CLASSES[:2] if mode == "t1" else BOX_CLASSES
                ids = set()
                records = []
                for box in element:
                    if box.tag != "box":
                        raise ValueError("Chỉ dùng rectangle.")
                    record = parse_box(box, (width, height), classes, ids)
                    if mode == "t2" and not record["attributes"].get("box_id"):
                        raise ValueError("Box draft thiếu box_id.")
                    records.append(record)
        except ValueError as error:
            raise ValueError(f"{name}: {error}") from error
        found[name] = records
    missing = [name for name in images if name in required and name not in found]
    if missing:
        raise ValueError(f"Thiếu ảnh {', '.join(missing)}. Mở đúng task rồi xuất lại.")
    return found


def xml_text(name, images, found, mode):
    doc = ET.Element("annotations")
    ET.SubElement(doc, "version").text = "1.1"
    task = ET.SubElement(ET.SubElement(doc, "meta"), "task")
    ET.SubElement(task, "name").text = name
    ET.SubElement(task, "size").text = str(len(found))
    for index, (filename, (width, height)) in enumerate(images.items()):
        if filename not in found:
            continue
        image = ET.SubElement(doc, "image", id=str(index), name=filename,
                              width=str(width), height=str(height))
        for record in found[filename]:
            if mode == "t3":
                ET.SubElement(image, "tag", label=record, source="manual")
            else:
                bounds = dict(zip(COORDS, map(str, record["bounds"])))
                box = ET.SubElement(image, "box", label=record["label"], source="manual",
                                    occluded=record["occluded"], z_order="0", **bounds)
                for key, value in record["attributes"].items():
                    ET.SubElement(box, "attribute", name=key).text = value
    ET.indent(doc, space="  ")
    return ET.tostring(doc, encoding="unicode", xml_declaration=True) + "\n"


def write_xml(path, name, images, found, mode):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(xml_text(name, images, found, mode), encoding="utf-8", newline="\n")
