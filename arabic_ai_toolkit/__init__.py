"""Arabic AI Toolkit — Free utilities for Arabic text processing with LLMs.

Built by RESISTENZA (HADDAD Cell). Open source.
GitHub: https://github.com/ResistenzaAI/arabic-ai-toolkit
"""

__version__ = "0.1.0"

from .normalize import (
    normalize_arabic,
    remove_diacritics,
    normalize_alef,
    normalize_taa,
    is_arabic,
    arabic_ratio,
)

from .injection import (
    detect_injection,
    InjectionResult,
)

from .tokens import (
    estimate_tokens,
    estimate_cost,
)

from .utils import (
    clean_arabic_text,
    extract_arabic,
    word_count,
    has_arabic,
)

__all__ = [
    # Normalize
    "normalize_arabic",
    "remove_diacritics",
    "normalize_alef",
    "normalize_taa",
    "is_arabic",
    "arabic_ratio",
    # Injection
    "detect_injection",
    "InjectionResult",
    # Tokens
    "estimate_tokens",
    "estimate_cost",
    # Utils
    "clean_arabic_text",
    "extract_arabic",
    "word_count",
    "has_arabic",
]
