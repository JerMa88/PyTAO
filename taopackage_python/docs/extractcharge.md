Python Library Documentation: module taopackage.extractcharge in taopackage

**NAME**
    taopackage.extractcharge

**DESCRIPTION**
    NAME
        EXTRACTCHARGE - Extracts extracts atomic charges from a Gaussian log
        file and save them to a file in RESP format.

    SYNOPSIS
        python extractcharge.py [ -c? (?:1~3) ] [ -d? (?:0~3) ] [ -g filename ] [ -h ] [
        -o filename ] [ -q ]

    DESCRIPTION
        This program is an extraction tool for Gaussian output files. Its main
        purpose is to extract the charges of specified atoms from a Gaussian log
        file.

    OPTIONS
        Command line option specifications are processed from left to right and
        may be specified more than once. If conflicting options are specified,
        later specifications override earlier ones.

        -c? (?:1~3)     Type of charges that will be extracted from the given
                        Gaussian log file. Currently available charge types: 1
                        for Mulliken charges, 2 for atomic polar tensor (APT)
                        charges, 3 for natural population analysis (NPA)
                        charges. Default is Mulliken charges.

        -d? (?:0~3)     Turn on debug printing. The printing level can be
                        controlled by a given number. The larger the number, the
                        more information will be printed when program is
                        running.

        -g filename     Guassian log file from which the charges will be
                        extracted.

        -h
        --help          Print usage information. Cannot be used with other
                        options.

        -o filename     Output file which will contain extracted charges in the
                        following format:

                          0.494560 -0.595262  0.442097  0.071576  0.220557 -0.114917 -0.521308  0.235333
                          0.084777 -0.048257

                        Default file name is Chargefile.dat

        -q              Run in quiet mode and do not print progress messages.

    EXAMPLES
        python extractcharge.py
            Called with no parameters at all, EXTRACTCHARGE will display usage
            information. If -h or --help is passed, then the full EXTRACTCHARGE
            documentation is displayed via perldoc.

        python extractcharge.py -c3 -g foo.log -o foo.qout
            EXTRACTCHARGE extracts NPA charges from foo.log file and writes them
            to foo.qout.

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
    /Users/zma/Documents/GitHub/TAO_LLM/taopackage_python/taopackage/extractcharge.py

