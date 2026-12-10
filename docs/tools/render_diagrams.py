"""Render local Mermaid sources to portable SVG; validate source hashes with --check."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

DIAGRAMS = Path(__file__).resolve().parents[1] / "diagrams"


def digest(path):
    return hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", help="Path to installed @mermaid-js/mermaid-cli/src/cli.js")
    parser.add_argument("--browser", help="Optional local Chromium/Chrome/Edge executable")
    parser.add_argument("--check", action="store_true", help="Check assets and source hashes without rendering")
    args = parser.parse_args()
    sources = sorted(DIAGRAMS.glob("*.mmd"))
    config = DIAGRAMS / "mermaid-config.json"
    manifest_path = DIAGRAMS / "render-manifest.json"
    if args.check:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest["config_hash"] != digest(config):
            raise ValueError("Renderer config changed; regenerate SVG files")
        if set(manifest["sources"]) != {source.name for source in sources}:
            raise ValueError("Diagram source inventory changed")
        for source in sources:
            if manifest["sources"][source.name] != digest(source):
                raise ValueError(f"Stale SVG source: {source.name}")
            svg = ElementTree.parse(DIAGRAMS / "assets" / (source.stem + ".svg")).getroot()
            if not svg.tag.endswith("svg") or not svg.get("viewBox"):
                raise ValueError(f"Invalid SVG: {source.name}")
            if any(element.tag.endswith("foreignObject") for element in svg.iter()):
                raise ValueError(f"HTML labels reduce SVG portability: {source.name}")
        embedded = set()
        pattern = r"!\[[^\]]*\]\(diagrams/assets/([^/)]+)\.svg\)\s+<details>[\s\S]*?```mermaid\n(.*?)\n```"
        for document in DIAGRAMS.parent.glob("*.md"):
            for name, code in re.findall(pattern, document.read_text(encoding="utf-8"), re.S):
                if code.strip() != (DIAGRAMS / (name + ".mmd")).read_text(encoding="utf-8").strip():
                    raise ValueError(f"Embedded Mermaid differs from source: {document.name}: {name}")
                embedded.add(name)
        if embedded != {source.stem for source in sources}:
            raise ValueError("Embedded Mermaid diagram inventory differs from source files")
        print(f"PASS: {len(sources)} SVG assets, source hashes, embedded sources and renderer config")
        return
    if not args.cli or not shutil.which("node"):
        parser.error("Rendering requires Node.js and --cli")
    cli = Path(args.cli).resolve()
    version = json.loads((cli.parent.parent / "package.json").read_text(encoding="utf-8"))["version"]
    with tempfile.TemporaryDirectory(prefix="darkpost-diagrams-") as temporary:
        browser_config = Path(temporary) / "browser.json"
        browser = {"headless": True}
        if args.browser:
            browser["executablePath"] = str(Path(args.browser).resolve())
        browser_config.write_text(json.dumps(browser), encoding="utf-8")

        def render(source):
            output = DIAGRAMS / "assets" / (source.stem + ".svg")
            result = subprocess.run(
                ["node", str(cli), "-i", str(source), "-o", str(output), "-c", str(config), "-p", str(browser_config), "-b", "white", "--size", "1600", "--no-font-embed"],
                capture_output=True, text=True, encoding="utf-8", timeout=60,
            )
            if result.returncode:
                raise RuntimeError(f"{source.name}: {result.stderr or result.stdout}")
            # Give Markdown viewers a real intrinsic size instead of stretching narrow graphs.
            ElementTree.register_namespace("", "http://www.w3.org/2000/svg")
            tree = ElementTree.parse(output)
            svg = tree.getroot()
            _, _, width, height = map(float, svg.get("viewBox").split())
            svg.set("width", str(round(width, 2)))
            svg.set("height", str(round(height, 2)))
            svg.set("style", "max-width:100%;height:auto;background-color:#FFFFFF")
            tree.write(output, encoding="utf-8", xml_declaration=True)
            print(f"Rendered {source.stem}")

        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(render, sources))
    manifest = {"renderer": f"@mermaid-js/mermaid-cli@{version}", "config_hash": digest(config), "sources": {source.name: digest(source) for source in sources}}
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
