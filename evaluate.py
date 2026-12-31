import json
import re

from assistant import answer


def simple(text):
    """'₹1,500' -> '1500', lower case."""
    return re.sub(r"(?<=\d),(?=\d)", "", text.lower().replace("₹", " "))


with open("my_questions.json", encoding="utf-8") as file:
    questions = json.load(file)

passed = fact_ok = section_ok = refused_ok = refused_wrongly = 0
for q in questions:
    result = answer(q["question"])
    text = simple(result["answer"])
    found = (result["section"] or "").split(" ")[0] or None
    fact = all(re.search(rf"\b{re.escape(m)}\b", text) for m in q["must_include"])
    ok = found == q["section"] and fact
    passed += ok
    if q["section"] is None:
        refused_ok += found is None
    else:
        fact_ok += fact
        section_ok += found == q["section"]
        refused_wrongly += found is None
    if not ok:
        print(f"FAIL {q['question']}\n     got {found}: {result['answer']}")

covered = sum(q["section"] is not None for q in questions)
print(f"{passed}/{len(questions)} passed")
print(f"Right fact: {fact_ok}/{covered}")
print(f"Right section: {section_ok}/{covered}")
print(f"Not covered, said ask HR: {refused_ok}/{len(questions) - covered}")
print(f"Covered, refused by mistake: {refused_wrongly}/{covered}")