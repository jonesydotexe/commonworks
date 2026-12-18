"""Registry route fixtures, independent of network and private data."""
import copy
import unittest
from graphlib import CycleError
from resolve import validate

PROJECTS = {"a": {"repository": "example/a", "dependencies": []},
            "b": {"repository": "example/b", "dependencies": ["a"]},
            "child": {"component_of": "b", "dependencies": [], "proposed_inputs": ["a"]}}
ROUTES = {"a": {"project": "a", "paths": ["manifest.toml"]},
          "child": {"project": "b", "paths": ["child/readme.md"]}}


class Registry(unittest.TestCase):
    def test_order_and_component(self):
        order = validate(PROJECTS, ROUTES)
        self.assertLess(order.index("a"), order.index("b"))

    def test_cycle(self):
        p = copy.deepcopy(PROJECTS)
        p["a"]["dependencies"] = ["b"]
        with self.assertRaises(CycleError):
            validate(p, ROUTES)

    def test_unknown_dependency(self):
        p = copy.deepcopy(PROJECTS)
        p["a"]["dependencies"] = ["missing"]
        with self.assertRaisesRegex(ValueError, "unresolved dependencies"):
            validate(p, ROUTES)

    def test_unknown_optional(self):
        p = copy.deepcopy(PROJECTS)
        p["a"]["optional_inputs"] = ["missing"]
        with self.assertRaisesRegex(ValueError, "unresolved optional_inputs"):
            validate(p, ROUTES)

    def test_bad_path(self):
        r = copy.deepcopy(ROUTES)
        r["a"]["paths"] = ["../credentials"]
        with self.assertRaisesRegex(ValueError, "unsafe route"):
            validate(PROJECTS, r)

    def test_wrong_owner(self):
        r = copy.deepcopy(ROUTES)
        r["child"]["project"] = "a"
        with self.assertRaisesRegex(ValueError, "incompatible owning project"):
            validate(PROJECTS, r)


if __name__ == "__main__":
    unittest.main(verbosity=2)
