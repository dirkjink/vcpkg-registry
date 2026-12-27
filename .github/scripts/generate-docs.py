#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: BSD-3-Clause
"""Generate the documentation from the ports.

Writes docs/index.md, with the configuration to copy, and one page per port,
docs/ports/<port>.md. Everything comes from ports/<port>/vcpkg.json, versions/
and test/<port>/, whose project the Build workflow builds and runs. The pages
are not checked in. The table of the ports in README.md is; --readme writes it
and --check fails if it is out of date.

Usage: python3 .github/scripts/generate-docs.py [--readme | --check]
"""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO_URL = "https://github.com/dirkjink/vcpkg-registry"
SITE_URL = "https://dirkjink.github.io/vcpkg-registry"
BEGIN = "<!-- ports:begin, written by .github/scripts/generate-docs.py --readme -->"
END = "<!-- ports:end -->"
# The names in the "supports" expressions of vcpkg
SYSTEMS = {
    "linux": "Linux",
    "osx": "macOS",
    "windows": "Windows",
    "mingw": "Windows with MinGW",
    "android": "Android",
    "ios": "iOS",
}
LANGUAGES = {".c": "c", ".cpp": "cpp", ".txt": "cmake"}


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def version_of(entry: dict) -> str:
    """The version of a manifest or of an entry in versions/, as vcpkg writes it."""
    keys = ("version", "version-semver", "version-date", "version-string")
    version = next(entry[key] for key in keys if key in entry)
    port_version = entry.get("port-version", 0)
    return f"{version}#{port_version}" if port_version else version


def systems_of(manifest: dict) -> str:
    supports = manifest.get("supports")
    if not supports:
        return "all"
    names = [name.strip() for name in supports.split("|")]
    if all(name in SYSTEMS for name in names):
        return ", ".join(SYSTEMS[name] for name in names)
    return "`" + supports.replace("|", "\\|") + "`"


def text_of(value: str | list) -> str:
    """A description, which can be a list of paragraphs."""
    return value if isinstance(value, str) else "\n\n".join(value)


def load_ports() -> list[dict]:
    ports = [read_json(path) for path in sorted(ROOT.glob("ports/*/vcpkg.json"))]
    if not ports:
        sys.exit("error: no ports found")
    return ports


def table(ports: list[dict], link: str) -> str:
    """The table of the ports; LINK is the address of a page, with {} for the port."""
    lines = ["| Port | Version | Contents | Systems |", "| --- | --- | --- | --- |"]
    for port in ports:
        summary = text_of(port["description"]).split("\n")[0].replace("|", "\\|")
        name = port["name"]
        lines.append(f"| [`{name}`]({link.format(name)}) | {version_of(port)} | {summary} | {systems_of(port)} |")
    return "\n".join(lines)


def code(language: str, text: str) -> str:
    return f"```{language}\n{text.strip()}\n```"


def without_header(text: str) -> str:
    """TEXT without the comment lines at its start (copyright and license)."""
    return re.sub(r"\A(?:(?:#|//)(?: .*)?\n|\n)+", "", text)


def readme_section(title: str) -> str:
    """The section TITLE of README.md, so that its text exists only once."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    match = re.search(rf"^### {re.escape(title)}\n(.*?)(?=^##)", readme, re.MULTILINE | re.DOTALL)
    if not match:
        sys.exit(f"error: README.md has no section '{title}'")
    return match.group(1).strip()


def index_page(ports: list[dict]) -> str:
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout.strip()
    configuration = {
        "default-registry": read_json(ROOT / "test/vcpkg-configuration.json")["default-registry"],
        "registries": [
            {
                "kind": "git",
                "repository": REPO_URL,
                "baseline": commit,
                "packages": [port["name"] for port in ports],
            }
        ],
    }
    return f"""# vcpkg registry of dirkjink

The central [vcpkg registry](https://learn.microsoft.com/vcpkg/concepts/registries) for the C and C++ libraries of
[github.com/dirkjink](https://github.com/dirkjink). A project adds it once and can then install every port below.

## Ports

{table(ports, "ports/{}.md")}

## Set up the registry

Save this as `vcpkg-configuration.json`, beside the `vcpkg.json` of your project:

{code("json", json.dumps(configuration, indent=2))}

- The baseline of a registry is the commit whose versions vcpkg takes. For this registry, it is the newest one, and
  for vcpkg the one that the ports are tested with. To update the ports later, copy the new commit from this page.
- `packages` lists the ports that come from this registry. All others come from vcpkg itself.

Then add the ports that you need to `vcpkg.json`. The page of each port shows how, with an example.

## Windows with MinGW

{readme_section("Windows with MinGW")}

---

This site is generated from the [ports]({REPO_URL}) at commit [`{commit[:7]}`]({REPO_URL}/tree/{commit}).
"""


def dependency_lines(dependencies: list, names: set[str]) -> list[str]:
    """What an installation brings along; tools that only build the port are left out."""
    lines = []
    for item in dependencies:
        entry = {"name": item} if isinstance(item, str) else item
        if entry.get("host"):
            continue
        name = entry["name"]
        known = f"[`{name}`]({name}.md)" if name in names else f"[`{name}`](https://vcpkg.io/en/package/{name})"
        platform = f", only for `{entry['platform']}`" if "platform" in entry else ""
        lines.append(f"- {known}{platform}")
    return lines


def port_page(port: dict, names: set[str]) -> str:
    name = port["name"]
    rows = [("Version", version_of(port)), ("License", port.get("license") or "see the project")]
    rows.append(("Systems", systems_of(port)))
    if "homepage" in port:
        rows.append(("Project", f"<{port['homepage']}>"))
    if "documentation" in port:
        rows.append(("Documentation", f"<{port['documentation']}>"))
    rows.append(("Files of the port", f"[ports/{name}]({REPO_URL}/tree/main/ports/{name})"))
    parts = [
        f"# {name}",
        text_of(port["description"]),
        "| | |\n| --- | --- |\n" + "\n".join(f"| {key} | {value} |" for key, value in rows),
        "## Install",
        "[Set up the registry](../index.md#set-up-the-registry) once, then add the port to `vcpkg.json`:",
        code("json", json.dumps({"dependencies": [name]}, indent=2)),
    ]

    example = ROOT / "test" / name
    sources = sorted(path for path in example.glob("main.*") if path.suffix in LANGUAGES)
    if not sources:
        sys.exit(f"error: test/{name} has no main.c or main.cpp")
    parts += ["## Example", "The CI of this registry builds and runs this project."]
    for path in [example / "CMakeLists.txt", *sources]:
        source = without_header(path.read_text(encoding="utf-8"))
        parts += [f"`{path.name}`:", code(LANGUAGES[path.suffix], source)]

    features = port.get("features", {})
    if features:
        lines = [f"| `{key}` | {text_of(value['description'])} |" for key, value in sorted(features.items())]
        parts += ["## Features", "| Feature | Effect |\n| --- | --- |\n" + "\n".join(lines)]

    dependencies = dependency_lines(port.get("dependencies", []), names)
    if dependencies:
        parts += ["## Dependencies", "vcpkg installs these ports, too:", "\n".join(dependencies)]

    versions = read_json(ROOT / "versions" / f"{name[0]}-" / f"{name}.json")["versions"]
    parts += [
        "## Versions",
        "A number after `#` counts changes of the port for the same version of the library.",
        "\n".join(f"- {version_of(entry)}" for entry in versions),
    ]
    return "\n\n".join(parts) + "\n"


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if len(sys.argv) > 2 or mode not in ("", "--readme", "--check"):
        sys.exit(__doc__)
    ports = load_ports()

    if mode:
        path = ROOT / "README.md"
        readme = path.read_text(encoding="utf-8")
        before, begin, rest = readme.partition(BEGIN)
        _, end, after = rest.partition(END)
        if not begin or not end:
            sys.exit("error: README.md has no marks for the table of the ports")
        new = f"{before}{BEGIN}\n\n{table(ports, SITE_URL + '/ports/{}/')}\n\n{END}{after}"
        if mode == "--check" and new != readme:
            sys.exit("error: the table in README.md is out of date, run generate-docs.py --readme")
        path.write_text(new, encoding="utf-8")
        return

    names = {port["name"] for port in ports}
    pages = {"index.md": index_page(ports)}
    pages |= {f"ports/{port['name']}.md": port_page(port, names) for port in ports}
    for name, text in pages.items():
        path = ROOT / "docs" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    print(f"wrote {len(pages)} pages to docs/")


if __name__ == "__main__":
    main()
