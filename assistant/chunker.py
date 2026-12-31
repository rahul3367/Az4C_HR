"""Splits the handbook into one chunk per numbered section."""
import re
from dataclasses import dataclass

HEADING = re.compile(r"^### (\d+\.\d+|[A-Z]\.\d+) (.+)$")
# CHAPTER = re.compile(r"^## (\d+)\. (.+)$")

@dataclass
class Section:
    number: str
    title: str
    chapter: str
    text: str

    @property
    def status(self) -> str:
        """Appendix A holds old rules, kept only for reference."""
        return "superseded" if self.number.startswith("A.") else "current"

    @property
    def label(self) -> str:
        return f"{self.number} {self.title}"


def split_sections(handbook: str) -> list[Section]:
    """One Section per '###' heading, appendices included."""
    sections, chapter, current = [], "", None
    for line in handbook.splitlines():
        match = HEADING.match(line)
        if match:
            current = Section(match[1], match[2], chapter, "")
            sections.append(current)
        elif line.startswith("#"):
            chapter, current = line.lstrip("# "), None
            # intro = CHAPTER.match(line)
            # if intro:
            #     current = Section(intro[1], intro[2], chapter, "")
            #     sections.append(current)
        elif current:
            current.text += line + "\n"
    return sections


def short_forms(sections: list[Section]) -> dict[str, str]:
    """Reads Appendix B lines such as '- EL: earned leave (4.2).' into {'EL': 'earned leave'}."""
    found = {}
    for section in sections:
        if section.number.startswith("B."):
            found.update(re.findall(r"^- ([A-Z&]{2,}): ([^,(.]+?)\s*[,(.]", section.text, re.MULTILINE))
    return found