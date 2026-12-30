import json

from assistant import answer

with open("my_questions.json", encoding="utf-8") as file:
    questions = json.load(file)

passed = 0
for q in questions:
    result = answer(q["question"])
    text = result["answer"].lower().replace(",", "")
    found = (result["section"] or "").split(" ")[0] or None
    ok = found == q["section"] and all(m in text for m in q["must_include"])
    passed += ok
    if not ok:
        print(f"FAIL {q['question']}\n     got {found}: {result['answer']}")
print(f"{passed}/{len(questions)} passed")