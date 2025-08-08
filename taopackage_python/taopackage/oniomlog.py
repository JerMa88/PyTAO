#!/usr/bin/env python3
"""NAME
    ONIOMLOG - Gaussian ONIOM job monitoring tool.

SYNOPSIS
    python oniomlog.py [ -d? (?:0~3) ] [ -fn number ] [ -fo filename ] [ -g ] [ -h ] [
    --help ] [ -ha ] [ -i filename ] [ -l [123] ] [ -o ] [ -oi ] [ -q ] [ -r
    ] [ -s filename ] [ -t filename ]

DESCRIPTION
    This program is a summary and extraction tool for Gaussian ONIOM jobs.
    Its main purpose is to monitor and analyze running and finished Gaussian
    ONIOM jobs.

OPTIONS
    Command line option specifications are processed from left to right and
    may be specified more than once. If conflicting options are specified,
    later sßpecifications override earlier ones. The input filename passed to
    ONIOMLOG must be a Gaussian ONIOM log file (partial or complete).

    -d? (?:0~3)     Turn on debug printing. The printing level can be
                    controlled by a given number. The larger the number, the
                    more information will be printed when the program is
                    running.

    -fn number      Specify the structrue from geometry optimization job log
                    file. Default is the last output structure (0).

    -fo filename    Write a Gaussian ONIOM input file with the new
                    coordinates. Default is newONIOMinput.gjf.

    -g              Extract atoms which are allowed to move during the
                    optimization.

    -h
    --help          Print usage information. Cannot be used with other
                    options.

    -ha             Using absolute (not relative) energies in hatree for
                    optimization path output

    -i filename     Gaussian ONIOM log file.

    -l [123]        Choose layers for structure extraction. 1: H layer, 2: M
                    layer, 3: L layer. It can be any combination of 123 in
                    any order:1, 2, 3, 12, 213, 13, 23, etc. Default is 0
                    when -g is used. If -l or -g are not used, level will be
                    set to 1 (QM region). In this way, users have more
                    flexibility to choose any part of the system.

    -o              Energy of each optimized step will be extracted and
                    printed out. If both -s and -o are used, structures
                    along the optimization path will also be extracted and
                    saved to the file (file name given by -s flag). The
                    structure file can be loaded by a common visualization
                    program (VMD for example) and played as a movie.

    -oi             Write a new Gaussian ONIOM input file. This provides a
                    method to quickly create a Gaussian input file based on
                    a template input file and Gaussian log file. It takes
                    coordinates from the Guassian log file and replaces the
                    coordinates in the template file with those from the log
                    file. In this way, the setup of the old input file (atom
                    type, partial charges, link atoms, flag for freeze etc.)
                    can be kept.

    -q              Run in quiet mode and do not print progress messages.

    -r              When used, all raw figures from Gaussian log file are
                    displayed. By default, energies are displayed up to six
                    decimal places. Dipole moments are displayed up to four
                    decimal places. Partial charges are displayed up to six
                    decimal places.

    -s filename     Specifies the portion of the structure to be extracted
                    and output (as XYZ file) to a file with the given file
                    name. When this flag is not used, no structure will be
                    extracted. When flag -s is used, a filename must be
                    provided.

    -t filename     Gaussian ONIOM input file to be used as a template.

EXAMPLES
    python oniomlog.py
        Called without any parameters, ONIOMLOG will display usage
        information. If -h or --help is passed then the full ONIOMLOG
        documentation is displayed via perldoc.

    python oniomlog.py -i long.log
        Check the energy of a Gaussian ONIOM job

    python oniomlog.py -o -i long.log
        Check the energies of a Gaussian ONIOM job with optimization
        information

    python oniomlog.py -s oniomqm.xyz -o -i oniom.log
        Extract QM region geometries for all of the structures along an
        optimization from a Gaussian ONIOM job (oniom.log). and save to
        oniom.xyz. The ONIOM setup information is taken from the Gaussian
        ONIOM log file (oniom.log).

    python oniomlog.py -s oniom.xyz -t oniominput.gjf -g -i oniom.log
        Extract all the moving parts from the last structure in a Gaussian
        ONIOM job (oniom.log) and save to oniom.xyz. The ONIOM setup
        information is taken from the Gaussian ONIOM input file
        (oniominput.gjf). oniominput.gjf will be used as a template for the
        Gaussian ONIOM job setup (e.g. the moving flag). If the flag -t is
        not used to provide a template file, the Gaussian ONIOM job setup
        information will be obtained from oniom.log.

    python oniomlog.py -s oniom.xyz -l 2 -t oniominput.gjf -g -o -i oniom.log
        Extract only layer 2 for all of the structures along the
        optimization from a Gaussian ONIOM job (oniom.log) and save to
        oniom.xyz.

    python oniomlog.py -oi -t oniominput.gjf -fo new.gjf -i oniom.log
        Create a new Gaussian ONIOM input file (new.gjf) from a Gaussian job
        (oniom.log). A Gaussian ONIOM input file (oniominput.gjf) is needed
        as a template.

    python oniomlog.py -oi -fn 3 -t oniominput.gjf -fo new3.gjf -i oniom.log
        Create a new Gaussian ONIOM input file (new.gjf) using the third
        structure along the optimization from a Gaussian job (oniom.log). A
        Gaussian ONIOM input file (oniominput.gjf) is needed as a template.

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
from espt.Oniom import Oniom
from espt.Oniominput import Oniominput

def usage():
    print("\nONIOMLOG: Summary and monitor tool for Gaussian ONIOM log files.\n")
    print("Usage: oniomlog [options] \n")
    print("\t-d? \t\tDebug print (?:0~3) \n")
    print("\t-fn number\tNumber of structrue used from log file. Default is the last one (0).\n")
    print("\t-fo Filename\tGaussian ONIOM input file with new coordidates. Default(newONIOMinput.gjf)\n")
    print("\t-g \t\tExtract atoms which are allowed to move during optimization.\n")
    print("\t-h \t\tPrint usage information\n")
    print("\t-ha \t\tUsing absolute (not relative) energies in hatree in optimization path output\n")
    print("\t-i  filename \tGaussian ONIOM job log file\n\n")
    print("\t-l [123]\tChoose layers for structure extraction: 1:H, 2:M, 3:L\n")
    print("\t-o \t\tTreat Gaussian ONIOM calculation with multiple optimization steps\n")
    print("\t-oi \t\tTreat Gaussian ONIOM input file.\n")
    print("\t-q \t\tTurn on quiet mode.\n")
    print("\t-r\t\tDisplay raw data. (Keep as many decimal places as available)\n")
    print("\t-s Filename\tOutput extracted structure from ONIOM calculations\n")
    print("\t-t Filename \tGaussian ONIOM input file as template\n\n")
    exit()

def help_doc():
    print(__doc__)
    exit()

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("-d", nargs='?', const=1, type=int, default=0, help="Debug level")
    parser.add_argument("-fn", type=int, default=0, help="Structure number")
    parser.add_argument("-fo", type=str, default="newONIOMinput.gjf", help="Output filename for new ONIOM input file")
    parser.add_argument("-g", action="store_true", help="Extract moving atoms")
    parser.add_argument("-h", action="store_true", help="Show help message")
    parser.add_argument("-ha", action="store_true", help="Absolute energies in hartree")
    parser.add_argument("-i", type=str, help="Gaussian ONIOM log file")
    parser.add_argument("-l", type=str, default="0", help="Layers for structure extraction")
    parser.add_argument("-o", action="store_true", help="Optimization steps output")
    parser.add_argument("-oi", action="store_true", help="Treat as Gaussian ONIOM input file")
    parser.add_argument("-q", action="store_true", help="Quiet mode")
    parser.add_argument("-r", action="store_true", help="Raw data display")
    parser.add_argument("-s", type=str, help="Output extracted structure filename")
    parser.add_argument("-t", type=str, help="Gaussian ONIOM input file as template")

    args = parser.parse_args()

    if len(sys.argv) == 1:
        usage()

    if args.h:
        help_doc()

    if not args.i:
        print("Please use flag -i to provide a Gaussian ONIOM log file.\n")
        exit(1)

    debug = args.d
    if args.q:
        debug = -1
    raw = 1 if args.r else 0

    if debug >= 0:
        print(f"\nONIOMLOG: Summary and monitor tool for Gaussian ONIOM log files.\n\n")

    if not args.g and args.l == '0': # If -g is not and -l is not, set layer to 1 (QM region)
        args.l = "1"

    if args.s and not args.t and not args.oi:
        if debug >= 0:
            print("Structure needs to be extracted. But no template file is provided.\n")
            print(f"Try to extract ONIOM job info from given Gaussian Log file {args.i}.\n")

    if args.oi and not args.t:
        print("A Gaussian ONIOM job file is needed when generating a new input file.\n")
        print("Use flag -t to provide a template file.\n")
        exit(1)

    if args.oi:
        calc = Oniominput()
        calc.FILENAME = args.i
        calc.GJFINPUT = args.t
        calc.GJFOUTPUT = args.fo
        calc.STRUCTURENUMBER = args.fn
        calc.DEBUG = debug
    else:
        calc = Oniom()
        calc.FILENAME = args.i
        calc.GJFTEMPLATE = args.t
        calc.OPT = 1 if args.o else 0
        calc.InHatree = 1 if args.ha else 0
        calc.STRUCTURE = 1 if args.s else 0
        calc.STRUCTUREFILE = args.s
        calc.MOVEFLAG = 1 if args.g else 0
        calc.TEMPLATEINPUT = 1 if args.t else 0
        calc.LAYERINFO = int(args.l) if args.l.isdigit() else 0
        calc.DEBUG = debug
        calc.RAW = raw

    calc.analyze(args.i)

    if debug >= 0:
        print("\nONIOMLOG ends.\n\n")

if __name__ == "__main__":
    main()
