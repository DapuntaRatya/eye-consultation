import os
os.environ["TRANSFORMERS_NO_TF"] = "1"

from build.build_model import main as build_main

if __name__ == "__main__":
    build_main()