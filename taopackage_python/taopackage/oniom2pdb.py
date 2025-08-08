#!/usr/bin/env python3
"""NAME
    ONIOM2PDB - Generates a PDB file from a Gaussian ONIOM file (input or
    output file)

SYNOPSIS
    python oniom2pdb.py [ -d? (?:0~3) ] [ -e ] [ -ed number ] [ -g Gaussian_file_name
    ] [ -h ] [ -n step_number ] [ -o output_PDB_file_name ] [ -p value ]
    [-pdb PDB_file_name ] [ -q ] [ -w ]

DESCRIPTION
    This program generates a PDB file from a Gaussian input or log file.

OPTIONS
    Command line option specifications are processed from left to right and
    may be specified more than once. If conflicting options are specified,
    later specifications override earlier ones.

    -d? (?:0~3)     Turn on debug printing. The printing level can be
                    controlled by a given number. The larger the number, the
                    more information will be printed when the program is
                    running.

    -e              When used, the partial charge of each atom in the ONIOM
                    file will be appended to the end of each line in the
                    output PDB file

    -ed number      Defines the number of decimal places used for the
                    partial charges in the output PDB file. Default is 2.

    -g Gaussian_file_name
                    Gaussian file. Can be either an input file or log file.

    -h
    --help          Print full ONIOM2PDB documentation via perldoc. Cannot
                    be used with other options.

    -n step_number  Step number. When a given log file is from an
                    optimization job, the user can choose which step along
                    the optimization path is used to generate the new PDB
                    file.

    -o output_PDB_file_name
                    Output PDB file. Default name is Gaussian_file_name.pdb.
                    For example, if X.log is Gaussian_file_name, the default
                    output PDB file name is X.log.pdb.

    -p value        Write value as the occupancy for each atom in the output
                    PDB file. If this flag is not set, the occupancy from
                    template PDB file (if there is any) will be kept.

    -pdb PDB_file_name
                    Template PDB file. This file will be used as a template
                    to generate the new PDB file with the coordinates from
                    the given Gaussian job file.

    -q              Run in quiet mode and do not print progress messages.

    -w              If set, all the non-coordinate lines (not beginning with
                    ATOM or HETATM) will be kept in the output pdb file.
                    Otherwise, the ouput pdb file will contain coordinate
                    lines only.

EXAMPLES
    python oniom2pdb.py
        Called without any parameters, ONIOM2PDB will display usage
        information. If -h or --help is passed, then the full ONIOM2PDB
        documentation is displayed via perldoc.

    python oniom2pdb.py -w -g foo.gjf -pdb T.pdb -o foo.pdb
        ONIOM2PDB reads foo.gjf, then creates a PDB file named foo.pdb using
        T.pdb as a template. The -w flag tells ONIOM2PDB to keep all
        non-coordinate lines from the template PDB when writing the new PDB
        file.

    python oniom2pdb.py -w -g foo.gjf -pdb T.pdb -o foo.pdb -e -ed 3
        ONIOM2PDB reads foo.gjf, then creates a PDB file named foo.pdb using
        T.pdb as template. The -w flag tells ONIOM2PDB to keep all
        non-coordinate lines from the template PDB when writing the new PDB
        file. Flag -e tells ONIOM2PDB to write out the partial charge in the
        B factor position. Each partial charge has three decimal places (-ed
        3). Since the -p flag is not used, occupancy values from the
        template PDB will be kept. If occupancy values are not available
        from the template PDB, a value of 1.00 will be used.

NOTES
    ONIOM2PDB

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
import sys
import re
from espt.ONIOMtoPDB import ONIOMtoPDB

def usage():
    print("\nONIOM2PDB: Gaussian ONIOM file -> PDB\n")
    print("Usage: oniom2pdb [options] \n")
    print("\t-d? \t\t\tDebug print (?:0~3) \n")
    print("\t-e\t\t\tOutput charges\n")
    print("\t-ed number\t\tCharge decimal places\n")
    print("\t-g File Name\t\tGaussian ONIOM file name\n")
    print("\t-h\t\t\tprint full documentation\n")
    print("\t-n Step Number \t\tStructure number when opt log file provided\n")
    print("\t-o Output File Name\tOutput file name\n")
    print("\t-p value\t\tOutput given value as occupancy\n")
    print("\t-pdb File Name\t\tTemplate PDB file name\n")
    print("\t-q\t\t\tQuiet mode\n")
    print("\t-w\t\t\tAll non coordinate lines from template PDB will be conserved.\n")
    print("\n")
    exit()

def help_doc():
    print(__doc__)
    exit()

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("-d", nargs='?', const=1, type=int, default=0, help="Debug level")
    parser.add_argument("-e", action="store_true", help="Output charges")
    parser.add_argument("-ed", type=int, default=2, help="Charge decimal places")
    parser.add_argument("-g", type=str, help="Gaussian ONIOM file")
    parser.add_argument("-h", action="store_true", help="Show help message")
    parser.add_argument("-n", type=int, default=0, help="Step number")
    parser.add_argument("-o", type=str, help="Output PDB file name")
    parser.add_argument("-p", type=float, help="Output given value as occupancy")
    parser.add_argument("-pdb", type=str, help="Template PDB file name")
    parser.add_argument("-q", action="store_true", help="Quiet mode")
    parser.add_argument("-w", action="store_true", help="Keep all non-coordinate lines")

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

    output_pdb = args.o
    if not output_pdb:
        output_pdb = args.g + ".pdb"
        if debug >= 0:
            print(f"No output PDB file name obtained, use {output_pdb}.\n")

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

    is_jobfile = 1 - is_logfile

    is_pdb = 0
    try:
        with open(args.pdb, 'r') as f:
            for line in f:
                if re.match(r"^ATOM\s+\d+" , line) or re.match(r"^HETATM\s+\d+", line):
                    is_pdb = 1
                    break
    except IOError as e:
        print(f"Could not read {args.pdb}\n{e}")
        exit(1)

    if is_pdb == 0:
        print(f"Template file {args.pdb} is NOT a PDB file. Please double check.\n")
        exit(1)

    if debug >= 0:
        print(f"\nGenerate PDB file {output_pdb} using {args.pdb} as template and cooridnate from {args.g}.\n")

    oniom_to_pdb = ONIOMtoPDB()
    oniom_to_pdb.DEBUG = debug
    oniom_to_pdb.G_FILE_NAME = args.g
    oniom_to_pdb.PDB_FILE_NAME = args.pdb
    oniom_to_pdb.STEP_NUMBER = args.n
    oniom_to_pdb.OUTPUT_FILE_NAME = output_pdb
    oniom_to_pdb.IS_LOG_FILE = is_logfile
    oniom_to_pdb.IS_JOB_FILE = is_jobfile
    oniom_to_pdb.WHOLE_PDB_FILE = 1 if args.w else 0
    oniom_to_pdb.OutputCharge = 1 if args.e else 0
    oniom_to_pdb.ChargeDec = args.ed

    if args.p is not None:
        oniom_to_pdb.OutputOccupancy = 1
        oniom_to_pdb.Occupancy = args.p
    elif args.e:
        oniom_to_pdb.OutputOccupancy = 2 # Indicates that occupancy should be 1.00 if not in PDB
        oniom_to_pdb.Occupancy = 1.00

    oniom_to_pdb.analyze()
    oniom_to_pdb.write_output_pdb()

    if debug >= 0:
        print(f"\nSuccessfully wrote PDB file {output_pdb}.\n")
        print("\nONIOM2PDB ends.\n\n")

if __name__ == "__main__":
    main()
