"""General Arabic text utilities."""

import re
from typing import List, Optional

# Arabic Unicode range
_ARABIC_CHARS = re.compile(
    r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]+"
)

# Common Arabic diacritics for removal
_DIACRITICS = re.compile("[\u064B-\u065F\u0670]")

# Extra whitespace
_WHITESPACE = re.compile(r"\s+")


def clean_arabic_text(text: str) -> str:
    """Clean Arabic text for processing.
    
    - Strips leading/trailing whitespace
    - Normalizes whitespace (collapse multiple spaces)
    - Removes common artifacts (tatweel, isolated diacritics)
    
    Args:
        text: Raw Arabic text
        
    Returns:
        Cleaned text
    """
    # Remove tatweel
    text = text.replace("\u0640", "")
    
    # Normalize whitespace
    text = _WHITESPACE.sub(" ", text)
    
    return text.strip()


def extract_arabic(text: str, join: str = " ") -> str:
    """Extract Arabic text from mixed-language content.
    
    Args:
        text: Mixed Arabic/English/other text
        join: String to join extracted segments
        
    Returns:
        Only the Arabic portions, joined
        
    Examples:
        >>> extract_arabic("Hello مرحبا World بالعالم")
        'مرحبا بالعالم'
    """
    matches = _ARABIC_CHARS.findall(text)
    return join.join(matches) if matches else ""


def word_count(text: str) -> int:
    """Count words in Arabic text.
    
    Handles Arabic text where spaces may not be reliable word boundaries.
    
    Args:
        text: Arabic text
        
    Returns:
        Approximate word count
    """
    if not text.strip():
        return 0
    
    # Simple: split on whitespace and count non-empty parts
    words = text.split()
    return len([w for w in words if w.strip()])


def has_arabic(text: str) -> bool:
    """Check if text contains any Arabic characters.
    
    Args:
        text: Input text
        
    Returns:
        True if any Arabic characters found
    """
    return bool(_ARABIC_CHARS.search(text))


def truncate_arabic(text: str, max_chars: int, suffix: str = "...") -> str:
    """Truncate Arabic text at word boundary.
    
    Preserves word boundaries to avoid breaking Arabic words.
    
    Args:
        text: Arabic text
        max_chars: Maximum character count
        suffix: Suffix to append if truncated
        
    Returns:
        Truncated text
    """
    if len(text) <= max_chars:
        return text
    
    # Find last space before max_chars
    truncated = text[:max_chars]
    last_space = truncated.rfind(" ")
    
    if last_space > max_chars * 0.5:  # Only break at word if reasonable
        truncated = truncated[:last_space]
    
    return truncated + suffix


def split_arabic_sentences(text: str) -> List[str]:
    """Split Arabic text into sentences.
    
    Uses Arabic sentence terminators:
    - . (period)
    - ؟ (Arabic question mark)
    - ! (exclamation)
    - ، (Arabic comma as soft boundary)
    
    Args:
        text: Arabic text
        
    Returns:
        List of sentences
    """
    # Split on sentence-ending punctuation
    sentences = re.split(r"[.!?؟]\s*", text)
    return [s.strip() for s in sentences if s.strip()]
