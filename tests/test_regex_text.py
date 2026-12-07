import re

from regex import CUSTOM_PATTERN_RULES

text = "CONTRACT K-52006 INDUSTRIAL CHEMICALS; ACCT TXN R46018; ops01@example.test"


def extract_custom_patterns(text):
    custom_entities = []
    for rule in CUSTOM_PATTERN_RULES:
        entity_name = rule["entity"]
        pattern = rule["regex"]
        priority = rule.get("priority", "HIGH")
        validator = rule.get("validator")
        context_keywords = rule.get("context_keywords")

        for match in re.finditer(pattern, text, rule.get("flags", re.I)):
            val = match.group()
            start, end = match.start(), match.end()

            if validator and not validator(val):
                continue

            if context_keywords:
                window_start = max(0, start - 30)
                window_end = min(len(text), end + 30)
                window_text = text[window_start:window_end].lower()
                if not any(kw.lower() in window_text for kw in context_keywords):
                    continue

            custom_entities.append(
                {"entity": entity_name, "word": val, "start": start, "end": end, "priority": priority}
            )
    return custom_entities


def spans_overlap(span1, span2):
    return max(span1["start"], span2["start"]) < min(span1["end"], span2["end"])


def resolve_span_conflicts(custom_preds):
    candidates = []
    for p in custom_preds:
        cand = dict(p)
        rank_map = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}
        cand["priority_rank"] = rank_map.get(cand.get("priority", "HIGH"), 3)
        candidates.append(cand)

    candidates.sort(key=lambda x: (x["priority_rank"], x["end"] - x["start"], x.get("score", 1.0)), reverse=True)

    accepted = []
    for cand in candidates:
        if not any(spans_overlap(cand, acc) for acc in accepted):
            accepted.append(cand)

    accepted.sort(key=lambda x: x["start"])
    return accepted


preds = extract_custom_patterns(text)
resolved = resolve_span_conflicts(preds)

print("RESULTS:")
for p in resolved:
    print(f"Entity: {p['entity']} | Word: {p['word']} | Span: {p['start']}-{p['end']}")
