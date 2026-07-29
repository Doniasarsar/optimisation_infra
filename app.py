"""Point d'entrée CLI du pipeline d'optimisation d'infrastructure."""

import argparse
import json

from graph import build_graph


def main() -> None:
    parser = argparse.ArgumentParser(description="Pipeline d'analyse d'infrastructure technique (5 nœuds)")
    parser.add_argument("--input", default="data/rapport.json", help="Fichier de logs JSON en entrée")
    parser.add_argument("--output", default="output.json", help="Fichier JSON de sortie")
    args = parser.parse_args()

    pipeline = build_graph()
    final_state = pipeline.invoke({"log_path": args.input, "output_path": args.output})

    print(json.dumps(final_state["report"], indent=2, ensure_ascii=False))

    if final_state.get("errors"):
        print("\nAvertissements:")
        for err in final_state["errors"]:
            print(f"  - {err}")


if __name__ == "__main__":
    main()
