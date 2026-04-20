"""Tests for Arabic text normalization."""

import pytest
from arabic_ai_toolkit.normalize import (
    remove_diacritics,
    normalize_alef,
    normalize_taa,
    normalize_arabic,
    is_arabic,
    arabic_ratio,
)


class TestRemoveDiacritics:
    def test_basic_diacritics(self):
        text = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"
        result = remove_diacritics(text)
        assert result == "بسم الله الرحمن الرحيم"
    
    def test_no_diacritics(self):
        text = "مرحبا بالعالم"
        assert remove_diacritics(text) == text
    
    def test_empty(self):
        assert remove_diacritics("") == ""
    
    def test_mixed_content(self):
        text = "هَذَا test بِالعَرَبِيَّة"
        result = remove_diacritics(text)
        assert "test" in result  # English preserved
        assert "هَ" not in result  # Diacritics removed


class TestNormalizeAlef:
    def test_hamza_above(self):
        assert normalize_alef("أحمد") == "احمد"
    
    def test_hamza_below(self):
        assert normalize_alef("إسلام") == "اسلام"
    
    def test_madda(self):
        assert normalize_alef("آلة") == "الة"
    
    def test_all_variants(self):
        text = "أحمد وإسلام وآلة"
        result = normalize_alef(text)
        assert "أ" not in result
        assert "إ" not in result
        assert "آ" not in result


class TestNormalizeTaa:
    def test_taa_to_haa(self):
        assert normalize_taa("جامعة") == "جامعه"
        assert normalize_taa("رسالة") == "رساله"


class TestNormalizeArabic:
    def test_full_pipeline(self):
        text = "السَّلَامُ عَلَيْكُمْ وَرَحْمَةُ اللَّهِ"
        result = normalize_arabic(text)
        assert "ُ" not in result  # Diacritics removed
        assert "َ" not in result
    
    def test_preserves_english(self):
        text = "مرحبا hello"
        result = normalize_arabic(text)
        assert "hello" in result


class TestIsArabic:
    def test_arabic(self):
        assert is_arabic("مرحبا بالعالم") is True
    
    def test_english(self):
        assert is_arabic("hello world") is False
    
    def test_mixed(self):
        # With default threshold of 0.5
        assert is_arabic("مرحبا hello") is True  # ~50% Arabic
    
    def test_empty(self):
        assert is_arabic("") is False


class TestArabicRatio:
    def test_pure_arabic(self):
        assert arabic_ratio("مرحبا") == 1.0
    
    def test_pure_english(self):
        assert arabic_ratio("hello") == 0.0
    
    def test_empty(self):
        assert arabic_ratio("") == 0.0
