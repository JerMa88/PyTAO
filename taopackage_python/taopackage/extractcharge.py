#!/usr/bin/env python3
"""NAME
    EXTRACTCHARGE - Extracts extracts atomic charges from a Gaussian log
    file and save them to a file in RESP format.

SYNOPSIS
    python extractcharge.py [ -c? (?:1~3) ] [ -d? (?:0~3) ] [ -g filename ] [ -h ] [
    -o filename ] [ -q ]

DESCRIPTION
    This program is an extraction tool for Gaussian output files. Its main
    purpose is to extract the charges of specified atoms from a Gaussian log
    file.

OPTIONS
    Command line option specifications are processed from left to right and
    may be specified more than once. If conflicting options are specified,
    later specifications override earlier ones.

    -c? (?:1~3)     Type of charges that will be extracted from the given
                    Gaussian log file. Currently available charge types: 1
                    for Mulliken charges, 2 for atomic polar tensor (APT)
                    charges, 3 for natural population analysis (NPA)
                    charges. Default is Mulliken charges.

    -d? (?:0~3)     Turn on debug printing. The printing level can be
                    controlled by a given number. The larger the number, the
                    more information will be printed when program is
                    running.

    -g filename     Guassian log file from which the charges will be
                    extracted.

    -h
    --help          Print usage information. Cannot be used with other
                    options.

    -o filename     Output file which will contain extracted charges in the
                    following format:

                      0.494560 -0.595262  0.442097  0.071576  0.220557 -0.114917 -0.521308  0.235333
                      0.084777 -0.048257

                    Default file name is Chargefile.dat

    -q              Run in quiet mode and do not print progress messages.

EXAMPLES
    python extractcharge.py
        Called with no parameters at all, EXTRACTCHARGE will display usage
        information. If -h or --help is passed, then the full EXTRACTCHARGE
        documentation is displayed via perldoc.

    python extractcharge.py -c3 -g foo.log -o foo.qout
        EXTRACTCHARGE extracts NPA charges from foo.log file and writes them
        to foo.qout.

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
from espt.EXTRACTCHARGE import EXTRACTCHARGE

def usage():
    print("\nEXTRACTCHARGE 1.0 : Atomic charges extraction tool for Gaussian log files.\n")
    print("Usage: extractcharge [options] \n")
    print("\t-c? \t\tType of charges to extract (?:1~3). Default is 1.\n")
    print("\t\t\t\tCharge type: 1:Mulliken; 2:APT; 3:NPA\n")
    print("\t-d? \t\t\tDebug print (?:0~3)\n")
    print("\t-g Filename\tESS output file name\n")
    print("\t-h \t\tPrint usage information\n")
    print("\t-o Filename\tOutput file for extracted charges. Default is Chargefile.dat\n")
    print("\t-q \t\tQuiet mode for less running info.\n\n")
    exit()

def help_doc():
    print(__doc__)
    exit()

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("-c", type=int, default=1, help="Charge type (1:Mulliken, 2:APT, 3:NPA)")
    parser.add_argument("-d", nargs='?', const=1, type=int, default=0, help="Debug level")
    parser.add_argument("-g", type=str, help="Gaussian log file")
    parser.add_argument("-h", action="store_true", help="Show help message")
    parser.add_argument("-o", type=str, default="Chargefile.dat", help="Output filename")
    parser.add_argument("-q", action="store_true", help="Quiet mode")

    args = parser.parse_args()

    if len(sys.argv) ==1:
        usage()

    if args.h:
        help_doc()

    if not args.g:
        print("WARNING: there is no GAUSSIAN log file provided. No action can be taken without log file.\n")
        exit(1)

    if args.g == args.o:
        print(f"WARNING: you accidentally assigned Gaussian log file {args.g} as charge output file.\n Program stopped.\n")
        exit(1)

    debug = args.d
    if args.q:
        debug = -1

    if debug >= 0:
        print(f"\nEXTRACTCHARGE: Atomic charges extraction tool for Gaussian log files.\n\n")

    calc = EXTRACTCHARGE()
    calc.DEBUG = debug
    calc.CHARGETYPE = args.c
    calc.OUTPUTFILE = args.o
    calc.GAUSSFILE = args.g

    is_complete = 0
    try:
        with open(args.g, 'r') as f:
            for line in f:
                if "Normal termination" in line:
                    is_complete = 1
                    break
    except IOError as e:
        print(f"Could not read {args.g}\n{e}")
        exit(1)

    calc.ISNORMAL = is_complete

    if is_complete == 0 and debug >= 0:
        print("WARNING: Given Gaussian log file does not end normally. This program will keep running to extract\n")
        print("WARNING: requested charges. But please be cautious about these charges.\n\n")

    calc.analyze(args.g)

    if debug >= 0:
        print("\nEXTRACTCHARGE ends.\n\n")

if __name__ == "__main__":
    main()
