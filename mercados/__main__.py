"""Ejecutar con python -m mercados [--refresh]."""
import argparse
import csv

import yaml

from .pipeline import run


def main():
    parser = argparse.ArgumentParser(description="Genera el panel de selección de mercados.")
    parser.add_argument("--refresh", action="store_true", help="Descargar de las API oficiales")
    parser.add_argument("--allow-partial", action="store_true",
                        help="Aceptar consultas fallidas y publicar sus valores como no consta")
    args = parser.parse_args()
    if args.allow_partial and not args.refresh:
        parser.error("--allow-partial requiere --refresh")
    try:
        run(**vars(args))
    except (ValueError, KeyError, TypeError, OSError, csv.Error, yaml.YAMLError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
