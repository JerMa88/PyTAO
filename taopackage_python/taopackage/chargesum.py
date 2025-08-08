#!/usr/bin/env python3
"""NAME
    CHARGESUM - Provides a summary of the partial charge information for an
    ONIOM output or input file.

SYNOPSIS
    python chargesum.py [ -d? (?:0~3) ] [ -g Gaussian_ONIOM_file ] [ -h ] [ -q ] [ -r
    ]

DESCRIPTION
    This program provides a summary of the partial charge information for an
    ONIOM output or input file.

OPTIONS
    Command line option specifications are processed from left to right and
    may be specified more than once. If conflicting options are specified,
    later specifications override earlier ones.

    -d? (?:0~3)     Turn on debug printing. The printing level can be
                    controlled by a given number. The larger the number, the
                    more information will be printed when program is
                    running.

    -g Gaussian_ONIOM_file
                    Gaussian ONIOM file, either input or output file.

    -h
    --help          Print full CHARGESUM documentation via perldoc. Cannot
                    be used with other options.

    -q              Run in quiet mode and do not print progress messages.

    -r              When used, all raw values from the Gaussian file are
                    displayed. By default, energies are displayed with up to
                    six decimal places. Dipole moments are displayed with up
                    to four decimal places. Partial charges are displayed
                    with up to six decimal places.

EXAMPLES
    python chargesum.py
        Called without any parameters, CHARGESUM will display usage
        information. If -h or --help is passed, then the full CHARGESUM
        documentation is displayed via perldoc.

    python chargesum.py -g foo.gjf
        CHARGESUM reads foo.gif, then sums the total partial charges of each
        layer of the ONIOM calculation.

NOTES
    CHARGESUM can treat both two-layer and three-layer ONIOM calculations.
    Please interpret results based on the setup of your system.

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
from espt.GoutOniom import GoutOniom
from espt.GinputOniom import GinputOniom

def usage():
    print("""
CHARGESUM: Provides a summary of the partial charge information for an ONIOM output or input file.

Usage: chargesum [options] 
	-d?		Debug print (?:0~3) 
	-g Gaussian_ONIOM_file 	Gaussian ONIOM input or output file.
	-h			Print full documentation
	-q			Quiet mode
	-r			Display raw data. (Keep as many decimal places as available)

""")
    exit()

def help_doc():
    print(__doc__)
    exit()

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("-d", nargs='?', const=1, type=int, default=0, help="Debug level")
    parser.add_argument("-g", type=str, help="Gaussian ONIOM file")
    parser.add_argument("-h", action="store_true", help="Show help message")
    parser.add_argument("-q", action="store_true", help="Quiet mode")
    parser.add_argument("-r", action="store_true", help="Raw data display")

    args = parser.parse_args()

    if args.h:
        help_doc()

    if not args.g or len(sys.argv) == 1:
        usage()

    debug = args.d
    if args.q:
        debug = -1
    raw = 1 if args.r else 0

    if debug >= 0:
        print(f"\nCHARGESUM: Provides a summary of the partial charge information for an ONIOM output or input file.\n")

    gfile = args.g

    is_gout = False
    try:
        with open(gfile, 'r') as f:
            if debug >=0: print(f"Opening {gfile} for process")
            for line in f:
                if "Entering Gaussian System" in line:
                    is_gout = True
                    break
    except IOError as e:
        print(f"Could not read {gfile}\n{e}")
        exit(1)

    if is_gout:
        if debug >= 0:
            print(f"Given file {gfile} is Gaussian log file.\n")
        oniom_file = GoutOniom()
    else:
        if debug >= 0:
            print(f"Given file {gfile} is not Gaussian log file.\nTreat it as Gaussian input file.\n")
        oniom_file = GinputOniom()

    oniom_file.RAW = raw
    oniom_file.DEBUG = debug
    oniom_file.FILENAME = gfile

    oniom_file.analyze(gfile)
    oniom_file.write_charges()
    oniom_file.dipole_moment()

    if debug >= 0:
        print("\nCHARGESUM ends.\n\n")

if __name__ == "__main__":
    main()
