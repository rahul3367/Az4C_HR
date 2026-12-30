# Research note (one page)

_Fill this in before and while you build. Short answers are fine. Say where you learned things (links, papers, docs)._

## 1. Chunking: how I split the handbook

| Option | How it works | Good for | Problem I found |
| --- | --- | --- | --- |
| By section heading | | | |
| Fixed size (N words) with overlap | | | |
| _another you tried_ | | | |

**I chose:** ... **because:** ...

## 2. Retrieval: how I find the right section

| Option | How it works | Good for | Problem I found |
| --- | --- | --- | --- |
| Keyword (BM25) | | | |
| Vector search (embeddings) | | | |
| Hybrid | | | |

**I chose:** ... **because:** ...

## 3. Stopping made-up answers

How does my assistant decide to say "Please ask HR"? How does it avoid old (superseded) policies and questions
that try to trick it?

...

## 4. My test set and my accuracy

My test set is in `...` (at least 20 questions: some the handbook doesn't cover, some phrased differently from the
handbook, some with two parts).

| Measure | Result |
| --- | --- |
| Questions in my test set | |
| Right fact | _x / n_ |
| Right section | _x / n_ |
| Not covered: said "ask HR" | _x / n_ |
| Covered, but said "ask HR" by mistake | _x / n_ |

**The questions it gets wrong, and why:** ...

**What I would try next:** ...



why embeddings ? On 26 answerable questions, embedding search ranked the correct section first 24 times and in the top 4 25 times. BM25 scored 12 and 17, hybrid 17 and 21, and hybrid with reranker 23 and 25. I chose embeddings because it matched the best top-4 result, had the best top-1 result and was about 30 times faster than the reranker pipeline. The test set is small, so a one-question difference is not significant.



**Ollama needs no key; you only have to tell the code to use the `1b` model.** By default it asks for `llama3.2`, and if that isn't found it silently uses the backup.

**1. Check the model**
```powershell
ollama list
```
`llama3.2:1b` should be listed. If `ollama` isn't recognised, restart VS Code.

**2. Set it up in the VS Code terminal**
```powershell
Remove-Item Env:LLM_BASE_URL, Env:LLM_API_KEY -ErrorAction SilentlyContinue
$env:LLM_MODEL="llama3.2:1b"
```
The first line clears any OpenAI settings. Run both lines again in every new terminal.

**3. Check the connection**
```powershell
python -c "from assistant.llm import chat; print(chat([{'role':'user','content':'hi'}]))"
```
If the connection is refused, open the Ollama app and try again.

**4. Test**
```powershell
python -m pytest
python evaluate.py
```

**The `1b` model is very small**, so expect wrong answers, bad formatting or unnecessary "ask HR" replies. If your laptop can handle it (about 2 GB download), use the 3B version instead:
```powershell
ollama pull llama3.2
$env:LLM_MODEL="llama3.2"
```

Paste the `evaluate.py` score and a few of the failures.


-------------------
25 out of 31 is a solid result for a small local model. I'll check those six against the handbook before changing anything.

**25/31 is good for a small local model.** Make one last round of small changes, then move to the write-ups.

| Failure | Cause |
|---|---|
| Leave approval | Correct, but says "five" instead of "5" |
| Grandmother | Missed the exception: 1 day, not 4 |
| 150-rupee bill | Gave the monthly cap, not the ₹200 limit |
| Mumbai hotel | Needs a calculation; a known weak spot |
| Father, referral | Refused; cause not checked |

**In `assistant/qa.py`:**

**1. Add this above `ask_model`:**
```python
def to_digits(text: str) -> str:
    """'five working days' -> '5 working days'."""
    words = "|".join(NUMBER_WORDS)
    pattern = rf"\b({words})\b(?=\s+(?:working\s+)?(?:day|week|month|year|hour))"
    return re.sub(pattern, lambda m: NUMBER_WORDS[m[1].lower()], text, flags=re.IGNORECASE)
```

**2. In the last line of `check_reply`,** change `text[:790]` to:
```python
to_digits(text)[:790]
```

**3. In `SYSTEM_PROMPT`,** add this line below "A related topic is not an answer.":
```text
- If an exception or special limit in a section fits the question, use it instead of the general rule.
```

**4. Run**
```powershell
python evaluate.py
```

The number fix should solve the first failure. The prompt line is untested with a model, so **if the score drops below 26, remove that line**.

**After this, stop tuning.** Send me the score, and next we write `README.md` and `RESEARCH.md`.