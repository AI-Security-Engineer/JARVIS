#!/usr/bin/env python3
"""
Model Family Detector
Determines model family from model name for cross-model QA enforcement.
"""

def detect_model_family(model_name: str) -> tuple[str, str]:
    """
    Detect model family from model name.

    Returns:
        (family, classification_basis)
        family: One of ["OpenAI", "Anthropic", "Google", "xAI", "Meta", "Mistral", "Other", "Unknown"]
        classification_basis: "name_match" | "config_metadata" | "manual_required"
    """
    model_lower = model_name.lower()

    # Anthropic (Claude)
    if "claude" in model_lower:
        return "Anthropic", "name_match"

    # Google (Gemini)
    if "gemini" in model_lower:
        return "Google", "name_match"

    # OpenAI (GPT, o1, o3)
    if any(term in model_lower for term in ["gpt", "o1", "o3", "openai"]):
        return "OpenAI", "name_match"

    # xAI (Grok)
    if "grok" in model_lower:
        return "xAI", "name_match"

    # Meta (Llama)
    if "llama" in model_lower:
        return "Meta", "name_match"

    # Mistral
    if "mistral" in model_lower:
        return "Mistral", "name_match"

    # Unknown - requires manual classification
    return "Unknown", "manual_required"

def select_qa_model(worker_model: str, available_models: list[str]) -> tuple[str | None, str]:
    """
    Select a QA model from available models that is different family than worker model.

    Returns:
        (qa_model, status)
        qa_model: Selected model name or None if no suitable model
        status: "SELECTED" | "NO_DIVERSE_MODEL" | "BLOCKED"
    """
    worker_family, _ = detect_model_family(worker_model)

    # Find models from different families
    diverse_models = []
    for model in available_models:
        model_family, _ = detect_model_family(model)
        if model_family != worker_family and model_family != "Unknown":
            diverse_models.append((model, model_family))

    if not diverse_models:
        return None, "NO_DIVERSE_MODEL"

    # Prefer models known for QA (GPT-4o, Claude Opus, Claude Sonnet)
    qa_preferred = ["gpt-4o", "claude-3-opus", "claude-3-5-sonnet", "claude sonnet"]
    for preferred in qa_preferred:
        for model, family in diverse_models:
            if preferred.lower() in model.lower():
                return model, "SELECTED"

    # Fallback to first diverse model
    return diverse_models[0][0], "SELECTED"

if __name__ == "__main__":
    # Test
    test_models = [
        "Claude Opus",
        "Claude Sonnet 4.5",
        "GPT-4o",
        "GPT-4",
        "Gemini 2.0 Flash",
        "Gemini Pro",
        "o1",
        "o1-preview"
    ]

    print("Model Family Detection Test:")
    for model in test_models:
        family, basis = detect_model_family(model)
        print(f"  {model:20} -> {family:12} ({basis})")

    print("\nQA Model Selection Test:")
    worker = "Claude Sonnet 4.5"
    qa_model, status = select_qa_model(worker, test_models)
    print(f"  Worker: {worker}")
    print(f"  QA Model: {qa_model} ({status})")
