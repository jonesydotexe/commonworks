#!/usr/bin/env python3
"""Read-only registry and route validation. No network or third-party packages."""
import argparse
from graphlib import TopologicalSorter, CycleError
import json
from pathlib import Path, PurePosixPath
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
RELATIONS = ("dependencies", "proposed_inputs", "optional_inputs",
             "component_of", "portfolio", "fork_of")


def validate(projects, routes):
    if not isinstance(projects, dict) or not isinstance(routes, dict):
        raise ValueError("invalid catalog")
    graph = {}
    for key, project in sorted(projects.items()):
        dependencies = project.get("dependencies", [])
        if not isinstance(dependencies, list) or len(dependencies) != len(set(dependencies)):
            raise ValueError(f"{key}: invalid dependencies")
        graph[key] = sorted(dependencies)
        for field in RELATIONS:
            refs = project.get(field, [])
            if isinstance(refs, str):
                refs = [refs]
            if not isinstance(refs, list) or any(r not in projects for r in refs):
                raise ValueError(f"{key}: unresolved {field}")
    order = list(TopologicalSorter(graph).static_order())
    for key, route in sorted(routes.items()):
        if key not in projects or set(route) != {"project", "paths"}:
            raise ValueError(f"{key}: unknown route")
        target = route["project"]
        if target not in projects or "repository" not in projects[target]:
            raise ValueError(f"{key}: missing repository")
        if target != key and target not in (projects[key].get("component_of"), projects[key].get("fork_of")):
            raise ValueError(f"{key}: incompatible owning project")
        paths = route["paths"]
        if not isinstance(paths, list) or not paths or len(paths) != len(set(paths)):
            raise ValueError(f"{key}: invalid paths")
        for value in paths:
            p = PurePosixPath(value)
            if p.is_absolute() or ".." in p.parts or p.as_posix() != value:
                raise ValueError(f"{key}: unsafe route path")
    return order


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", help="resolve one project only")
    parser.add_argument("--checkouts", type=Path, help="directory containing authorised repo checkouts by repository basename")
    args = parser.parse_args()
    try:
        projects = tomllib.loads((ROOT / "manifest.toml").read_text())["projects"]
        catalog = tomllib.loads((ROOT / "context/catalog.toml").read_text())
        if catalog["version"] != 1:
            raise ValueError("unsupported route schema")
        routes = catalog["routes"]
        order = validate(projects, routes)
        selected = {args.project: routes[args.project]} if args.project else routes
        resolved = {}
        for key, row in sorted(selected.items()):
            repo = projects[row["project"]]["repository"]
            if args.checkouts:
                root = (args.checkouts / repo.split("/")[-1]).resolve()
                for route in row["paths"]:
                    p = (root / route).resolve()
                    if not p.is_relative_to(root) or not p.is_file():
                        raise ValueError(f"missing route {key}: {route}")
            resolved[key] = {"repository": repo, "paths": row["paths"]}
        print(json.dumps({"runtime_order": order, "routes": resolved,
                          "checkout_paths_verified": bool(args.checkouts)}, indent=2))
    except (ValueError, KeyError, TypeError, OSError, CycleError) as error:
        print(f"registry: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
