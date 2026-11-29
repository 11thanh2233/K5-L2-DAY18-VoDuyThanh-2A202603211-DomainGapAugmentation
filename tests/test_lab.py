from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_submission import CURVE_FIELDS, SECTIONS, check_form, curve_answers
from cvat_io import parse_xml, xml_text
from lab import (
    NO_SUPPORT, configure_console, count_value, coverage_rows, crop_labels, flip_given, gap_rows,
    mask_png, mix_lists, number_value, read_csv, transform_variant, variant_specs, yolo_findings,
)


class LabTests(unittest.TestCase):
    def test_csv_excel(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "review.csv"
            path.write_bytes(("\ufeffid;quyet_dinh;ly_do\r\n"
                              ' Dummy ; GiU ;"Giữ; lý do\ntrên hai dòng"\r\n').encode("utf-8"))
            self.assertEqual(read_csv(path, "decisions"), [
                {"id": "dummy", "quyet_dinh": "giu", "ly_do": "Giữ; lý do\ntrên hai dòng"},
            ])

    def test_number_inputs(self):
        for value in ("26,0", "26.0", " 26 "):
            self.assertEqual(count_value(value), 26)
        with self.assertRaisesRegex(ValueError, "số nguyên"):
            count_value("26,01")
        self.assertEqual(number_value(" 26,25 % "), 26.25)

    def test_curve_rejects_thousands_grouping(self):
        field = CURVE_FIELDS[0]
        for value in ("1.667", "+2,345%", "-12.345.678", "1,234,567.89"):
            with self.subTest(value=value):
                values, issues = curve_answers(f"| {field} | {value} |")
                self.assertEqual(values, {})
                self.assertIn(field, issues[0])
                self.assertIn("Viết 1667", issues[0])
        for value, expected in (("1234", 1234), ("1234,56", 1234.56), ("0.125%", .125)):
            self.assertEqual(curve_answers(f"| {field} | {value} |"), ({field: expected}, []))

    def test_form_explains_that_hint_lines_do_not_count(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "form.md"
            path.write_text("".join(f"## {number}\n\n> Dòng gợi ý.\n\n" for number in SECTIONS),
                            encoding="utf-8")
            with self.assertRaisesRegex(ValueError, r"ô ①.*bắt đầu bằng >.*bên dưới"):
                check_form(path)

    def test_xml_round_trip_and_empty_image(self):
        images = {"example.jpg": (100, 50), "empty.jpg": (100, 50)}
        draft = {"example.jpg": [{"label": "person", "bounds": [2, 3.5, 12, 25], "occluded": "0", "attributes": {}}],
                 "empty.jpg": []}
        with TemporaryDirectory() as directory:
            path = Path(directory) / "download.zip"
            content = xml_text("Tên khác", images, draft, "t1").replace('name="example.jpg"', 'name="images/example.jpg"')
            with ZipFile(path, "w") as archive:
                archive.writestr("annotations.xml", ("\ufeff" + content).encode("utf-8"))
            self.assertEqual(parse_xml(path, images, "t1"), draft)

    def test_xml_rejects_duplicate_and_invalid_boxes(self):
        images = {"a.jpg": (20, 10)}
        text = '<annotations><version>1.1</version>{}</annotations>'
        frame = '<image name="a.jpg" width="20" height="10">{}</image>'
        with TemporaryDirectory() as directory:
            path = Path(directory) / "test.xml"
            for bad in (frame.format("") * 2,
                        frame.format('<box label="person" xtl="NaN" ytl="1" xbr="4" ybr="3"/>'),
                        frame.format('<box label="person" xtl="1" ytl="1" xbr="21" ybr="3"/>'),
                        frame.format('<tag label="ngay"/>')):
                with self.subTest(bad=bad):
                    path.write_text(text.format(bad), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        parse_xml(path, images, "t1")

    def test_gap_uses_class_counts_and_support(self):
        predictions = [{"domain": domain, "class": label, "id": "toy", "conf": ".5",
                        "x1": "2", "y1": "3", "x2": "12", "y2": "13"}
                       for domain, label in (("synth", "person"), ("real", "person"), ("real", "car"))]
        totals = [dict(domain=domain, support=support, unmatched_predictions=unmatched, **{"class": label})
                  for domain, label, support, unmatched in (
                      ("synth", "person", "2", "0"), ("real", "person", "3", "1"),
                      ("synth", "car", "0", "0"), ("real", "car", "1", "0"))]
        person, car = gap_rows(predictions, totals)
        self.assertEqual((person["synth_tp"], person["real_fn"], person["gap_pp"]), (1, 3, "50.0000"))
        self.assertEqual(car["gap_pp"], NO_SUPPORT)

    def test_yolo_boundaries(self):
        self.assertEqual(yolo_findings("0 .01 .01 .02 .02".split(), 3, .0004), set())
        self.assertEqual(yolo_findings("0 0 .5 .2 .3".split(), 3, .0004), {"out_of_bounds"})
        self.assertEqual(yolo_findings("0 .5 .5 .01 .01".split(), 3, .0004), {"tiny_box"})
        self.assertEqual(yolo_findings("0 nan .5 .2 .3".split(), 3), {"non_finite"})
        self.assertEqual(yolo_findings("2.5 .5 .5 .2 .3".split(), 3), {"unknown_class"})

    def test_coverage_counts_unique_and_keeps_zero(self):
        rows = [{"source": domain, "path": Path(f"{index}.jpg")}
                for index, domain in enumerate(("synth", "synth", "real", "real"))]
        found = {"0.jpg": ["dem", "mua", "mua"], "1.jpg": ["dem"], "2.jpg": ["ngay"], "3.jpg": []}
        values = {(row["source"], row["tag"]): row for row in coverage_rows(rows, found)}
        self.assertEqual(len(values), 10)
        self.assertEqual(values["synth", "mua_dem"]["pct"], "50.0000")
        self.assertEqual(values["real", "suong"]["pct"], "0.0000")
        self.assertEqual(values["real", "ngay"]["reviewed"], 1)

    def test_mix_is_deterministic_nested_and_real_holdouts(self):
        inventory = {}
        for source, role, count in (("real", "train", 4), ("synth", "train", 16),
                                    ("real", "val", 1), ("real", "test", 1), ("synth", "test", 1)):
            for index in range(count):
                item = f"{source}_{role}_{index:02d}"
                inventory[item] = dict(id=item, file=f"data/{item}.jpg", source=source, role=role)
        lists = mix_lists(inventory)
        previous = []
        for name, count in (("train_000", 4), ("train_050", 6), ("train_100", 8), ("train_400", 20)):
            self.assertEqual(len(lists[name]), count)
            self.assertEqual(lists[name][:len(previous)], previous)
            previous = lists[name]
        self.assertEqual(lists["test"], ["data/real_test_00.jpg"])
        self.assertEqual(lists, mix_lists(dict(reversed(list(inventory.items())))))

    def test_flip_crop_and_deterministic_noise(self):
        self.assertEqual(flip_given(3, .25, .5, .125, .5), (4, .75, .5, .125, .5))
        self.assertEqual(flip_given(4, .75, .5, .125, .5), (3, .25, .5, .125, .5))
        self.assertEqual(flip_given(1, .25, .5, .125, .5), (1, .75, .5, .125, .5))
        boxes = [(0, .5, .5, .5, .5), (1, .24, .5, .10, .20)]
        crop = crop_labels(boxes, (100, 100), (35, 0, 100, 100))
        self.assertEqual(len(crop), 1)
        self.assertAlmostEqual(crop[0][3], 40 / 65)
        image = Image.new("RGB", (20, 20), (64, 120, 200))
        first, _ = transform_variant(image, boxes, "noise", flip_given)
        second, _ = transform_variant(image, boxes, "noise", flip_given)
        self.assertEqual(first.tobytes(), second.tobytes())
        self.assertNotEqual(first.tobytes(), image.tobytes())
        some = list(variant_specs(["a002"]))
        self.assertEqual(len(some), 6)
        self.assertEqual(len({row[2] for row in some}), 6)
        self.assertNotEqual([row[0] for row in some], sorted(f"v{i:02}" for i in range(1, 7)))

    def test_mask_accepts_opaque_grayscale_and_rejects_other_pixels(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "mask.png"
            image = Image.new("RGBA", (3, 2), (0, 0, 0, 255))
            image.putpixel((0, 1), (255, 255, 255, 255))
            image.save(path)
            with mask_png(path, (3, 2)) as mask:
                self.assertEqual(mask.mode, "L")
                self.assertEqual(mask.getpixel((0, 1)), 255)
            for color in ((255, 2, 255, 255), (128, 128, 128, 255), (255, 255, 255, 0)):
                image.putpixel((0, 1), color)
                image.save(path)
                with self.assertRaises(ValueError):
                    mask_png(path, (3, 2))


configure_console()
