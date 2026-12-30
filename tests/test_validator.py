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


def test_validate_generated_chunk_rejects_model_commentary():
    result = validate_generated_chunk(
        "Here is the rewritten text: The paragraph is clearer now.",
        "The paragraph was unclear.",
    )

    assert result["valid"] is False
    assert "model_commentary" in result["issues"]


def test_validate_final_output_checks_expected_chunk_count():
    result = validate_final_output(
        ["First rewritten paragraph."],
        original_text="First paragraph. Second paragraph.",
        expected_chunks=2,
    )

    assert result["valid"] is False
    assert "missing_chunks" in result["issues"]
