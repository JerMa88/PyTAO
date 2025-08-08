#!/usr/bin/env python3
"""NAME
    PDBCRD2ONIOM - Takes the coordinates from a PDB file, and puts them into
    a Gaussian ONIOM file

SYNOPSIS
    python pdbcrd2oniom.py [ -d? (?:0~3) ] [ -g ONIOM_file_name ] [ -h ] [ -o
    output_ONIOM_file_name ] [ -pdb PDB_file_name ] [ -q ]

DESCRIPTION
    This program generates a new Gaussian ONIOM input file from a Gaussian
    ONIOM input file with coordinates from a given PDB file.

OPTIONS
    Command line option specifications are processed from left to right and
    may be specified more than once. If conflicting options are specified,
    later specifications override earlier ones.

    -d? (?:0~3)     Turn on debug printing. The printing level can be
                    controlled by a given number. The larger the number, the
                    more information will be printed when the program is
                    running.

    -g ONIOM_file_name
                    Gaussian ONIOM input file.

    -h
    --help          Print full PDBCRD2ONIOM documentation via perldoc.
                    Cannot be used with other options.

    -o output_ONIOM_file_name
                    Output ONIOM file. Default name will be
                    output_ONIOM_file_name_NEW.gjf.

    -pdb PDB_file_name
                    PDB file. Coordinates from this PDB file will be used to
                    generate a new ONIOM input file using the given Gaussian
                    ONIOM input file as a template.

    -q              Run in quiet mode and do not print progress messages.

EXAMPLES
    python pdbcrd2oniom.py
        Called without any parameters, PDBCRD2ONIOM will display usage
        information. If -h or --help is passed then the full PDBCRD2ONIOM
        documentation is displayed via perldoc.

    python pdbcrd2oniom.py -g foo.gjf -pdb new.pdb -o foo_New.gjf
        PDBCRD2ONIOM reads a Gaussian ONIOM input file foo.gjf, then creates
        a new Gaussian ONIOM input file named foo_New.gjf using the
        coordinates from the PDB file new.pdb.

NOTES
    PDBCRD2ONIOM is very different from PDB2ONIOM. PDB2ONIOM creates a new
    ONIOM input file using a PDB file. PDBCRD2ONIOM needs a PDB file and an
    existing Gaussian ONIOM input file as a template. These two files should
    have exactly the same number and types of atoms and in the exact same
    order. PDBCRD2ONIOM then takes ONLY coordinates from the given PDB file
    and replaces ONLY the coordinates in the given Gaussian ONIOM input
    file, nothing else.

    The reason for developing this tool is that some users may find it
    easier to manipulate biomolecule structures when using PDB files. Using
    both PDBCRD2ONIOM and ONIOM2PDB, users can easily create a PDB file with
    an optimized geometry from a Gaussian ONIOM file using ONIOM2PDB, make
    some changes to the structure in the PDB file using their favorite tools
    (to create transition state or product, etc), and create a new ONIOM
    input file with modified coordinates using PDBCRD2ONIOM.

    Please keep in mind that a PDB file only keeps 3 decimal places for the
    coordinate value. This is less than in a Gaussian ONIOM job file (6
    decmial places).

VERSION
    2.0.0

AUTHOR
    Zerui "Jerry" Ma, <jerryma@smu.edu>

COPYRIGHT
    Copyright (c) 2009~2010 by Peng Tao

"""
__all__ = []
__author__ = "Zerui Ma <jerryma@smu.edu>"
__date__ = "07-31-2025"
__version__ = "2.0.0"

__credits__ = """
Peng Tao, for the TAO package and tasking me to translate the package from PERL into Python.
Larry Wall, for the first postmodern computer language.
Guido van Rossum, for an excellent programming language.
"""


import argparse
import os
import sys
import re
from espt.PDBCRD2ONIOM import PDBCRD2ONIOM

def usage():
    print("\nPDBCRD2ONIOM: PDB Coordinates --> Gaussian ONIOM file\n")
    print("Usage: pdbcrd2oniom [options] \n")
    print("\t-d? \t\t\tDebug print (?:0~3) \n")
    print("\t-g File Name\t\tGaussian ONIOM file name\n")
    print("\t-h\t\t\tprint full documentation\n")
    print("\t-o Output File Name\tNew ONIOM input file name\n")
    print("\t-pdb File Name\t\tPDB file name\n")
    print("\t-q\t\t\tQuiet mode\n")
    print("\n")
    exit()

def help_doc():
    print(__doc__)
    exit()

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("-d", nargs='?', const=1, type=int, default=0, help="Debug level")
    parser.add_argument("-g", type=str, help="Gaussian ONIOM file name")
    parser.add_argument("-h", action="store_true", help="Show help message")
    parser.add_argument("-o", type=str, help="Output ONIOM file name")
    parser.add_argument("-pdb", type=str, help="PDB file name")
    parser.add_argument("-q", action="store_true", help="Quiet mode")

    args = parser.parse_args()

    if len(sys.argv) == 1:
        usage()

    if args.h:
        help_doc()

    if not args.g:
        print("Gaussian job is missing.\n")
        exit(1)

    if not args.pdb:
        print("Template PDB file is missing.\n")
        exit(1)

    debug = args.d
    if args.q:
        debug = -1

    if debug >= 0:
        print(f"\nPDBCRD2ONIOM: PDB Coordinates --> Gaussian ONIOM file\n\n")

    output_file = args.o
    if not output_file:
        base, ext = os.path.splitext(args.g)
        output_file = base + "_NEW.gjf"
        if debug >= 0:
            print(f"No output ONIOM file name obtained, use {output_file}.\n")

    is_logfile = 0
    try:
        with open(args.g, 'r') as f:
            for line in f:
                if "Entering Gaussian System" in line:
                    is_logfile = 1
                    break
    except IOError as e:
        print(f"Could not read {args.g}\n{e}")
        exit(1)

    if is_logfile == 1:
        print("\nInput file {args.g} is Gaussian Log file.\n")
        print("\nCurrently, we cannot use ONIOM log file to create ONIOM input file.\n")
        exit(1)

    is_pdb = 0
    try:
        with open(args.pdb, 'r') as f:
            for line in f:
                if re.match(r"^ATOM\s+\d+", line) or re.match(r"^HETATM\s+\d+", line):
                    is_pdb = 1
                    break
    except IOError as e:
        print(f"Could not read {args.pdb}\n{e}")
        exit(1)

    if is_pdb == 0:
        print(f"\nGiven PDB file {args.pdb} is NOT a PDB file. Please double check.\n")
        exit(1)

    if debug >= 0:
        print(f"\nGenerate ONIOM input file {output_file} using {args.g} as template and cooridnate from {args.pdb}.\n")

    pdbcrd2oniom = PDBCRD2ONIOM()
    pdbcrd2oniom.DEBUG = debug
    pdbcrd2oniom.G_FILE_NAME = args.g
    pdbcrd2oniom.PDB_FILE_NAME = args.pdb
    pdbcrd2oniom.OUTPUT_FILE_NAME = output_file
    pdbcrd2oniom.IS_LOG_FILE = is_logfile
    pdbcrd2oniom.IS_JOB_FILE = 1 - is_logfile

    pdbcrd2oniom.analyze()
    pdbcrd2oniom.write_output()

    if debug >= 0:
        print("\nPDBCRD2ONIOM exits.\n\n")

if __name__ == "__main__":
    main()
