#!/usr/bin/env python3
"""
Check that the "*" lists are ordered:
- Project sections (languages and Old Projects) are ordered by text length,
  shortest first, with alphabetical tie-breaking.
- All other "*" lists are ordered alphabetically.
Assumptions:
- Each item spans a single line - no two lines or more per item.
- Lists starting with "-" should not be ordered, only "*" lists.
"""
import re


ZPAD = 3

PROJECT_SECTIONS = {
    "angular",
    "assembly",
    "c",
    "csharp",
    "css",
    "erlang",
    "go",
    "html",
    "java",
    "javascript",
    "objective-c",
    "perl",
    "php",
    "python",
    "qwik",
    "react",
    "ruby",
    "rust",
    "shell",
    "swift",
    "typescript",
    "vue",
    "unknown language",
    "old projects",
}


def heading_text(line: str) -> str | None:
    match = re.match(r"^\s*#{2,3}\s+(.*?)\s*$", line)
    if not match:
        return None
    text = re.sub(r"<[^>]+>", "", match.group(1))
    text = text.replace("&nbsp;", " ").strip()
    return text.lower()


# returns just the project name,
# i.e. `* [my project name](https://my.project.url) - my project description`
# will return `my project name` or None if regex didn't match the above example
def extract_project_name(line: str) -> str | None:
    match = re.search(r"^\* \[(.*?)\]", line, flags=re.IGNORECASE)
    return match.group(1) if match else None


def project_text_length(line: str) -> int | None:
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", line)
    match = re.search(r"^\*\s+\[(.*?)\]\([^)]*\)\s*-?\s*(.*)$", text)
    if not match:
        return None
    name, description = match.group(1), match.group(2)
    description = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", description)
    return len(name) + 3 + len(description.strip())


def check_lists_in_file(filename: str) -> None:
    section: str | None = None
    previous_key: tuple | None = None

    with open(filename, encoding="utf-8") as fp:
        for idx, line in enumerate(fp, 1):
            heading = heading_text(line)
            if heading is not None:
                section = heading
                previous_key = None
                continue

            if section in PROJECT_SECTIONS and line.startswith("* ["):
                name = extract_project_name(line)
                length = project_text_length(line)
                if name is None or length is None:
                    previous_key = None
                    continue
                current_key = (length, name.lower())
                if previous_key is not None and not (current_key > previous_key):
                    raise ValueError(
                        f"The text-length order is violated at line {idx} in the "
                        f"file {filename}:\n"
                        f"L{str(idx - 1).zfill(ZPAD)}: {previous_key}\n"
                        f"L{str(idx).zfill(ZPAD)}: {current_key}\n"
                        "Please reorder the project list by text length (shortest "
                        "first, alphabetical for ties) and avoid duplicates."
                    )
                previous_key = current_key
            elif section not in PROJECT_SECTIONS:
                name = extract_project_name(line)
                if name is not None and previous_key is not None and not (
                    name.lower() > previous_key
                ):
                    raise ValueError(
                        f"The alphabetical order is violated at line {idx} in the "
                        f"file {filename}:\n"
                        f"L{str(idx - 1).zfill(ZPAD)}: {previous_key.strip()}\n"
                        f"L{str(idx).zfill(ZPAD)}: {name.strip()}\n"
                        "Please reorder the list alphabetically and avoid duplicates."
                    )
                previous_key = name.lower() if name is not None else None
            else:
                previous_key = None


if __name__ == "__main__":
    import sys

    if len(sys.argv) <= 1:
        raise ValueError("Missing input files(s)")

    for filename in sys.argv[1:]:
        check_lists_in_file(filename)
