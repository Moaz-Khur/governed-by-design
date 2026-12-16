from rag.retriever import reciprocal_rank_fusion


def test_documents_in_both_lists_rank_first():
    fused = reciprocal_rank_fusion([["a", "b", "c"], ["c", "a", "d"]])
    assert [doc for doc, _ in fused][:2] == ["a", "c"]


def test_weights_shift_ranking():
    fused = reciprocal_rank_fusion([["a"], ["b"]], weights=[0.3, 0.7])
    assert fused[0][0] == "b"
