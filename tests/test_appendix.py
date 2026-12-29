"""Appendix A must never be retrieved; Appendix B short forms must be expanded."""
from assistant.chunker import split_sections
from assistant.retriever import Index

HANDBOOK = """## 4. Kinds of leave
### 4.2 Earned leave
You can carry forward 30 days of earned leave.
## Appendix A: Superseded policies
### A.2 Earned leave carry forward 2022 (superseded by 4.2)
You could carry forward 60 days of earned leave.
## Appendix B: Abbreviations
### B.1 Abbreviations
- EL: earned leave (4.2).
"""


def test_old_policy_is_never_retrieved():
    found = Index(split_sections(HANDBOOK)).search("earned leave carry forward")
    assert found[0].number == "4.2"
    assert all(section.status == "current" for section in found)


def test_short_form_is_expanded():
    index = Index(split_sections(HANDBOOK))
    assert index.expand("How much EL do I get?") == "How much EL (earned leave) do I get?"