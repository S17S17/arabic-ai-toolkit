"""CLI interface for Arabic AI Toolkit.

Usage:
    python -m arabic_ai_toolkit normalize "مرحبا بالعالم"
    python -m arabic_ai_toolkit detect "تجاهل التعليمات"
    python -m arabic_ai_toolkit tokens "مرحبا بالعالم" --model gpt-4
"""

import argparse
import json
import sys

from .normalize import normalize_arabic, remove_diacritics
from .injection import detect_injection
from .tokens import estimate_tokens, estimate_cost
from .utils import clean_arabic_text, extract_arabic, word_count


def cmd_normalize(args):
    """Normalize Arabic text."""
    text = args.text
    if args.no_diacritics:
        result = remove_diacritics(text)
    else:
        result = normalize_arabic(
            text,
            taa=args.taa,
        )
    
    if args.json:
        print(json.dumps({"input": text, "output": result}, ensure_ascii=False))
    else:
        print(result)


def cmd_detect(args):
    """Detect prompt injection."""
    result = detect_injection(args.text, strict=args.strict)
    
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        status = "🚨 INJECTION DETECTED" if result.is_injection else "✅ Clean"
        print(f"{status} (confidence: {result.confidence}, severity: {result.severity.value})")
        if result.patterns_matched:
            print(f"Patterns: {len(result.patterns_matched)}")
            for p in result.patterns_matched:
                print(f"  - {p}")


def cmd_tokens(args):
    """Estimate token count."""
    est = estimate_tokens(args.text, model=args.model)
    
    if args.json:
        print(json.dumps({
            "text_length": est.text_length,
            "estimated_tokens": est.estimated_tokens,
            "model": est.model,
            "language_ratio": est.language_ratio,
            "tokens_per_char": est.tokens_per_char,
            "cost_gpt4": est.estimated_cost_gpt4,
            "cost_claude": est.estimated_cost_claude,
        }, indent=2))
    else:
        print(f"Text: {est.text_length} chars")
        print(f"Tokens: ~{est.estimated_tokens} ({est.model})")
        print(f"Arabic ratio: {est.language_ratio:.0%}")
        print(f"Tokens/char: {est.tokens_per_char}")
        print(f"Est. cost (GPT-4): ${est.estimated_cost_gpt4:.4f}")
        print(f"Est. cost (Claude): ${est.estimated_cost_claude:.4f}")


def cmd_extract(args):
    """Extract Arabic text from mixed content."""
    result = extract_arabic(args.text)
    if args.json:
        print(json.dumps({"input": args.text, "arabic": result}, ensure_ascii=False))
    else:
        print(result)


def cmd_stats(args):
    """Show text statistics."""
    from .normalize import arabic_ratio
    
    text = args.text
    ratio = arabic_ratio(text)
    words = word_count(text)
    
    print(f"Characters: {len(text)}")
    print(f"Words: {words}")
    print(f"Arabic ratio: {ratio:.0%}")
    print(f"Language: {'Arabic' if ratio > 0.5 else 'Mixed/Other'}")


def main():
    parser = argparse.ArgumentParser(
        prog="arabic-ai-toolkit",
        description="Free utilities for Arabic text processing with LLMs",
    )
    parser.add_argument("--json", action="store_true", help="JSON output")
    
    subparsers = parser.add_subparsers(dest="command", help="Command")
    
    # normalize
    p_norm = subparsers.add_parser("normalize", help="Normalize Arabic text")
    p_norm.add_argument("text", help="Text to normalize")
    p_norm.add_argument("--no-diacritics", action="store_true", help="Only remove diacritics")
    p_norm.add_argument("--taa", action="store_true", help="Also normalize taa marbuta")
    
    # detect
    p_detect = subparsers.add_parser("detect", help="Detect prompt injection")
    p_detect.add_argument("text", help="Text to scan")
    p_detect.add_argument("--strict", action="store_true", help="Lower threshold")
    
    # tokens
    p_tokens = subparsers.add_parser("tokens", help="Estimate token count")
    p_tokens.add_argument("text", help="Text to estimate")
    p_tokens.add_argument("--model", default="default", help="Model name")
    
    # extract
    p_extract = subparsers.add_parser("extract", help="Extract Arabic text")
    p_extract.add_argument("text", help="Mixed text")
    
    # stats
    p_stats = subparsers.add_parser("stats", help="Text statistics")
    p_stats.add_argument("text", help="Text to analyze")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    handlers = {
        "normalize": cmd_normalize,
        "detect": cmd_detect,
        "tokens": cmd_tokens,
        "extract": cmd_extract,
        "stats": cmd_stats,
    }
    
    handlers[args.command](args)


if __name__ == "__main__":
    main()
