Python Library Documentation: module taopackage.parmlookup in taopackage

**NAME**
    taopackage.parmlookup

**DESCRIPTION**
    NAME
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

**DATA**
    **__all__** = []

**VERSION**
    2.0.0

**DATE**
    07-31-2025

**AUTHOR**
    Zerui Ma <jerryma@smu.edu>

**CREDITS**

    Peng Tao, for the TAO package and tasking me to translate the package from PERL into Python.
    Larry Wall, for the first postmodern computer language.
    Guido van Rossum, for an excellent programming language.

**FILE**
    /Users/zma/Documents/GitHub/TAO_LLM/taopackage_python/taopackage/parmlookup.py

