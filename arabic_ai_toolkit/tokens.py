"""Arabic token estimation utilities.

Provides approximate token counts for Arabic text across different LLM providers.
Arabic text typically uses more tokens than English due to tokenizer training bias
toward English and code.

Token ratios (approximate, based on empirical testing):
- GPT-4/ChatGPT: ~2.5-3x English token count for Arabic
- Claude: ~2-2.5x English token count
- Llama/Mistral: ~2.5-3x English token count
- Gemini: ~2-2.5x English token count
"""

from dataclasses import dataclass
from typing import Optional

from .normalize import arabic_ratio


@dataclass
class TokenEstimate:
    """Token estimation result."""
    
    text_length: int
    estimated_tokens: int
    model: str
    language_ratio: float  # 0.0 = all English, 1.0 = all Arabic
    tokens_per_char: float
    
    @property
    def estimated_cost_gpt4(self) -> float:
        """Estimated cost in USD for GPT-4 Turbo ($0.01/1K input tokens)."""
        return (self.estimated_tokens / 1000) * 0.01
    
    @property
    def estimated_cost_claude(self) -> float:
        """Estimated cost in USD for Claude 3 Opus ($0.015/1K input tokens)."""
        return (self.estimated_tokens / 1000) * 0.015


# Token multiplier by model family
# Arabic is more token-expensive than English
_MODEL_MULTIPLIERS = {
    "gpt-4": 2.8,
    "gpt-4-turbo": 2.7,
    "gpt-4o": 2.5,
    "gpt-3.5": 3.0,
    "claude-3-opus": 2.3,
    "claude-3-sonnet": 2.3,
    "claude-3-haiku": 2.3,
    "llama-3": 2.8,
    "llama-2": 3.0,
    "mistral": 2.7,
    "gemini": 2.2,
    "gemini-pro": 2.2,
    "gemini-1.5": 2.1,
    "default": 2.5,
}

# Approximate cost per 1K tokens (input) in USD
_MODEL_COSTS = {
    "gpt-4-turbo": 0.01,
    "gpt-4o": 0.005,
    "gpt-3.5": 0.0005,
    "claude-3-opus": 0.015,
    "claude-3-sonnet": 0.003,
    "claude-3-haiku": 0.00025,
    "gemini-1.5-pro": 0.0035,
    "gemini-1.5-flash": 0.000075,
}


def estimate_tokens(text: str, model: str = "default") -> TokenEstimate:
    """Estimate token count for Arabic text.
    
    Accounts for the fact that Arabic text uses more tokens than English
    due to tokenizer training data bias.
    
    Args:
        text: Input text
        model: Model name (e.g., "gpt-4", "claude-3-opus", "llama-3")
        
    Returns:
        TokenEstimate with detailed breakdown
        
    Examples:
        >>> est = estimate_tokens("مرحبا بالعالم", "gpt-4")
        >>> est.estimated_tokens > 0
        True
    """
    text_len = len(text)
    ratio = arabic_ratio(text)
    
    # Base estimate: ~4 chars per token for English
    base_tokens = text_len / 4
    
    # Get model multiplier
    multiplier = _MODEL_MULTIPLIERS.get(model.lower(), _MODEL_MULTIPLIERS["default"])
    
    # Blend multiplier based on Arabic ratio
    # English text uses ~1x, Arabic uses ~multiplier
    effective_multiplier = 1.0 + (multiplier - 1.0) * ratio
    
    estimated = int(base_tokens * effective_multiplier)
    
    return TokenEstimate(
        text_length=text_len,
        estimated_tokens=estimated,
        model=model,
        language_ratio=round(ratio, 2),
        tokens_per_char=round(estimated / max(text_len, 1), 3),
    )


def estimate_cost(
    text: str,
    model: str = "gpt-4-turbo",
    is_output: bool = False,
) -> float:
    """Estimate API cost for processing text.
    
    Args:
        text: Input text
        model: Model name
        is_output: If True, use output pricing (typically 2-3x input)
        
    Returns:
        Estimated cost in USD
    """
    est = estimate_tokens(text, model)
    cost_per_1k = _MODEL_COSTS.get(model.lower(), 0.01)
    
    if is_output:
        cost_per_1k *= 3  # Output is typically 3x input cost
    
    return (est.estimated_tokens / 1000) * cost_per_1k
