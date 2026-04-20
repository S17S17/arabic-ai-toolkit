"""Tests for token estimation."""

import pytest
from arabic_ai_toolkit.tokens import estimate_tokens, estimate_cost


class TestEstimateTokens:
    def test_arabic_text(self):
        text = "مرحبا بالعالم كيف حالك اليوم"
        est = estimate_tokens(text)
        assert est.estimated_tokens > 0
        assert est.text_length == len(text)
    
    def test_english_text(self):
        text = "hello world how are you today"
        est = estimate_tokens(text)
        assert est.estimated_tokens > 0
    
    def test_arabic_uses_more_tokens(self):
        # Same semantic content should use more tokens in Arabic
        arabic = "مرحبا بالعالم"
        english = "hello world"
        
        ar_est = estimate_tokens(arabic)
        en_est = estimate_tokens(english)
        
        # Arabic text with similar char count uses more tokens
        # (due to token density)
        assert ar_est.language_ratio > en_est.language_ratio
    
    def test_different_models(self):
        text = "مرحبا بالعالم"
        gpt4 = estimate_tokens(text, model="gpt-4")
        claude = estimate_tokens(text, model="claude-3-opus")
        
        assert gpt4.estimated_tokens > 0
        assert claude.estimated_tokens > 0
        # Different models → different token counts
        assert gpt4.model == "gpt-4"
        assert claude.model == "claude-3-opus"
    
    def test_empty(self):
        est = estimate_tokens("")
        assert est.estimated_tokens == 0
    
    def test_language_ratio(self):
        arabic_text = "مرحبا بالعالم"
        est = estimate_tokens(arabic_text)
        assert est.language_ratio > 0.8


class TestEstimateCost:
    def test_gpt4_cost(self):
        text = "مرحبا بالعالم" * 100  # Longer text
        cost = estimate_cost(text, model="gpt-4-turbo")
        assert cost > 0
    
    def test_output_cost_higher(self):
        text = "مرحبا بالعالم" * 100
        input_cost = estimate_cost(text, model="gpt-4-turbo", is_output=False)
        output_cost = estimate_cost(text, model="gpt-4-turbo", is_output=True)
        assert output_cost > input_cost
