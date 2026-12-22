import json
import math
import re
from collections import Counter
from pathlib import Path


TOKEN_PATTERN = re.compile(r"[^\W_]+", re.UNICODE)
STOPWORDS = {
    "a", "an", "and", "are", "can", "do", "for", "how", "is", "it",
    "of", "the", "to", "what", "when", "which", "who", "with", "why",
}


def tokenize(text):
    return [
        token.lower()
        for token in TOKEN_PATTERN.findall(text)
        if token.lower() not in STOPWORDS
    ]


class CorpusStore:
    def __init__(self, corpus_path=None):
        if corpus_path is None:
            corpus_path = Path(__file__).parent / "data" / "policy-corpus.json"
        self.chunks = json.loads(Path(corpus_path).read_text(encoding="utf-8"))["chunks"]
        self._build_index()

    def _build_index(self):
        self.tokenized = [tokenize(chunk["text"]) for chunk in self.chunks]
        self.document_frequency = Counter()
        for tokens in self.tokenized:
            self.document_frequency.update(set(tokens))
        self.average_length = sum(map(len, self.tokenized)) / max(len(self.tokenized), 1)

    def search(self, question, limit=3):
        query_tokens = tokenize(question)
        results = []
        for index, tokens in enumerate(self.tokenized):
            length_normalization = len(tokens) or 1
            frequencies = Counter(tokens)
            score = 0.0
            for token in query_tokens:
                frequency = frequencies[token]
                if not frequency:
                    continue
                document_frequency = self.document_frequency[token]
                inverse_frequency = math.log(
                    1 + (len(self.tokenized) - document_frequency + 0.5)
                    / (document_frequency + 0.5)
                )
                score += inverse_frequency * (
                    frequency * 2.2
                    / (frequency + 1.2 * (0.25 + 0.75 * length_normalization / self.average_length))
                )
            if score:
                results.append((score, self.chunks[index]))

        results.sort(key=lambda item: item[0], reverse=True)
        return [{"score": round(score, 6), **chunk} for score, chunk in results[:limit]]


class Sahayak:
    def __init__(self, corpus_path=None):
        self.store = CorpusStore(corpus_path)

    def answer(self, question, limit=3):
        matches = self.store.search(question, limit=limit)
        if not matches or matches[0]["score"] < 0.6:
            return {
                "answer": "I could not find enough evidence in the loaded policy documents to answer this reliably.",
                "citations": [],
                "abstained": True,
                "retrieved": matches,
                "mode": "offline-extractive",
            }

        strongest = matches[0]
        sentences = [
            sentence.strip()
            for sentence in re.split(r"(?<=[.!?.])\s+", strongest["text"])
            if sentence.strip()
        ]
        query_tokens = set(tokenize(question))
        selected = max(
            sentences,
            key=lambda sentence: len(query_tokens.intersection(set(tokenize(sentence)))),
            default=strongest["text"],
        )

        citations = [
            {
                "source": match["source"],
                "section": match["section"],
                "page": match["page"],
                "chunk_id": match["chunk_id"],
            }
            for match in matches
        ]
        return {
            "answer": selected,
            "citations": citations,
            "abstained": False,
            "retrieved": matches,
            "mode": "offline-extractive",
        }

    def evaluate(self, questions):
        recall_hits = 0
        answerable = 0
        abstained = 0
        for question in questions:
            result = self.answer(question["question"], limit=3)
            retrieved_ids = {chunk["chunk_id"] for chunk in result["retrieved"]}
            if set(question["expected_chunk_ids"]).intersection(retrieved_ids):
                recall_hits += 1
            answerable += not question["abstain"]
            abstained += result["abstained"]
        total = len(questions)
        return {
            "questions": total,
            "recall_at_3": round(recall_hits / total, 4) if total else 0,
            "abstained_answers": abstained,
            "answerable_questions": answerable,
        }
