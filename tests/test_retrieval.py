import pytest

from app.chunking import Chunk
from app.retrieval import Retriever


def _chunks():
    return [
        Chunk(id=0, text="Retrieval-Augmented Generation combines a retriever with a language model.", page=1, source="a.pdf"),
        Chunk(id=1, text="Chunking splits a long document into smaller overlapping pieces.", page=2, source="a.pdf"),
        Chunk(id=2, text="The capital of France is Paris, a city famous for the Eiffel Tower.", page=2, source="a.pdf"),
    ]


def test_top_result_matches_the_question_topic():
    r = Retriever(_chunks())
    results = r.search("What is Retrieval-Augmented Generation?", top_k=3)
    assert results[0].chunk.id == 0
    assert results[0].score > 0.3


def test_different_question_ranks_a_different_chunk_first():
    r = Retriever(_chunks())
    results = r.search("How does chunking split a document?", top_k=3)
    assert results[0].chunk.id == 1


def test_scores_are_between_zero_and_one_and_descending():
    r = Retriever(_chunks())
    results = r.search("Paris France capital", top_k=3)
    scores = [x.score for x in results]
    assert scores == sorted(scores, reverse=True)
    assert all(0 < s <= 1.0 for s in scores)


def test_empty_question_raises():
    r = Retriever(_chunks())
    with pytest.raises(ValueError):
        r.search("   ")


def test_empty_chunks_raises():
    with pytest.raises(ValueError):
        Retriever([])


def test_unrelated_words_return_low_or_no_results():
    r = Retriever(_chunks())
    results = r.search("quantum entanglement zebras", top_k=3)
    assert not results or results[0].score < 0.08
