from app.services.chunker import chunk_text


def test_chunk_text_respects_word_limit_and_order():
    text = (
        "Alpha beta gamma delta. "
        "Epsilon zeta eta theta iota kappa. "
        "Lambda mu nu xi omicron pi rho sigma. "
        "Tau upsilon phi chi psi omega."
    )

    chunks = chunk_text(text, max_words=8, overlap=2)

    assert chunks
    assert all(len(chunk.split()) <= 8 for chunk in chunks)
    assert "alpha" in " ".join(chunks[0].split()[:2]).lower()
    assert "omega" in " ".join(chunks[-1].split()[-2:]).lower()


def test_chunk_text_prefers_paragraph_boundaries():
    text = (
        "Paragraph one has several words in it.\n\n"
        "Paragraph two continues the same idea.\n\n"
        "Paragraph three is short."
    )

    chunks = chunk_text(text, max_words=12, overlap=0)

    assert chunks
    assert all("\n\n" not in chunk or chunk.count("\n\n") <= 1 for chunk in chunks)
    assert any("Paragraph two" in chunk for chunk in chunks)
