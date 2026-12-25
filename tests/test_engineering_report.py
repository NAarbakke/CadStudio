"""Specification and unit checks independent of expensive CAD builds."""
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reports"))
import yaml
from engineering_report import UniqueLoader, assembly_rows, component_rows, point, row_members, scalar


class ReportDataTests(unittest.TestCase):
    def test_duplicate_yaml_dimension_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            yaml.load("diameter: 16\ndiameter: 19\n", Loader=UniqueLoader)

    def test_inches_and_metres_convert_to_mm(self):
        model = SimpleNamespace(WALL=0.1875, LENGTH=2)
        self.assertAlmostEqual(scalar({"parameter": "WALL", "unit": "in"}, model), 4.7625)
        self.assertEqual(scalar({"parameter": "LENGTH", "unit": "m"}, model), 2000)
        self.assertEqual(point([0, 10, 20], model), (0, 10, 20))

    def test_invalid_coordinate_and_unit_rejected(self):
        for value in (True, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                scalar(value, SimpleNamespace())
        with self.assertRaises(ValueError):
            scalar({"parameter": "X", "unit": "inch"}, SimpleNamespace(X=1))

    def test_material_density_mass_conversion(self):
        part = SimpleNamespace(label="test", volume=1_000_000,
                               bounding_box=lambda: SimpleNamespace(size=SimpleNamespace(X=100)))
        cfg = {"part_materials": {"test": "steel"},
               "materials": {"steel": {"name": "Test steel", "density_kg_m3": 7800}}}
        other = SimpleNamespace(**{**vars(part), "label": "other"})
        header, known, unknown = component_rows(cfg, [part, other], SimpleNamespace(GROUPS={"core_unit": ["test"]}))
        self.assertEqual(header[-2:], ["Material", "Mass / kg"])
        self.assertEqual(known, ["test", "core unit", "100.0", "1.000", "Test steel", "7.800"])
        self.assertEqual(unknown, ["other", "", "100.0", "1.000", "Unknown", "Unknown"])

    def test_copies_in_a_row_share_one_line(self):
        size = SimpleNamespace(size=SimpleNamespace(X=20))
        parts = [SimpleNamespace(label=name, volume=1_000_000, bounding_box=lambda: size)
                 for name in ("hub", "blade_001", "blade_002", "stage_010")]
        model = SimpleNamespace(GROUPS={"rotor": ["hub", "blade"]}, REPEATS={"blade": (2, 0.0)})
        self.assertEqual(component_rows({}, parts, model)[1:],
                         [["hub", "rotor", "20.0", "1.000"], ["blade x 2", "rotor", "20.0", "2.000"], ["stage 010", "", "20.0", "1.000"]])
        self.assertEqual(assembly_rows(parts, model)[1:], [["rotor", "3", "3.00"], ["(ungrouped)", "1", "1.00"]])
        labels = [part.label for part in parts]
        self.assertEqual(row_members(["blade", "hub", "stage", "bla"], labels), ["blade_001", "blade_002", "hub", "stage_010"])

    def test_material_columns_left_out_without_materials(self):
        part = SimpleNamespace(label="test", volume=1_000_000,
                               bounding_box=lambda: SimpleNamespace(size=SimpleNamespace(X=100)))
        self.assertEqual(component_rows({}, [part], SimpleNamespace()),
                         [["Component", "Sub-assembly", "Length / mm", "Volume / L"], ["test", "", "100.0", "1.000"]])

    def test_missing_material_and_component_rejected(self):
        part = SimpleNamespace(label="test")
        for cfg, message in (({"part_materials": {"missing": "steel"}}, "missing component"),
                             ({"part_materials": {"test": "missing"}}, "Unknown material")):
            with self.assertRaisesRegex(ValueError, message):
                component_rows(cfg, [part], SimpleNamespace())


if __name__ == "__main__":
    unittest.main()
