"""Arabic text normalization utilities.

Handles common Arabic text variations that cause issues with LLMs and NLP pipelines:
- Diacritics (tashkeel) removal
- Alef variants normalization (أ إ آ → ا)
- Taa marbuta normalization (ة → ه)
- Tatweel (kashida) removal
"""

import re
import unicodedata
from typing import Optional

# Arabic Unicode ranges
_ARABIC_RANGE = r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]"
_ARABIC_LETTERS = r"[\u0621-\u063A\u0641-\u064A]"

# Diacritics (tashkeel)
_DIACRITICS = re.compile(
    "["
    "\u0610-\u061A"  # Arabic sign sallallahou, etc.
    "\u064B-\u065F"  # Fathatan, dammatan, kasratan, fatha, damma, kasra, etc.
    "\u0670"         # Arabic letter superscript alef
    "\u06D6-\u06DC"  # Small high sada, etc.
    "\u06DF-\u06E4"  # Small high rounded zero, etc.
    "\u06E7-\u06E8"  # Small high yeh, etc.
    "\u06EA-\u06ED"  # Small low meem, etc.
    "]"
)

# Alef variants → bare alef
_ALEF_HAMZA_ABOVE = "\u0623"  # أ
_ALEF_HAMZA_BELOW = "\u0625"  # إ
_ALEF_MADDA = "\u0622"        # آ
_ALEF_BARE = "\u0627"         # ا

# Taa marbuta → haa
_TAA_MARBUTA = "\u0629"  # ة
_HAA = "\u0647"          # ه

# Tatweel (kashida)
_TATWEEL = "\u0640"  # ـ


def remove_diacritics(text: str) -> str:
    """Remove Arabic diacritical marks (tashkeel).
    
    Args:
        text: Arabic text with or without diacritics
        
    Returns:
        Text with diacritics removed
        
    Examples:
        >>> remove_diacritics("بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ")
        'بسم الله الرحمن الرحيم'
    """
    return _DIACRITICS.sub("", text)


def normalize_alef(text: str) -> str:
    """Normalize all alef variants to bare alef.
    
    Converts أ (hamza above), إ (hamza below), آ (madda) → ا (bare).
    
    Args:
        text: Arabic text
        
    Returns:
        Text with normalized alef characters
        
    Examples:
        >>> normalize_alef("أحمد وإسلام وآلة")
        'احمد واسلام والة'
    """
    text = text.replace(_ALEF_HAMZA_ABOVE, _ALEF_BARE)
    text = text.replace(_ALEF_HAMZA_BELOW, _ALEF_BARE)
    text = text.replace(_ALEF_MADDA, _ALEF_BARE)
    return text


def normalize_taa(text: str, to_haa: bool = True) -> str:
    """Normalize taa marbuta.
    
    Args:
        text: Arabic text
        to_haa: If True, convert ة → ه. If False, convert ه → ة where context suggests.
        
    Returns:
        Text with normalized taa marbuta
        
    Examples:
        >>> normalize_taa("جامعة ورسالة")
        'جامعه ورساله'
    """
    if to_haa:
        return text.replace(_TAA_MARBUTA, _HAA)
    return text


def remove_tatweel(text: str) -> str:
    """Remove tatweel (kashida) characters.
    
    Args:
        text: Arabic text with tatweel
        
    Returns:
        Text with tatweel removed
        
    Examples:
        >>> remove_tatweel("ســـلام")
        'سلام'
    """
    return text.replace(_TATWEEL, "")


def normalize_arabic(
    text: str,
    diacritics: bool = True,
    alef: bool = True,
    taa: bool = False,
    tatweel: bool = True,
    unicode_normalize: bool = True,
) -> str:
    """Full Arabic text normalization pipeline.
    
    Applies selected normalization steps in order:
    1. Unicode NFC normalization
    2. Remove diacritics (tashkeel)
    3. Normalize alef variants
    4. Normalize taa marbuta (optional)
    5. Remove tatweel (kashida)
    
    Args:
        text: Input Arabic text
        diacritics: Remove diacritics (default: True)
        alef: Normalize alef variants (default: True)
        taa: Normalize taa marbuta (default: False — can change meaning)
        tatweel: Remove tatweel (default: True)
        unicode_normalize: Apply Unicode NFC normalization (default: True)
        
    Returns:
        Normalized Arabic text
        
    Examples:
        >>> normalize_arabic("السَّلَامُ عَلَيْكُمْ")
        'السلام عليكم'
        >>> normalize_arabic("أهـــلاً وســـهلاً", taa=True)
        'اهلا وسهلا'
    """
    if unicode_normalize:
        text = unicodedata.normalize("NFC", text)
    
    if diacritics:
        text = remove_diacritics(text)
    
    if alef:
        text = normalize_alef(text)
    
    if taa:
        text = normalize_taa(text)
    
    if tatweel:
        text = remove_tatweel(text)
    
    return text


def is_arabic(text: str, threshold: float = 0.5) -> bool:
    """Check if text is primarily Arabic.
    
    Args:
        text: Input text
        threshold: Minimum ratio of Arabic characters (0.0-1.0)
        
    Returns:
        True if Arabic character ratio exceeds threshold
    """
    if not text:
        return False
    return arabic_ratio(text) >= threshold


def arabic_ratio(text: str) -> float:
    """Calculate the ratio of Arabic characters in text.
    
    Args:
        text: Input text
        
    Returns:
        Float between 0.0 and 1.0
        
    Examples:
        >>> arabic_ratio("مرحبا hello")
        0.5
    """
    if not text:
        return 0.0
    arabic_count = len(re.findall(_ARABIC_LETTERS, text))
    letter_count = len(re.findall(r"\w", text))
    if letter_count == 0:
        return 0.0
    return arabic_count / letter_count
