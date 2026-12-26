#!/usr/bin/env python
#-*- coding: utf-8 -*-

""" Re-dumps tsv

dump_listaiban.py  (c)2022, 2026  Henrique Moreira
"""

# pylint: disable=missing-function-docstring

import sys
import csv
import unicodedata
import openpyxl

DEF_ENCODING = "ISO-8859-1"
DEF_INPUT = "bptables/tables-pt/agencias.tsv"
DEF_OUTPUT = "sources/listaiban.tsv"


def main():
    """ Main script """
    code = main_run(sys.stdout, sys.stderr, sys.argv[1:])
    if code is None:
        print(f"""Usage:

{__file__} [options] tsv-input

Use dot ('.') or {DEF_INPUT}

Options:
	-v	Verbose
""")
    sys.exit(code if code else 0)


def main_run(out, err, args):
    assert out
    verbose = 0
    if not args:
        return None
    param = args
    if param[0] == "-v":
        verbose += 1
        del param[0]
    if not param:
        return None
    if len(param) > 1:
        return None
    in_file = param[0]
    in_file = DEF_INPUT if in_file == "." else in_file
    if verbose > 0:
        print(f"Reading {in_file}")
    debug = verbose >= 1
    msg, cont = read_listaiban(in_file, debug=debug)
    if msg:
        print("Uops:", msg)
        print(msg, file=err)
        return 1
    output_texts(DEF_OUTPUT, cont)
    return 0


def output_texts(outname, cont:list):
    """ Output content to TSV file (text) output.
    """
    #enc = "utf-8"
    enc = DEF_ENCODING
    with open(outname, "w", encoding=enc) as fdout:
        for line in cont:
            s_line = "\t".join(line) + "\n"
            try:
                fdout.write(s_line)
            except UnicodeEncodeError:
                print("Unable to write:", simple_ascii(line))
    return True


def read_listaiban(in_file, debug: int=0) -> tuple:
    """ Reads Libre xlsx file and returns message error.
    """
    with open(in_file, "r", encoding="utf-8", newline="") as file:
        reader = csv.reader(file, delimiter="\t")
        rows = list(reader)
    dct = {}
    for idx, item in enumerate(rows, 1):
        simple = simple_ascii(item)
        if debug > 0:
            print("Debug:", idx, simple)
        id1, id2, name_a, name_b = item
        if not id1.isdigit():
            if idx == 1:
                continue
            return f"Invalido: {simple}", None
        key = id2 + "." + id1
        if key in dct:
            return f"Duplicate: {key}, {[simple]}, had already: {dct[key]}", None
        dct[key] = simple
    lista = [
        (
            "IBAN Bank Identifier",
            "Bank Identifier",
            "Finance Agent Name",
            "Kind of Agent",
        )
    ] + [
        v for k, v in sorted(dct.items())
    ]
    return "", lista


def simple_ascii(astr, default="-"):
    """Returns string without accents."""
    if astr is None:
        return default
    if isinstance(astr, (tuple, list)):
        return [
            simple_ascii(elem, default) for elem in astr
        ]
    assert isinstance(astr, str), "simple_ascii()"
    normalized = unicodedata.normalize("NFD", astr)
    new = "".join(
        c for c in normalized if unicodedata.category(c) != "Mn"
    )
    return safe_string(new)


def safe_string(astr):
    if not isinstance(astr, str):
        return str(astr)
    # Replace En-Dash (U2013)
    #	https://www.fileformat.info/info/unicode/char/2013/index.htm
    return astr.replace("\u2013", "-")


# Main script
if __name__ == "__main__":
    main()
