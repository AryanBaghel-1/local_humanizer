from app.services.validator import validate_final_output, validate_generated_chunk


def test_validate_generated_chunk_accepts_reasonable_text():
    result = validate_generated_chunk("This is a rewritten chunk with the same meaning.", "This is the original chunk.")
    assert result["valid"] is True
    assert result["issues"] == []


def test_validate_final_output_checks_order_and_content():
    chunks = [
        "First paragraph rewritten.",
        "Second paragraph rewritten.",
        "Third paragraph rewritten.",
    ]

    result = validate_final_output(chunks, original_text="First paragraph. Second paragraph. Third paragraph.")

    assert result["valid"] is True
    assert result["missing_chunks"] == 0
    assert result["truncated"] is False
