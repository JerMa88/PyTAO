Python Library Documentation: module taopackage.checkconnect in taopackage

**NAME**
    taopackage.checkconnect

**DESCRIPTION**
    NAME
        CHECKCONNECT - Searches for isolated atoms and atoms with multiple
        connections in an Gaussian ONIOM input file.

    SYNOPSIS
        python checkconnect.py [ -c number ] [ -d? (?:0~3) ] [ -g Gaussian_job_file_name ]
        [ -h ] [ -q ]

    DESCRIPTION
        This program looks through the connectivity table of the given Gaussian
        input file and searches for isolated atoms and atoms with multiple
        connections as sanity check for Gaussian ONIOM jobs.

    OPTIONS
        Command line option specifications are processed from left to right and
        may be specified more than once. If conflicting options are specified,
        later specifications override earlier ones.

        -c number       Any atoms with the same or more connections are printed.
                        If this option is not used, then all the atoms with the
                        most connections are printed.

        -d? (?:0~3)     Turn on debug printing. The printing level can be
                        controlled by a given number. The larger the number, the
                        more information will be printed when the program is
                        running.

        -g Gaussian_job_file_name
                        Gaussian ONIOM input file.

        -h
        --help          Print full CHECKCONNECT documentation via perldoc.
                        Cannot be used with other options.

        -q              Run in quiet mode and do not print progress messages.

    EXAMPLES
        python checkconnect.py
            Called without any parameters, CHECKCONNECT will display usage
            information. If -h or --help is passed, then the full CHECKCONNECT
            documentation is displayed via perldoc.

        python checkconnect.py -g foo.gjf
            CHECKCONNECT reads foo.gif, then finds any isolated atoms and atoms
            with the most connections.

        python checkconnect.py -g foo.gjf -c 5
            CHECKCONNECT reads foo.gif, then finds any isolated atoms and atoms
            with connections equal to or larger than 5.

    NOTES
        CHECKCONNECT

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
    /Users/zma/Documents/GitHub/TAO_LLM/taopackage_python/taopackage/checkconnect.py

