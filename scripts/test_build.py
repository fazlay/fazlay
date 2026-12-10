# Checks the generated assets without touching the network: valid XML, sane size, and a README
# that only points at files that exist. Run it after editing cards.py.
import os, sys, xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
KB_LIMIT = 150


def main():
    errors = []
    names = sorted(f for f in os.listdir(ASSETS) if f.endswith(".svg"))
    if not names:
        errors.append("assets/ is empty - run scripts/build.py first")
    for f in names:
        path = os.path.join(ASSETS, f)
        data = open(path, encoding="utf8").read()
        try:
            root = ET.fromstring(data)
        except ET.ParseError as e:
            errors.append(f"{f}: not valid XML ({e})")
            continue
        if root.get("viewBox") is None:
            errors.append(f"{f}: missing viewBox")
        if "data:font/woff2;base64" not in data:
            errors.append(f"{f}: no embedded font")
        kb = len(data.encode()) / 1024
        if kb > KB_LIMIT:
            errors.append(f"{f}: {kb:.0f} KB, over the {KB_LIMIT} KB budget")

    readme = open(os.path.join(ROOT, "README.md"), encoding="utf8").read()
    import re
    for src in set(re.findall(r'srcset="(assets/[^"]+)"', readme)) | set(re.findall(r'src="(assets/[^"]+)"', readme)):
        if not os.path.exists(os.path.join(ROOT, src)):
            errors.append(f"README references missing {src}")

    if errors:
        print("\n".join(errors))
        return 1
    print(f"ok: {len(names)} assets, all valid, all under {KB_LIMIT} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
