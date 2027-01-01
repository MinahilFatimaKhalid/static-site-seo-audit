"""Inspect SEO metadata in a folder of exported HTML pages."""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.titles = []
        self.description = []
        self.canonical = []
        self.noindex = False

    def handle_starttag(self, tag, attrs):
        values = {key: value or "" for key, value in attrs}
        if tag == "title":
            self.in_title = True
            self.titles.append("")
        if tag == "meta" and values.get("name", "").lower() == "description":
            self.description.append(values.get("content", "").strip())
        if tag == "meta" and values.get("name", "").lower() in {"robots", "googlebot"}:
            directives = values.get("content", "").lower().replace(",", " ").split()
            self.noindex |= bool({"noindex", "none"} & set(directives))
        if tag == "link" and "canonical" in values.get("rel", "").lower().split():
            self.canonical.append(values.get("href", "").strip())

    def handle_data(self, data):
        if self.in_title:
            self.titles[-1] += data

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False


def audit(root):
    pages = sorted(root.rglob("*.html"))
    if not pages:
        raise ValueError("No HTML pages found")
    findings, titles = [], {}
    for page in pages:
        name = page.relative_to(root).as_posix()
        metadata = Metadata()
        metadata.feed(page.read_text(encoding="utf-8"))
        metadata.close()
        for field, values in (
            ("title", metadata.titles),
            ("description", metadata.description),
            ("canonical", metadata.canonical),
        ):
            if not any(value.strip() for value in values):
                findings.append({"page": name, "check": "missing_" + field})
            if len(values) > 1:
                findings.append({"page": name, "check": "multiple_" + field})
        if metadata.noindex:
            findings.append({"page": name, "check": "noindex"})
            continue
        if len(metadata.titles) == 1:
            title = " ".join(metadata.titles[0].casefold().split())
            if title:
                titles.setdefault(title, []).append(name)
    for names in titles.values():
        if len(names) > 1:
            findings.append({"pages": names, "check": "duplicate_title"})
    return {"page_count": len(pages), "findings": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--fail-on", action="append", default=[], metavar="CHECK")
    args = parser.parse_args()
    try:
        report = audit(args.directory)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))
    return int(any(row["check"] in args.fail_on for row in report["findings"]))


if __name__ == "__main__":
    raise SystemExit(main())

