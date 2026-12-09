"""Fail when a Markdown link or image points to a file that does not exist."""

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
SKIP = ("http://", "https://", "mailto:", "#")


def broken_links(path: pathlib.Path) -> list:
	bad = []
	for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
		for target in LINK.findall(line):
			if target.startswith(SKIP):
				continue
			file_part = target.split("#", 1)[0]
			if file_part and not (path.parent / file_part).resolve().exists():
				bad.append(f"{path.relative_to(ROOT)}:{line_no}: {target}")
	return bad


def main() -> int:
	documents = [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md")), ROOT / "DECISIONS.md"]
	problems = [item for doc in documents if doc.exists() for item in broken_links(doc)]
	for item in problems:
		print(f"Broken link: {item}")
	print(f"Checked {len(documents)} documents, {len(problems)} broken link(s).")
	return 1 if problems else 0


if __name__ == "__main__":
	sys.exit(main())
