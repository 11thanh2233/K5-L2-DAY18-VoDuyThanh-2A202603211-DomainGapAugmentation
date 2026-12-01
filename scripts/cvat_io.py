"""Đọc XML CVAT for images 1.1 (trang gán nhãn và CVAT đều xuất định dạng này)."""
import math
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile
from zlib import error as ZlibError

XML_LIMIT = 16 * 1024 * 1024
COORDS = ("xtl", "ytl", "xbr", "ybr")
CLASSES = ("person", "car")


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


def parse_box(element, dimensions):
    label = element.get("label")
    if label not in CLASSES or finite(element.get("rotation", "0")) != 0:
        raise ValueError("Chỉ dùng rectangle không xoay, lớp person hoặc car.")
    x, y, r, b = bounds = [finite(element.get(key)) for key in COORDS]
    width, height = dimensions
    if not (0 <= x < r <= width and 0 <= y < b <= height):
        raise ValueError("Box rỗng hoặc vượt biên.")
    return {"label": label, "bounds": bounds}


def parse_xml(path, images):
    """images: {tên tệp: (rộng, cao)}. Mỗi ảnh phải có mặt một lần (không có box cũng được)."""
    raw = xml_bytes(path)
    if b"\x00" in raw or b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        raise ValueError("XML cần dùng UTF-8 và không có DTD. Xuất lại tệp.")
    try:
        doc = ET.fromstring(raw.decode("utf-8-sig"))
    except (ET.ParseError, UnicodeError) as error:
        raise ValueError("XML sai định dạng. Tải lại từ trang gán nhãn hoặc xuất lại từ CVAT.") from error
    if doc.tag != "annotations" or doc.findtext("version") != "1.1":
        raise ValueError("Chọn định dạng CVAT for images 1.1.")
    by_stem = {name.rsplit(".", 1)[0]: name for name in images}
    found = {}
    for element in doc.findall("image"):
        basename = element.get("name", "").replace("\\", "/").rsplit("/", 1)[-1]
        name = by_stem.get(basename, basename)
        if name not in images or name in found:
            raise ValueError(f"Ảnh lạ hoặc trùng: {basename}.")
        try:
            if (int(element.get("width", "")), int(element.get("height", ""))) != images[name]:
                raise ValueError("Kích thước ảnh sai.")
            if any(child.tag not in ("box", "tag") for child in element):
                raise ValueError("Chỉ dùng rectangle.")
            found[name] = [parse_box(box, images[name]) for box in element.findall("box")]
        except ValueError as error:
            raise ValueError(f"{name}: {error}") from error
    missing = [name for name in images if name not in found]
    if missing:
        raise ValueError(f"Thiếu ảnh {', '.join(missing)}. Xuất đủ 24 ảnh.")
    return found
