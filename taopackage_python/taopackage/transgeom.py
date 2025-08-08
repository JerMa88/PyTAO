#!/usr/bin/env python3
"""NAME
    TRANSGEOM - Transfers optimized geometry from a model system to a
    production run input

SYNOPSIS
    python transgeom.py [ -d? (?:0~3) ] [ -h ] [ -q ] [ -atmp ] [ -atmtypp ] [ -chgp ]
    [ -coordp ] [ -layerp ] [ -movep ] [ -t tolerance ] filename

DESCRIPTION
    This program extracts the atomic setup information from calculations of
    a model system and prepares a production run input

OPTIONS
    Command line option specifications are processed from left to right and
    may be specified more than once. If conflicting options are specified,
    later specifications override earlier ones.

    -d? (?:0~3)     Turn on debug printing. The printing level can be
                    controlled by a given number. The larger the number, the
                    more information will be printed when the program is
                    running.

    -h
    --help          Print full TRANSGEOM documentation via perldoc. Cannot
                    be used with other options.

    -q              Run in quiet mode and do not print progress messages.

    -atmp           If set, use the element information from the production
                    ONIOM input file. Default uses model system input file.

    -atmtypp        If set, use the atom type information from the
                    production ONIOM input file. Default uses model system
                    input file.

    -chgp           If set, use the partial charges information from the
                    production ONIOM input file. Default uses model system
                    input file.

    -coordp         If set, use the coordinate information from the
                    production ONIOM input file. Default uses model system
                    input file.

    -movep          If set, use the move flag information from the
                    production ONIOM input file. Default uses model system
                    input file.

    -layerp         If set, use the layer setup information from the
                    production ONIOM input file. Default uses model system
                    input file.

    -t tolerance    Tolerance to decide if an atom has been moved during the
                    optimization. Default is 0.00001;

    filename
                      Format:
                       Modelgjf         ONIOM input file name for model system
                       Modelonb         ONIOM ONB file for model system
                       Productiongjf    ONIOM input file name for production run system
                       Productiononb    ONIOM ONB file for production run system
                       Productioninput  New ONIOM input file for production run system (Default is Prod_ONIOM_NEW.gjf)

                    These files can be specified in any order.

                    The parameter filename must be the last command line
                    argument when running transgeom.

EXAMPLES
    python transgeom.py
        Called without any parameters, TRANSGEOM will display usage
        information. If -h or --help is passed, then the full TRANSGEOM
        documentation is displayed via perldoc.

    python transgeom.py foo.in
        TRANSGEOM reads foo.in, then creates a production run input. Please
        note that there is no flag needed before setup file name in command
        line. Sample foo.in Modelgjf ONIOMmodelinput.gjf Modelonb
        ONIOMmodelinput.onb Productiongjf ONIOMproductioninput.gjf
        Productiononb ONIOMproductioninput.onb Productioninput
        ONIOMproductioninputwithmodelgeom.gjf

NOTES
    The model system is not necessary smaller than the production system. A
    full protein model can be used as a model system, and a reduced size
    model for the same protein can be used as the production system.
    TRANSGEOM will extract corresponding portion of the geometry from the
    full size model and build a partial model.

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
from espt.ONIOMGEOM import ONIOMGEOM

def usage():
    print("""
TRANSGEOM: Put optimized geometry from model system to production run input

Usage: Transgeom [options] filename 
	-d? 		Debug print (?:0~3) 
	-h		print full documentation
	-q		Quiet mode
	-atmp		use element from production ONIOM input file
	-atmtypp	use atom type from production ONIOM input file
	-chgp		use partial charges from production ONIOM input file
	-coordp		use coordinates from production ONIOM input file
	-layerp		use layer setup from production ONIOM input file
	-movep		use moving flag from production ONIOM input file
	-t		tolerance
	filename	Setup file.

			Setup file format:
			   Modelgjf         ONIOM input file name for model system
			   Modelonb         ONIOM ONB file for model system
			   Productiongjf    ONIOM input file name for production run system
			   Productiononb    ONIOM ONB file for production run system
			   Productioninput  New ONIOM input file for production run system
""")
    exit()

def help_doc():
    print(__doc__)
    exit()

def parse_input_file(filepath):
    args = {}
    with open(filepath, 'r') as f:
        for line in f:
            if not line.strip():
                continue
            key, value = line.strip().split()
            args[key] = value
    return args

def main():
    if len(sys.argv) == 1:
        usage()

    if '-h' in sys.argv or '--help' in sys.argv:
        help_doc()

    parser = argparse.ArgumentParser(description="TRANSGEOM 1.0: Transfer optimized geometry from model system to production system")
    parser.add_argument("input_file", help="Input file containing script arguments")
    parser.add_argument("-d", type=int, default=0, help="Debug print level")
    parser.add_argument("-q", action="store_true", help="Quiet mode")
    parser.add_argument("-atmp", action="store_true", help="Use element from production ONIOM input file")
    parser.add_argument("-atmtypp", action="store_true", help="Use atom type from production ONIOM input file")
    parser.add_argument("-chgp", action="store_true", help="Use partial charges from production ONIOM input file")
    parser.add_argument("-coordp", action="store_true", help="Use coordinates from production ONIOM input file")
    parser.add_argument("-layerp", action="store_true", help="Use layer setup from production ONIOM input file")
    parser.add_argument("-movep", action="store_true", help="Use moving flag from production ONIOM input file")
    parser.add_argument("-t", type=float, default=0.00001, help="Tolerance")


    cli_args = parser.parse_args()
    
    args = parse_input_file(cli_args.input_file)

    debug = cli_args.d
    if cli_args.q:
        debug = -1

    if debug >= 0:
        print(f"\nTRANSGEOM: Transfer optimized geometry from model system to production system\n\n")

    oniom_geom = ONIOMGEOM()
    oniom_geom.DEBUG = debug
    oniom_geom.ModelGjfFile = args.get("Modelgjf")
    oniom_geom.ModelONBFile = args.get("Modelonb")
    oniom_geom.ProdGjfFile = args.get("Productiongjf")
    oniom_geom.ProdONBFile = args.get("Productiononb")
    oniom_geom.ProdNewInput = args.get("Productioninput")
    oniom_geom.atomprod = 1 if cli_args.atmp else int(args.get("atomprod", 0))
    oniom_geom.atmtypprod = 1 if cli_args.atmtypp else int(args.get("atmtypprod", 0))
    oniom_geom.chgprod = 1 if cli_args.chgp else int(args.get("chgprod", 0))
    oniom_geom.moveprod = 1 if cli_args.movep else int(args.get("moveprod", 0))
    oniom_geom.layerprod = 1 if cli_args.layerp else int(args.get("layerprod", 0))
    oniom_geom.coordprod = 1 if cli_args.coordp else int(args.get("coordprod", 0))
    oniom_geom.tolerance = cli_args.t

    oniom_geom.analyze()
    oniom_geom.write_prod_oniom()

    if debug >= 0:
        print(f"\nSuccessfully wrote {oniom_geom.ProdNewInput} file.\n")
        print("\nTRANSGEOM ends.\n\n")

if __name__ == "__main__":
    main()

