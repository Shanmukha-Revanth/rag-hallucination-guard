"""Offline demo of a conservative output check for an L1 support RAG pipeline."""
import argparse
import re
import unittest

# Fictional approved articles. Each passage contains one policy statement.
KB = {
    "KB-101": "A VPN reset link expires after 15 minutes.",
    "KB-102": "A locked email account unlocks after 30 minutes.",
    "KB-103": "To reset your password, select Forgot password on the sign-in page.",
}

# These drafts simulate LLM responses so the demo is reproducible without an API.
CASES = [
    ("When does a VPN reset link expire?", KB["KB-101"]),
    ("When does a VPN reset link expire?", "A VPN reset link expires after 24 hours."),
    ("When does a VPN reset link expire?", KB["KB-101"] + " You can reuse it twice."),
    ("How long does laptop replacement take?", "Laptop replacement takes two days."),
]

FALLBACK = "I couldn't verify this in the support guide. Please contact L2 support."
STOP = set("a an the to on in your when does how do i after is it for".split())


def terms(text):
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOP


def retrieve(question):
    """Rank by query word coverage. Reject weak or tied top matches."""
    query = terms(question)
    if not query:
        return None
    scores = {key: len(query & terms(body)) / len(query) for key, body in KB.items()}
    best = max(scores, key=scores.get)
    if scores[best] < 0.6 or list(scores.values()).count(scores[best]) > 1:
        return None
    return best


def guard(question, draft):
    source = retrieve(question)
    if source is None:
        return "NO CLEAR SOURCE", FALLBACK
    # Compare the entire draft. Even one extra unsupported sentence blocks it.
    if " ".join(draft.split()) != " ".join(KB[source].split()):
        return "DRAFT BLOCKED", FALLBACK
    # Return approved text and attach the source ourselves.
    return "VERIFIED QUOTE", f"{KB[source]} [{source}]"


class GuardTests(unittest.TestCase):
    def test_approved(self):
        self.assertEqual(guard(*CASES[0])[1], KB["KB-101"] + " [KB-101]")

    def test_invented_duration(self):
        self.assertEqual(guard(*CASES[1]), ("DRAFT BLOCKED", FALLBACK))

    def test_extra_claim(self):
        self.assertEqual(guard(*CASES[2])[1], FALLBACK)

    def test_unknown_topic(self):
        self.assertEqual(guard(*CASES[3]), ("NO CLEAR SOURCE", FALLBACK))

    def test_wrong_article(self):
        self.assertEqual(guard(CASES[0][0], KB["KB-102"])[1], FALLBACK)

    def test_ambiguous(self):
        self.assertIsNone(retrieve("reset"))

    def test_negation(self):
        self.assertEqual(guard(CASES[0][0], "A VPN reset link never expires.")[1], FALLBACK)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        unittest.main(argv=["guard"])
    else:
        for question, draft in CASES:
            status, reply = guard(question, draft)
            print(f"Question: {question}\nSimulated draft: {draft}")
            print(f"Decision: {status}\nUser sees: {reply}\n")
