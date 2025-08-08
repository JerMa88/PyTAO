#!/usr/bin/env python3
"""NAME
    PDB2ONIOM - Generates a Gaussian ONIOM input file from a PDB file

SYNOPSIS
    python pdb2oniom.py [ -d? (?:0~3) ] [ -h ] [ -i filename ] [ -near number ] [ -o
    filename ] [ -q ] [ -resid listfile ]

DESCRIPTION
    This program generates Gaussian ONIOM input files from PDB files. The
    program will obtain partial charges from the AMBER force field for the
    atoms in each residue.

OPTIONS
    Command line option specifications are processed from left to right and
    may be specified more than once. If conflicting options are specified,
    later specifications override earlier ones.

    -d? (?:0~3)     Turn on debug printing. The printing level can be
                    controlled by a given number. The larger the number, the
                    more information will be printed when the program is
                    running.

    -h
    --help          Print full PDB2ONIOM documentation via perldoc. Cannot
                    be used with other options.

    -i filename     PDB file to be used to generate the Gaussian ONIOM input
                    file.

    -near number    number is in Angstroms. Any residue with at least one
                    atom within this distance of any atom in the core
                    residues will be free to move during the optimization
                    process (with flag 0 in the Gaussian ONIOM job file).
                    Default is 6.0 A.

    -o filename     New Gaussian ONIOM input file. The default is
                    newGaussianfile.gjf.

    -q              Run in quiet mode and do not print progress messages.

    -resid listfile File containing the list of core residues. The distance
                    between atoms and these core residues will be used to
                    set up the optimization flags. The format of file is
                    [Residue Name] "Residue ID", eg:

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
    python pdb2oniom.py
        Called without any parameters, PDB2ONIOM will display usage
        information. If -h or --help is passed, then the full PDB2ONIOM
        documentation is displayed via perldoc.

    python pdb2oniom.py -i foo.pdb -o foo.gjf
        PDB2ONIOM reads foo.pdb, then creates a Gaussian ONIOM input file
        named foo.gjf. Since no core residue list file was provided, all
        atoms in foo.gjf are free to move during geometry optimization.

    python pdb2oniom.py -resid residfile -near 6.5 foo.pdb -o foo.gjf
        PDB2ONIOM reads foo.pdb, then creates a Gaussian ONIOM input file
        named foo.gjf. All atoms in any non-core residue within 6.5 angstrom
        of any core residue listed in residfile are are free to move during
        geometry optimization run by foo.gjf.

NOTES
    PDB2ONIOM also generates a .onb file. This file contains the Gaussian
    ONIOM job setup and residue information. Do not delete this file. This
    file will be needed for programs SETMVFLG and TRANSGEOM.

SEE ALSO
    SETMVFLG TRANSGEOM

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
    print("\nPDB2ONIOM: PDB -> Gaussian ONIOM input file\n")
    print("Usage: pdb2oniom [options]\n")
    print("\t-d? \t\tDebug print (?:0~3) \n")
    print("\t-h\t\tPrint full documentation\n")
    print("\t-o name\t\tOutput file name, defaults to newGaussianfile.gjf\n")
    print("\t-q\t\tQuiet mode\n")
    print("\t-resid listfile\tFile that contains the list of core residues\n")
    print("\t-near number\tDistance in angstrom to define moving region within core residues (Default 6.0)\n")
    print("\t-i filename\tA valid pdb file.\n")
    print("\n")
    exit()

def help_doc():
    print(__doc__)
    exit()

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("-d", nargs='?', const=1, type=int, default=0, help="Debug level")
    parser.add_argument("-h", action="store_true", help="Show help message")
    parser.add_argument("-i", type=str, help="PDB file")
    parser.add_argument("-near", type=float, default=6.0, help="Distance in angstroms")
    parser.add_argument("-o", type=str, default="newGaussianfile.gjf", help="Output filename")
    parser.add_argument("-q", action="store_true", help="Quiet mode")
    parser.add_argument("-resid", type=str, default="THERE_IS_NO_CORE_RESIDUE_SET_HERE", help="Core residues list file")

    args = parser.parse_args()

    if len(sys.argv) == 1:
        usage()

    if args.h:
        help_doc()

    if not args.i:
        print("No PDB file was given. Please use flag -i to provide a PDB file.\n")
        exit(1)

    debug = args.d
    if args.q:
        debug = -1

    if debug >= 0:
        print(f"\nPDB2ONIOM PDB -> Gaussian ONIOM input file\n\n")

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
    pdb_obj.write_oniom(args.o)

    if debug >= 0:
        print(f"Successfully wrote {args.o} file.\n")
        print("\nPDB2ONIOM ends.\n\n")

if __name__ == "__main__":
    main()
