"""Tests for text utilities."""

import pytest
from arabic_ai_toolkit.utils import (
    clean_arabic_text,
    extract_arabic,
    word_count,
    has_arabic,
    truncate_arabic,
    split_arabic_sentences,
)


class TestCleanArabicText:
    def test_removes_tatweel(self):
        text = "ســـلام"
        assert clean_arabic_text(text) == "سلام"
    
    def test_normalizes_whitespace(self):
        text = "مرحبا   بالعالم"
        assert clean_arabic_text(text) == "مرحبا بالعالم"
    
    def test_strips(self):
        text = "  مرحبا  "
        assert clean_arabic_text(text) == "مرحبا"


class TestExtractArabic:
    def test_mixed_text(self):
        text = "Hello مرحبا World بالعالم"
        result = extract_arabic(text)
        assert result == "مرحبا بالعالم"
    
    def test_only_english(self):
        text = "hello world"
        assert extract_arabic(text) == ""
    
    def test_only_arabic(self):
        text = "مرحبا بالعالم"
        assert extract_arabic(text) == "مرحبا بالعالم"


class TestWordCount:
    def test_arabic_text(self):
        text = "مرحبا بالعالم كيف حالك"
        assert word_count(text) == 4
    
    def test_empty(self):
        assert word_count("") == 0
    
    def test_whitespace_only(self):
        assert word_count("   ") == 0


class TestHasArabic:
    def test_has_arabic(self):
        assert has_arabic("مرحبا") is True
    
    def test_no_arabic(self):
        assert has_arabic("hello") is False
    
    def test_mixed(self):
        assert has_arabic("hello مرحبا") is True


class TestTruncateArabic:
    def test_no_truncation(self):
        text = "مرحبا"
        assert truncate_arabic(text, 10) == text
    
    def test_truncation(self):
        text = "مرحبا بالعالم هذا نص طويل جداً"
        result = truncate_arabic(text, 15)
        assert len(result) <= 15 + 3  # 15 + "..."
        assert result.endswith("...")


class TestSplitSentences:
    def test_period(self):
        text = "مرحبا. كيف حالك. بخير."
        sentences = split_arabic_sentences(text)
        assert len(sentences) == 3
    
    def test_arabic_question(self):
        text = "مرحبا؟ كيف حالك؟"
        sentences = split_arabic_sentences(text)
        assert len(sentences) == 2
