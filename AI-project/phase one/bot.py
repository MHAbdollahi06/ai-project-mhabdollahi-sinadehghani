import json
import random
import re
import unicodedata
from difflib import get_close_matches
from pathlib import Path

with Path(__file__).with_name("rules.json").open(encoding="utf-8") as file:
    rules = json.load(file)

CONTRACTIONS = {
    "i'm": "i am", "im": "i am", "ive": "i have", "i've": "i have",
    "you're": "you are", "youre": "you are", "don't": "do not", "dont": "do not",
    "can't": "cannot", "cant": "cannot", "what's": "what is", "whats": "what is"
}
REFLECTIONS = {
    "i am": "you are", "you are": "i am", "i": "you", "me": "you",
    "my": "your", "mine": "yours", "you": "i", "your": "my", "yours": "mine"
}

def normalize(message):
    message = message.lower().replace("’", "'")
    for short, expanded in CONTRACTIONS.items():
        message = re.sub(r"\b" + re.escape(short) + r"\b", expanded, message)
    message = re.sub(r"\s+", " ", message).strip()
    message = re.sub(r"\blap (tops?)\b", r"lap\1", message)
    return message.rstrip(".!?").strip()

def correct_typos(message):
    def correct(word):
        matches = get_close_matches(word[0], rules["fuzzy_vocabulary"], n=2, cutoff=0.82)
        return matches[0] if len(matches) == 1 else word[0]
    return re.sub(r"\b[a-z]{4,}\b", correct, message)

def reflect(text):
    pattern = r"\b(?:" + "|".join(REFLECTIONS) + r")\b"
    return re.sub(pattern, lambda m: REFLECTIONS[m[0]], text)

def render(template, match, memory):
    fields = dict(memory["facts"])
    fields.update(rules["shop"])
    fields.update(rules["catalog"].get(fields.get("product"), {}))
    fields["catalog"] = ", ".join(f"{p['product_name']} (€{p['price']})"
                                  for p in rules["catalog"].values())
    for entry in reversed(memory["history"]):
        if entry["speaker"] == "user":
            fields["previous"] = entry["message"]
            break
    if match is not None:
        fields.update({str(i): reflect(value or "")
                       for i, value in enumerate(match.groups(), 1)})
    tokens = re.findall(r"\{(\w+)\}", template)
    if any(token not in fields for token in tokens):
        return None
    return re.sub(r"\{(\w+)\}", lambda m: str(fields[m[1]]), template)

def score(rule, memory):
    # Later, small contextual bonuses or penalties can be added here.
    return rule["priority"]

def find_matches(message, memory):
    matches = []
    for rule in rules["rules"]:
        if "when_awaiting" in rule and rule["when_awaiting"] != memory["awaiting"]:
            continue
        match = re.search(rule["pattern"], message)
        if match:
            matches.append((rule, match))
    return matches

def choose(templates, memory, match=None, missing=()):
    rendered = [render(t, match, memory) for t in templates]
    available = [text for text in rendered if text is not None] or list(missing)
    available = [text for text in available if text not in memory["used_responses"]]
    if available:
        response = random.choice(available)
        memory["used_responses"].add(response)
        return response
    return None

def remember(matches, memory):
    # Remember the highest-priority capture for each field in this message.
    seen = set()
    for rule, match in matches:
        field = rule.get("remember")
        if field and field not in seen and match.group(1):
            value = match.group(1).strip()
            if field == "usage":
                if "collect" not in matches[0][0]:
                    continue
                uses = [m[1] for m in re.finditer(rule["pattern"], match.string)
                        if not re.search(r"\b(?:no|not|never|without|no longer) (?:(?:for|want|need|into|to|play|really|any) )*$",
                                         match.string[:m.start()])]
                groups = [g for g in rules["recommendation_groups"] if set(uses).intersection(g["uses"])]
                if len(groups) != 1:  # Ask for the main use instead of guessing.
                    memory["facts"].pop("usage", None)
                    continue
                value = uses[0]
            memory["facts"][field] = int(value.replace(",", "")) if field == "budget" else value
            seen.add(field)
    if memory["awaiting"] in seen:
        memory["awaiting"] = None

def recommend(memory):
    facts = memory["facts"]
    group = next((g for g in rules["recommendation_groups"] if facts["usage"] in g["uses"]), None)
    if group is None:
        return None
    catalog = rules["catalog"]
    suitable = group["products"]
    affordable = [key for key in suitable if catalog[key]["price"] <= facts["budget"]]
    facts["product"] = affordable[0] if affordable else min(suitable, key=lambda key: catalog[key]["price"])
    return rules["recommendation_replies"]["fit" if affordable else "over"]

def select_response(normalized, memory):
    # Treat a short correction as a budget only in a recent shopping context.
    if (memory["awaiting"] == "budget" or "budget" in memory["facts"]) and any(
            r["id"] == memory.get("last_rule") and r.get("collect") for r in rules["rules"]):
        normalized = re.sub(r"^(?:actually,?\s+(?:make (?:that|it)\s+)?|make (?:that|it)\s+)((?:about |around )?€?\s*(?:\d{1,3},\d{3}|\d{1,5})(?:\s*(?:euros?|eur|€))?)$", r"budget \1", normalized)
    # A bare number can correct the immediately preceding accepted budget.
    if memory.get("last_rule") in {"budget_explicit", "budget_context", "budget_currency", "budget_euros"} and "budget" in memory["facts"] and re.fullmatch(r"(?:\d{1,3},\d{3}|\d{1,5})", normalized):
        normalized = "budget " + normalized
    matches = find_matches(normalized, memory)
    if not matches or all(rule["id"] == "unknown_question" for rule, _ in matches):
        matches = find_matches(correct_typos(normalized), memory)
    matches.sort(key=lambda pair: score(pair[0], memory), reverse=True)
    if matches and matches[0][0]["id"] != "negation":
        remember(matches, memory)
    if matches and "pending_spec" in memory:
        pending = memory.pop("pending_spec")
        memory["awaiting"] = None
        if matches[0][0].get("remember") == "product":
            matches.insert(0, (next(r for r in rules["rules"] if r["id"] == pending), None))

    for rule, match in matches:
        missing = next((key for key in rule.get("collect", [])
                        if key not in memory["facts"]), None)
        if rule.get("spec") and "product" not in memory["facts"]:
            missing = "product"
        templates = rules["questions"][missing] if missing else rule["replies"]
        if not missing and "collect" in rule:
            templates = recommend(memory) or templates
        response = choose(templates, memory, match, rule.get("missing_replies", []))
        if response is not None:
            if "collect" in rule or missing == "product":
                memory["awaiting"] = missing
            if missing == "product":
                memory["pending_spec"] = rule["id"]
            if rule["id"] == "budget_dollars":
                memory["awaiting"] = "budget"
            if rule["id"] == "negation":
                memory["awaiting"] = None
            memory["last_rule"] = rule["id"]
            return response

    memory["last_rule"] = "fallback"
    response = choose(rules["fallbacks"], memory)
    return response if response is not None else (choose([rules["exhausted"]], memory) or "")

def strip_emojis(message):
    return "".join(" " if unicodedata.category(c) in {"So", "Sk"} or c in "\ufe0f\u200d" else c
                   for c in message)

def special_response(message, normalized, memory):
    count = memory["repeat_count"]
    if count >= 6:
        return "repetition", ""
    if count >= 3:
        return "repetition", choose(rules["repeat_replies"][str(count)], memory) or ""
    if len(message) > rules["max_input_length"]:
        return "long_input", "TL;DR"
    if not normalized:
        for emojis, replies in rules["emojis"].items():
            if any(emoji in message for emoji in emojis):
                return "emoji", choose(replies, memory) or "?"
        return "empty_or_unclear", "?"
    if re.fullmatch(r"(?:[a-z]*(?:asdf|qwerty|zxcv)[a-z]*|([a-z])\1{4,}|[b-df-hj-np-tv-z]{8,})", normalized):
        return "gibberish", "?"
    expression = re.fullmatch(r"(?:what is )?(-?\d{1,5})\s*([+*/×÷-])\s*(-?\d{1,5})", normalized)
    if expression:
        a, op, b = expression.groups()
        a, b = int(a), int(b)
        if op in "/÷":
            if b == 0:
                return "arithmetic", "cant divide by zero"
            result = str(a // b) if a % b == 0 else f"about {a / b:.6g}"
        else:
            result = str({"+": a+b, "-": a-b, "*": a*b, "×": a*b}[op])
        return "arithmetic", choose([result, "thats " + result, "its " + result], memory) or result
    return None

def reply(message, memory):
    key = normalize(message) if len(message) <= rules["max_input_length"] else message
    normalized = normalize(strip_emojis(message)) if len(message) <= rules["max_input_length"] else ""
    memory.setdefault("used_responses", set())
    memory.setdefault("facts", {})
    history = memory.setdefault("history", [])
    memory.setdefault("awaiting", None)
    memory["turn"] = memory.get("turn", 0) + 1
    memory["repeat_count"] = memory.get("repeat_count", 0) + 1 if key == memory.get("last_message") else 1
    memory["last_message"] = key
    special = special_response(message, normalized, memory)
    if special is not None:
        memory["last_rule"], response = special
    else:
        response = select_response(normalized, memory)
    history.extend([{"speaker": "user", "message": message},
                    {"speaker": "bot", "message": response}])
    del history[:-20]
    return response
