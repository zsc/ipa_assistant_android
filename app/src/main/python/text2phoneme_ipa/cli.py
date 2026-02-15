import argparse
import sys
import json
from .config import Config
from . import Text2PhonemeIPA
from .zh import polyphone_table

def main():
    parser = argparse.ArgumentParser(description="text2phoneme-ipa (t2p) CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # phonemize
    phonemize_parser = subparsers.add_parser("phonemize", help="Convert text to IPA")
    phonemize_parser.add_argument("text", nargs="?", help="Input text directly")
    phonemize_parser.add_argument("-i", "--input", help="Input file (default: stdin)")
    phonemize_parser.add_argument("--json", action="store_true", help="Output JSON")
    phonemize_parser.add_argument("--keep-punct", action="store_true", help="Keep punctuation")
    phonemize_parser.add_argument("--zh-engine", choices=["lexicon", "pypinyin"], default="lexicon")
    phonemize_parser.add_argument("--zh-tone-sandhi", choices=["on", "off"], default="on")
    phonemize_parser.add_argument("--zh-ipa-style", choices=["sample", "raw"], default="sample")
    phonemize_parser.add_argument("--zh-neutral-tone", default="", help="Neutral tone marker (default: empty)")
    phonemize_parser.add_argument("--en-oov", choices=["keep", "g2p_en", "drop"], default="keep")
    phonemize_parser.add_argument("--en-secondary-stress", choices=["keep", "drop"], default="drop")

    # build-lexicon
    build_parser = subparsers.add_parser("build-lexicon", help="Download and build resources")

    # inspect-polyphone
    inspect_parser = subparsers.add_parser("inspect-polyphone", help="Inspect polyphone data")
    inspect_parser.add_argument("char", help="Chinese character to inspect")

    args = parser.parse_args()

    if args.command == "phonemize":
        input_text = ""
        if args.text:
            input_text = args.text
        elif args.input:
            with open(args.input, 'r', encoding='utf-8') as f:
                input_text = f.read()
        else:
            if not sys.stdin.isatty():
                input_text = sys.stdin.read()
            else:
                phonemize_parser.print_help()
                return

        cfg = Config()
        cfg.zh_engine = args.zh_engine
        cfg.zh_tone_sandhi = (args.zh_tone_sandhi == "on")
        cfg.zh_ipa_style = args.zh_ipa_style
        cfg.zh_neutral_tone = args.zh_neutral_tone
        cfg.en_oov = args.en_oov
        cfg.en_secondary_stress = args.en_secondary_stress
        cfg.keep_punct = args.keep_punct

        t2p = Text2PhonemeIPA(cfg)
        result = t2p.phonemize(input_text.strip())
        
        if args.json:
            print(json.dumps({"plain": result}, ensure_ascii=False))
        else:
            print(result)
        
    elif args.command == "build-lexicon":
        cfg = Config()
        print("Building lexicon...")
        polyphone_table.build_polyphone_table(cfg.PHRASE_DICT_PATH, cfg.POLYPHONE_TSV_PATH)
        
    elif args.command == "inspect-polyphone":
        cfg = Config()
        rows = polyphone_table.inspect_polyphone(args.char, cfg.POLYPHONE_TSV_PATH)
        if not rows:
            print(f"No polyphone data found for '{args.char}'. (Either not polyphonic or data missing)")
        else:
            print(f"Polyphone data for '{args.char}':")
            for row in rows:
                print(f"  Reading: {row['reading']} (Examples: {row['examples']})")
        
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
