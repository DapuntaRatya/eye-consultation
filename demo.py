import os
os.environ["TRANSFORMERS_NO_TF"] = "1"

from build.engine import EyeSemanticEngine, pretty_print_result

def main():
    engine = EyeSemanticEngine()

    while True:

        try:
            keluhan = input("\nKeluhan anda: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not keluhan:
            break

        results = engine.search(keluhan)
        pretty_print_result(results)

if __name__ == "__main__":
    main()