#!/usr/bin/env python3
"""NAME
    GAUSSIANTABLE - Generates a comparison table for given Gaussian log
    files.

SYNOPSIS
    python gaussiantable.py [ -d? (?:1~3) ] [ -h ] [ -i input_file ] [ -o output_file
    ] [ -q ] [ -r ]

DESCRIPTION
    This program generates thermodynamic data based on the given Gaussian
    output file list.

OPTIONS
    Command line option specifications are processed from left to right and
    may be specified more than once. If conflicting options are specified,
    later specifications override earlier ones.

    -d? (?:0~3)     Turn on debug printing. The printing level can be
                    controlled by a given number. The larger the number, the
                    more information will be printed when the program is
                    running.

    -h
    --help          Print usage information. Cannot be used with other
                    options.

    -i input_file   Input file. If not given, GAUSSIANTABLE will try to read
                    from gtable.in (Default).

    -o output_file  Output file, Default is gtable.out.

    -q              Quiet mode with least output during running.

    -r              When used, all raw values from the Gaussian file are
                    displayed. By default, energies are displayed with up to
                    six decimal places. Dipole moments are displayed with up
                    to four decimal places. Partial charges are displayed
                    with up to six decimal places.

Input File Format
    GAUSSIANTABLE can take one input file in text form. Here are rules for
    the input file: all blank lines are ignored, all lines beginning with #
    are ignored, and spaces before # are overlooked.

    Gaussian log files are organized by blocks.

    The format for each block looks like:

    <Label>Sulfoxide Thiirane 6-31G(d) ME </Label>
 <ONIOM> 
 File1 
 File2
    (full path) 
 File3 (full path) 
 </ONIOM>

    <Label> and </Label> need to be in the same line.

    GAUSSIANTABLE extracts Sulfoxide Thiirane 6-31G(d) ME as the label for
    this block. <ONIOM> tells GAUSSIANTABLE that this is a block of ONIOM
    jobs. </ONIOM> tells GAUSSIANTABLE that the ONIOM block ends here.

    GAUSSIANTABLE extracts ONIOM energies for each job, uses the result from
    File1 as the reference, and outputs absolute energies (in *hartree*) and
    relative energies (in *kcal/mol*) for all the files (including File1).

    There is no limitation on the number of files listed in each block.
    GAUSSIANTABLE will output absolute and relative energies (with respect
    to the first file in this block) for each file. The files in each block
    should be either all 2-layer or all 3-layer ONIOM jobs. Mixture of 2-
    and 3-layer ONIOM jobs in a block will cause GAUSSIANTABLE to exit.

    The file name with full path can be used, so multiple files in different
    folders can be compared. Path information is not necessary for files
    located in the folder in which GAUSSIANTABLE runs.

    There is no limitation on the number of blocks listed in each input
    file. GAUSSIANTABLE will treat each block in the order that they appear
    in the input file and write output for each block in the same order.

    The current version 1.0 of GAUSSIANTABLE can only analyze Gaussian ONIOM
    job files. In the future, it will be updated to treat regular Gaussian
    job (non-ONIOM) files.

EXAMPLES
    python gaussiantable.py
        Called without any parameters, GAUSSIANTABLE will display usage
        information. If -h or --help is passed, then the full GAUSSIANTABLE
        documentation is displayed via perldoc.

    python gaussiantable.py -i foo.in -o foo.out
        GAUSSIANTABLE reads foo.in, then writes output to foo.out.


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
from espt.GTable import GTable

def usage():
    print("\nGAUSSIANTABLE: Generating comparing table for given gaussian files.\n")
    print("Usage: gaussiantable [options] \n")
    print("\t-d? \t\tDebug print (?:0~3) \n")
    print("\t-h \t\tPrint usage information\n")
    print("\t-i Filename\tInput file.\n")
    print("\t-o Filename\tOutput file.\n")
    print("\t-q \t\tQuiet model\n")
    print("\t-r\t\tDisplay raw data. (Keep as many decimal places as available)\n\n")
    exit()

def help_doc():
    print(__doc__)
    exit()

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("-d", nargs='?', const=1, type=int, default=0, help="Debug level")
    parser.add_argument("-h", action="store_true", help="Show help message")
    parser.add_argument("-i", type=str, default="gtable.in", help="Input file")
    parser.add_argument("-o", type=str, default="gtable.out", help="Output file")
    parser.add_argument("-q", action="store_true", help="Quiet mode")
    parser.add_argument("-r", action="store_true", help="Raw data display")

    args = parser.parse_args()

    if len(sys.argv) == 1:
        usage()

    if args.h:
        help_doc()

    debug = args.d
    if args.q:
        debug = -1
    raw = 1 if args.r else 0

    if debug >= 0:
        print(f"\nGAUSSIANTABLE: Generating comparing table for given gaussian files.\n\n")

    gtable = GTable()
    gtable.InputFilename = args.i
    gtable.OutputFilename = args.o
    gtable.DEBUG = debug
    gtable.RAW = raw

    if debug > 0:
        print(f"Input file {args.i} is used to generate Gaussian Table. \n")

    gtable.analyze()

    if debug >= 0:
        print("\nGAUSSIANTABLE ends.\n\n")

if __name__ == "__main__":
    main()
