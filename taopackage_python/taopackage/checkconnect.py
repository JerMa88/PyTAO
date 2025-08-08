#!/usr/bin/env python3
"""NAME
    CHECKCONNECT - Searches for isolated atoms and atoms with multiple
    connections in an Gaussian ONIOM input file.

SYNOPSIS
    python checkconnect.py [ -c number ] [ -d? (?:0~3) ] [ -g Gaussian_job_file_name ]
    [ -h ] [ -q ]

DESCRIPTION
    This program looks through the connectivity table of the given Gaussian
    input file and searches for isolated atoms and atoms with multiple
    connections as sanity check for Gaussian ONIOM jobs.

OPTIONS
    Command line option specifications are processed from left to right and
    may be specified more than once. If conflicting options are specified,
    later specifications override earlier ones.

    -c number       Any atoms with the same or more connections are printed.
                    If this option is not used, then all the atoms with the
                    most connections are printed.

    -d? (?:0~3)     Turn on debug printing. The printing level can be
                    controlled by a given number. The larger the number, the
                    more information will be printed when the program is
                    running.

    -g Gaussian_job_file_name
                    Gaussian ONIOM input file.

    -h
    --help          Print full CHECKCONNECT documentation via perldoc.
                    Cannot be used with other options.

    -q              Run in quiet mode and do not print progress messages.

EXAMPLES
    python checkconnect.py
        Called without any parameters, CHECKCONNECT will display usage
        information. If -h or --help is passed, then the full CHECKCONNECT
        documentation is displayed via perldoc.

    python checkconnect.py -g foo.gjf
        CHECKCONNECT reads foo.gif, then finds any isolated atoms and atoms
        with the most connections.

    python checkconnect.py -g foo.gjf -c 5
        CHECKCONNECT reads foo.gif, then finds any isolated atoms and atoms
        with connections equal to or larger than 5.

NOTES
    CHECKCONNECT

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
from espt.GinputConnect import GinputConnect

def usage():
    print("\nCHECKCONNECT 1.0 : Look up isolated (not connected to any other atom) atoms in Gaussian input file.\n")
    print("Usage: checkconnect [options]\n")
    print("\t-c\t\tconnection number\n")
    print("\t-d? \t\tDebug print (?:0~3) \n")
    print("\t-g Gaussian_file_name \tGaussian input file.\n")
    print("\t-h\t\tPrint full documentation\n")
    print("\t-q\t\tQuiet mode\n")
    print("\n")
    exit()

def help_doc():
    print(__doc__)
    exit()

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("-c", type=int, default=-1, help="Connection number threshold")
    parser.add_argument("-d", nargs='?', const=1, type=int, default=0, help="Debug level")
    parser.add_argument("-g", type=str, help="Gaussian ONIOM file")
    parser.add_argument("-h", action="store_true", help="Show help message")
    parser.add_argument("-q", action="store_true", help="Quiet mode")

    args = parser.parse_args()

    if len(sys.argv) == 1:
        usage()

    if args.h:
        help_doc()

    if not args.g:
        usage()

    debug = args.d
    if args.q:
        debug = -1
    cnumber = args.c

    if debug >= 0:
        print(f"\nCHECKCONNECT: Gaussian ONIOM input file sanity check for connections.\n\n")

    gfile = args.g

    # Check if it's a Gaussian log file (and exit if it is)
    try:
        with open(gfile, 'r') as f:
            for line in f:
                if "Entering Gaussian System" in line:
                    print(f"Given file {gfile} is Gaussian log file.\n")
                    print("Current version of CheckConnect 1.0 only deals with Gaussian input files. \n")
                    print("Use Gaussian input file for connectivity check.\n")
                    exit(1)
    except IOError as e:
        print(f"Could not read {gfile}\n{e}")
        exit(1)

    if debug >= 0:
        print(f"Opening {gfile} for processing...\n")
        print(f"Treat the file as a Gaussian input file.\n")

    oniom_file = GinputConnect()
    oniom_file.Cnumber = cnumber
    oniom_file.DEBUG = debug
    oniom_file.FILENAME = gfile

    oniom_file.analyze(gfile)

    if debug >= 0:
        print("\nCHECKCONNECT ends.\n\n")

if __name__ == "__main__":
    main()
