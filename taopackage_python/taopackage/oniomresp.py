#!/usr/bin/env python3
"""NAME
    ONIOMRESP - Utility to assist in the RESP charge fitting process of
    ONIOM calculations

SYNOPSIS
    python oniomresp.py [ -d? (?:0~3) ] [ -m? 1~3 ] [ -q ] [ -h ] [ -mid ] [ -g
    Gaussian_file_name ][ -o output_file_name ] [ -# number ] [ -s
    step_number ] [ -qin charge_qout_file ] [ -p map_file ] [ -c
    charge_compare_file ] [ -list atom_list_file ]

DESCRIPTION
    This program generates a Gaussian input file for an ESP calculation or a
    RESP fitting input file from a Gaussian log file or takes partial
    charges and adds them to an ONIOM input file.

    There are three different tasks that ONIOMRESP can do, therefore, there
    are three modes (controlled by flag -m?) to run ONIOMRESP.

    mode -m1 Generate a Gaussian input file for an ESP calculation from a
    Gaussian log file.

    mode -m2 Generate a RESP input file from a Gaussian log file

    mode -m3 Take the partial charges from a given charge file and add them
    to a Gaussian ONIOM input file.

OPTIONS
    Command line option specifications are processed from left to right and
    may be specified more than once. If conflicting options are specified,
    later specifications override earlier ones.

    -d? (?:0~3)     Turn on debug printing. The printing level can be
                    controlled by a given number. The larger the number, the
                    more information will be printed when the program is
                    running.

    -m? (?:1~3)     Running mode setup. There are three modes: -m1, -m2,
                    -m3. Default (either -m or no flag) is -m1.

                    mode -m1 Generate a Gaussian input file for an ESP
                    calculation from a given Gaussian log file. The reason
                    for using a the Gaussian log file is that scaling
                    factors (listed in the log file on lines "ONIOM: Cut
                    beween") for positioning the hydrogen capping atoms are
                    available in the log file. usage: 
                    python oniomresp.py -m1 -g gaussianlogfile.log -o gaussianinput_4ESP.gjf

                      Default output file name is defined as following.
                      If no -o flag is given, then _4ESP.gjf will be added to the base of 
                       the given gaussian log file.
                       e.g. gaussianlogfile_4ESP.gjf will be generated 
                            from gaussianlogfile.log

                    mode -m2 Generate a RESP setup.in file from a Gaussian
                    log file usage: 
                    python oniomresp.py -m2 -g gaussianlogfile.log -o respsetupfile.in

                     Default output file name is defined as following.
                     If no -o flag is given, then _RESP.in will be added to the 
                       base of the given gausian log file.
                      e.g. gaussianlogfile_4ESP_RESP.in will be generated from 
                       gaussianlogfile_4ESP.log
 
                     This mode will take the log file and generate a RESP setup.in file.

                    mode -m3 Take the partial charges from given charge file
                    and add them to a Gaussian ONIOM input file. usage:
                    python oniomresp.py -m3 -g oniomfilename.gjf -qin RESPchargefile.qout -o newoniomfile.gjf -c chargecomparefile.txt

                     Default output file name is defined as following.
                     If no -o flag is given, then _NEWchg.gjf will be added to the base of 
                       the given gaussian ONIOM input file.
                      e.g. gaussianinput_NEWchg.gjf will be generated 
                        from gaussianinput.gjf

                     chargecomparefile.txt has both old and new partial charges 
                        for comparison purpose
                     Default output file name is defined as following.
                     If no -c flag is given, then _CompCHG.txt will be added to the base of 
                       the given gaussian ONIOM input file.
                      e.g. gaussianinput_CompCHG.txt will be generated from gaussianinput.gjf

                    Please note that depending on which mode is specified,
                    either a Gaussian ONIOM input file or Gaussian ONIOM log
                    file is needed.

    -h
    --help          Print full ONIOMRESP documentation via perldoc. Can not
                    be used with other options.

    -q              Run in quiet mode and do not print progress messages.

    -g Gaussian_file_name
                    Gaussian file. This file can be either an ONIOM input
                    file or a general log file depending on the -m flag. For
                    -m1, an ONIOM log file will be used to generate an ESP
                    single point calculation job input file. For -m2, a
                    Gaussian log file will be used to generate a RESP input
                    file. For -m3, an ONIOM input file will be used to
                    generate a new input file with new charges on the QM
                    atoms.

    -o Output_file_name
                    Output file. This file can be either a Gaussian or RESP
                    input file.

    -# number       number represents capping hydrogen atoms in the given
                    Gaussian log file (from ESP calculation). With this
                    option, additional input will be added in a RESP input
                    file to add zero charge constraint on capping hydrogen
                    atoms. The capping hydrogens are assumed to be the last
                    atoms listed in the coordinates.

    -mid            Used in mode 1. When set, the middle layer (instead of
                    the high layer) of a three-layer ONIOM job will be
                    extracted with link atoms for further (RESP)
                    calculations. By default the high layer (usually QM
                    region) will be extracted with link atoms.

    -s step_number  When an optimization ONIOM log file is given, user can
                    choose the structure along the optimization path that
                    will be used for the RESP charge fitting. Default is the
                    last geometry.

    -c charge_compare_file
                    Charge comparison file. It will display old and new
                    charges together for comparison purpose.

    -qin charge_qout_file
                    Charge file that contains all the partial charges.

    -p map_file     map_file builds the mapping relationship between the
                    atoms in the ONIOM input file and the atoms in the the
                    partial charge file.

                    When this file is provided, ONIOMRESP will take the
                    charge of each atom in a given charge file
                    charge_qout_file and assign it to its corresponding
                    ONIOM atom.

                    Example:

                    3450 ... 3459 3582 3583 3584 3585

                    Partial charge 1 in charge_qout_file will be assigned to
                    atom 3450 in the ONIOM input file "..." means partial
                    charges of atoms 1 through 10 in the charge file will be
                    assigned to atoms 3450 through 3459 in ONIOM input file.
                    This option saves typing time.

                    If this file is not provided, ONIOMRESP will just take
                    the partial charge of each atom from the partial charge
                    file and assign it to the QM atom in the ONIOM input
                    file in sequence.

    -list atom_list_file
                    File contains the list of atoms that need to be
                    extracted from the given ONIOM log file for the ESP
                    charge calculation.

                    When this file is provided, ONIOMRESP will extract
                    corresponding atoms from the given ONIOM log file and
                    write them to a Gaussian input file for the ESP
                    calculation.

                    Format:

                    AtomNumber

                    or

                    AtomNumber LinkHostNumber

                    or

                    AtomNumber LinkHostNumber ScalingFactor

                    or

                    AtomNumber LinkHostNumber ScalingFactor Element

                    For "AtomNumber LinkHostNumber" input, a hydrogen atom
                    will be created as a link atom using a default scaling
                    factor (0.723886, which is for a C-H bond scaled from a
                    C-C bond) based on coordinates of AtomNumber and
                    LinkHostNumber.

                    For "AtomNumber LinkHostNumber ScalingFactor" input, a
                    hydrogen atom will be created as link using the given
                    sacling factor based on coordinates of AtomNumber and
                    LinkHostNumber.

                    For "AtomNumber LinkHostNumber ScalingFactor Element"
                    input, a given Element atom will be created as a link
                    atom using the given scaling factor based on the
                    coordinates of AtomNumber and LinkHostNumber.

                    Example:

                    3450 ... 3459 3582 3590 3583 3584 3587 0.761575 H 3585
                    4380 ... 4390 4391 4392 4399 0.761575 4393 4394

EXAMPLES
    python oniomresp.py
        Called without any parameters, ONIOMRESP will display usage
        information. If -h or --help is passed, then the full ONIOMRESP
        documentation is displayed via perldoc.

    python oniomresp.py -m1 -g foo.log -o foo_4ESP.in
        ONIOMRESP reads a Gaussian ONIOM log file foo.log, then creates a
        Gaussian QM single point calculation file named foo_4ESP.in for the
        electrostatic potential calculation.

    python oniomresp.py -m2 -g foo.log -# 3 -o fooRESP.in
        ONIOMRESP reads foo.log, then creates a RESP input file named
        fooRESP.in. The last three atoms will be treated as capping atoms
        with zero partial charge constraints.

    python oniomresp.py -m3 -g foo.gjf -qin fooRESP.qout -o fooNEWchg.gjf -c fooOldNewchg.txt
        ONIOMRESP reads foo.gjf and fooRESP.qout, then takes charges from
        fooRESP.qout, assigns them to the QM atoms in foo.gjf, and saves
        fooNEWchg.gjf with new RESP charges on QM atoms. The old and new
        charges are listed together in fooOldNewchg.txt for the user's
        reference.

NOTES
    ONIOMRESP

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
import os
import sys
import re
from espt.ONIOMRESP import ONIOMRESP

def usage():
    print("\nONIOMRESP: Utility that helps RESP charge fitting process of ONIOM calculation\n")
    print("Usage: oniomresp [options] \n")
    print("\t-d? \t\t\tDebug print (?:0~3) \n")
    print("\t-m? \t\t\tChoose mode (?:1~3) \n")
    print("\t-h\t\t\tprint full documentation\n")
    print("\t-q\t\t\tQuiet mode\n")
    print("\t-mid\t\t\tExtract middle and high layers from a three-layer ONIOM log file (in mode 1)\n")
    print("\t-g    File Name\t\tGaussian file.\n")
    print("\t-#    Interger Number \tNumber of capping hydrogen atoms\n")
    print("\t-s    Interger Number \tStep Number in ONIOM opt log file for RESP charge fitting\n")
    print("\t-qin  File Name\t\tCharge qout file\n")
    print("\t-p    File Name\t\tMapping atoms in ONIOM input file and RESP fitting file.\n")
    print("\t-list File Name\t\tAtom list that need to be extracted from given ONIOM log file for ESP calculation\n")
    print("\t-c    File Name\t\tChargecomparefile: Old and New RESP charge comparison.\n")
    print("\t-o    Output File Name\n\n")
    print("Example for mode 1:\n")
    print("  python oniomresp.py -m1 -g gaussianlogfilename.log -o gaussianinput4ESP.gjf\n\n")
    print("Example for mode 2:\n")
    print("  python oniomresp.py -m2 -# CappingHNum -g gaussianlogfilename.log -o respsetupfile.in\n\n")
    print("Example for mode 3:\n")
    print("  python oniomresp.py -m3 -g oniominput.gjf  -qin RESPchargefile.qout -o newoniomfile.gjf -c chargecomparefile.txt\n\n")
    exit()

def help_doc():
    print(__doc__)
    exit()

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("-d", nargs='?', const=1, type=int, default=0, help="Debug level")
    parser.add_argument("-m", type=int, default=1, help="Running mode (1, 2, or 3)")
    parser.add_argument("-q", action="store_true", help="Quiet mode")
    parser.add_argument("-h", action="store_true", help="Show help message")
    parser.add_argument("-mid", action="store_true", help="Extract middle and high layers (mode 1)")
    parser.add_argument("-g", type=str, help="Gaussian file name")
    parser.add_argument("-o", type=str, help="Output file name")
    parser.add_argument("-#", type=int, dest="capH_num", help="Number of capping hydrogen atoms")
    parser.add_argument("-s", type=int, dest="step_num", default=0, help="Step number in ONIOM opt log file")
    parser.add_argument("-qin", type=str, dest="qin_file", help="Charge qout file")
    parser.add_argument("-p", type=str, dest="map_file", help="Mapping file")
    parser.add_argument("-list", type=str, dest="atom_list_file", help="Atom list file")
    parser.add_argument("-c", type=str, dest="chg_comp_file", help="Charge comparison file")

    args = parser.parse_args()

    if len(sys.argv) == 1:
        usage()

    if args.h:
        help_doc()

    debug = args.d
    if args.q:
        debug = -1

    if debug >= 0:
        print(f"\nONIOMRESP: Utility that helps RESP charge fitting process of ONIOM calculation\n")

    if args.step_num < 0:
        if debug >= 0:
            print(f"\n Negative step number ({args.step_num}) obtained, the last geometry will be used.\n")
        args.step_num = 0

    if not args.g:
        print("Gaussian file is missing.\n\n")
        exit(1)

    oniomresp = ONIOMRESP()
    oniomresp.DEBUG = debug
    oniomresp.MODE = args.m
    oniomresp.G_FILE_NAME = args.g
    oniomresp.CapH_Num = args.capH_num
    oniomresp.Step_Num = args.step_num
    oniomresp.Map_File = args.map_file
    oniomresp.Charge_Comp_File = args.chg_comp_file
    oniomresp.Qin_File = args.qin_file
    oniomresp.Set_Mid = 1 if args.mid else 0
    oniomresp.HaveListFile = 1 if args.atom_list_file else 0
    oniomresp.AtomListFile = args.atom_list_file

    # Determine if input file is log or job file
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
    oniomresp.IS_LOG_FILE = is_logfile
    oniomresp.IS_JOB_FILE = 1 - is_logfile

    # Set output filenames based on mode and input file
    output_file = args.o
    if not output_file:
        base, ext = os.path.splitext(args.g)
        if oniomresp.MODE == 1:
            output_file = base + "_4ESP.gjf"
        elif oniomresp.MODE == 2:
            output_file = base + "_RESP.in"
        elif oniomresp.MODE == 3:
            output_file = base + "_NEWchg.gjf"
    oniomresp.OUTPUT_FILE = output_file

    if oniomresp.MODE == 3 and not args.qin_file:
        print("You seem want to assign RESP charge to your ONIOM file.\n")
        print("But you didn't tell me which one is your charge file by -qin flag.\n")
        print("Please try again using -qin to tell me which one is your charge file. Thanks.\n\n")
        exit(1)

    if oniomresp.MODE == 3 and not args.chg_comp_file:
        base, ext = os.path.splitext(args.g)
        oniomresp.Charge_Comp_File = base + "_CompCHG.txt"
        if debug >= 0:
            print(f"Charge comparison information will be written to file {oniomresp.Charge_Comp_File}.\n\n")

    if debug >= 0:
        print(f"File {oniomresp.OUTPUT_FILE} will be used as output file.\n\n")

    oniomresp.analyze()

    if debug >= 0:
        print(f"\nSuccessfully wrote output file.\n\n")
        print("\nONIOMRESP ends.\n\n")

if __name__ == "__main__":
    main()
