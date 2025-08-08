#!/usr/bin/env python3
"""NAME
    PARMLOOKUP - Looks up missing force field parameters for an ONIOM
    calculation.

SYNOPSIS
    python parmlookup.py [ -d? (?:0~3) ] [ -g Gaussian_ONIOM_log_file ] [ -h ] [ -q ]
    [ -o parmfilename ]

DESCRIPTION
    This program looks up missing AMBER force field parameters for ONIOM
    calculations based on a given Gaussian output and AMBER parameters
    files. It goes through the AMBER force field parameter file for amino
    acids first, then the GAFF (General AMBER Force Field).

OPTIONS
    Command line option specifications are processed from left to right and
    may be specified more than once. If conflicting options are specified,
    later specifications override earlier ones.

    -d? (?:0~3)     Turn on debug printing. The printing level can be
                    controlled by a given number. The larger the number, the
                    more information will be printed when the program is
                    running.

    -g Gaussian_ONIOM_log_file
                    Gaussian log file. The missing parameter messages should
                    be located at the end of this file. Other information
                    obtained from this file includes all the atoms and their
                    types.

    -h
    --help          Print full PARMLOOKUP documentation via perldoc. Cannot
                    be used with other options.

    -q              Run in quiet mode and do not print progress messages.

    -o parmfilename Output file containing missing parameters. Default is
                    NewParm.txt.

EXAMPLES
    python parmlookup.py
        Called with no parameters at all, PARMLOOKUP will display usage
        information. If -h or --help is passed, then the full PARMLOOKUP
        documentation is displayed via perldoc.

    python parmlookup.py -g foo.log -o fooparm.txt
        PARMLOOKUP reads foo.log, then looks up missing parameters in the
        AMBER Force Field files and saves hem to fooparm.txt.

NOTES
    If PARMLOOKUP cannot find a parameter in the AMBER force field files, a
    zero value is displayed. A user can estimate values for parameters that
    cannot be found by looking up corresponding parameters for atoms with
    similar atom types.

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

def usage():
    print("\nPARMLOOKUP: Look up missing parameters for ONIOM calculation.\n")
    print("Usage: parmlookup [options] \n")
    print("\t-d? \t\tDebug print (?:0~3) \n")
    print("\t-g log file \tGaussian ONIOM output file.\n")
    print("\t-h\t\tPrint full documentation\n")
    print("\t-q\t\tQuiet mode\n")
    print("\t-o parmfilename\tOutput file contains found parameters. Default is NewParm.txt\n")
    print("\n")
    exit()

def help_doc():
    print(__doc__)
    exit()

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("-d", nargs='?', const=1, type=int, default=0, help="Debug level")
    parser.add_argument("-g", type=str, help="Gaussian ONIOM log file")
    parser.add_argument("-h", action="store_true", help="Show help message")
    parser.add_argument("-q", action="store_true", help="Quiet mode")
    parser.add_argument("-o", type=str, default="NewParm.txt", help="Output parameter filename")

    args = parser.parse_args()

    if args.h:
        help_doc()

    if not args.g or len(sys.argv) == 1:
        usage()

    debug = args.d
    if args.q:
        debug = -1

    if debug >= 0:
        print(f"\nPARMLOOKUP: Look up missing parameters for ONIOM calculation.\n\n")

    goutfile = args.g
    outparmfile = args.o

    is_gout = False
    try:
        with open(goutfile, 'r') as f:
            for line in f:
                if "Entering Gaussian System" in line:
                    is_gout = True
                    break
    except IOError as e:
        print(f"Could not read {goutfile}\n{e}")
        exit(1)

    if not is_gout:
        print(f"Given file {goutfile} is NOT gaussian output file.\n Please check.\n")
        exit(1)

    if debug >= 0:
        print(f"Opening {goutfile} for process\n")

    oniom_file = GoutOniom()
    oniom_file.DEBUG = debug
    oniom_file.PARMLOOKUP = 1
    oniom_file.FILENAME = goutfile

    oniom_file.analyze(goutfile)
    oniom_file.lookup_parms()
    oniom_file.parm_reduction()
    oniom_file.output_parm(outparmfile)

    if debug >= 0:
        print(f"\nSuccessfully wrote {outparmfile} file.\n")
        print("\nPARMLOOKUP ends.\n\n")

if __name__ == "__main__":
    main()
