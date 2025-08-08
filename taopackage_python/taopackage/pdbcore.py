#!/usr/bin/env python3
"""NAME
    PDBCORE - Extracts part of a PDB structure surrounding core residues

SYNOPSIS
    python pdbcore.py [ -d? (?:0~3) ] [ -h ] [ -i filename ] [ -near number ] [ -o
    filename ] [ -q ] [ -resid listfile ]

DESCRIPTION
    This program extracts part of a structure from a given PDB file based on
    a specified distance between the core region and the surrounding atoms
    of the given PDB file.

OPTIONS
    Command line option specifications are processed from left to right and
    may be specified more than once. If conflicting options are specified,
    later specifications override earlier ones.

    -d? (?:0~3)     Turn on debug printing. The printing level can be
                    controlled by a given number. The larger the number, the
                    more information will be printed when the program is
                    running.

    -h
    --help          Print full PDBCORE documentation via perldoc. Cannot be
                    used with other options.

    -i filename     Input PDB file.

    -near number    number is in Angstroms. Atoms within number distance of
                    core residue atoms will be extracted. Default is 12.0.

    -o filename     Output PDB file. The default is newONIOMFile.gjf.

    -q              Run in quiet mode and do not print progress messages.

    -resid listfile File containing the list of core residues. The distance
                    between surrounding atoms and these core residues will
                    be used to set up the optimization flags. The file
                    format is [Residue Name] "Residue ID", eg:

                    [GLU] "345"

                    [ASP] "233"

                    [GLY] "344"

                    Information for each core residue needs to be on a
                    separate line.

                    Please note that Residue ID is a string, which can
                    contain both the residue number and chain name, for
                    example "A 345" (residue 345 in chain A) may also be
                    used as Residue ID.

EXAMPLES
    python pdbcore.py
        Called without any parameters, PDBCORE will display usage
        information. If -h or --help is passed then the full PDBCORE
        documentation is displayed via perldoc.

    python pdbcore.py -resid listfile -near 14 -i foo.pdb -o foosmall.pdb
        PDBCORE takes all the residues which have at least one atom within
        14 Angstroms of any atom in the core region and saves to
        foosmall.pdb.

NOTES
    When running PDBCORE, there may be some warning signs that some atoms or
    residues cannot be recognized. Therefore, atom types or partial charges
    cannot be assigned. These warnings usually do not affect the output PDB
    file. Please check the output PDB file.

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
from espt.PDB import PDB

def usage():
    print("\nPDBCORE: PDB -> smaller PDB\n")
    print("Usage: pdbcore [options]\n")
    print("\t-d? \t\tDebug print (?:0~3) \n")
    print("\t-h\t\tPrint full documentation\n")
    print("\t-i filename\tA valid pdb file.\n")
    print("\t-near number\tDistance in angstrom to define move region within core residues\n")
    print("\t-o filename\tOutput file name, defaults to newONIOMFile.gjf\n")
    print("\t-q\t\tQuiet mode\n")
    print("\t-resid listfile\tFile that contains the list of core residue numbers\n")
    print("\n")
    exit()

def help_doc():
    print(__doc__)
    exit()

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("-d", nargs='?', const=1, type=int, default=0, help="Debug level")
    parser.add_argument("-h", action="store_true", help="Show help message")
    parser.add_argument("-i", type=str, help="Input PDB file")
    parser.add_argument("-near", type=float, default=12.0, help="Distance in angstroms")
    parser.add_argument("-o", type=str, default="newONIOMFile.gjf", help="Output PDB filename")
    parser.add_argument("-q", action="store_true", help="Quiet mode")
    parser.add_argument("-resid", type=str, help="Core residues list file")

    args = parser.parse_args()

    if len(sys.argv) == 1:
        usage()

    if args.h:
        help_doc()

    if not args.i:
        print("No PDB file was given. Please use flag -i to provide a PDB file.\n")
        exit(1)

    if not args.resid:
        print("No core residues list file was given. Please use flag -resid to provide such file.\n")
        print("Refer to manual page for more information: pdbcore -h\n")
        exit(1)

    debug = args.d
    if args.q:
        debug = -1

    if debug >= 0:
        print(f"\nPDBCORE PDB -> smaller PDB\n\n")

    is_pdb = False
    try:
        with open(args.i, 'r') as f:
            for line in f:
                if re.match(r"^ATOM\s+\d+", line) or re.match(r"^HETATM\s+\d+", line):
                    is_pdb = True
                    break
    except IOError as e:
        print(f"Could not read {args.i}\n{e}")
        exit(1)

    if not is_pdb:
        print(f"Input file {args.i} is NOT a PDB file. Please double check. \n")
        exit(1)

    pdb_obj = PDB()
    pdb_obj.DEBUG = debug
    pdb_obj.RESIDFILE = args.resid
    pdb_obj.NEAR = args.near

    pdb_obj.analyze(args.i)
    pdb_obj.write_pdb(args.o)

    if debug >= 0:
        print(f"Successfully wrote {args.o} file.\n")
        print("\nPDBCORE ends.\n\n")

if __name__ == "__main__":
    main()
