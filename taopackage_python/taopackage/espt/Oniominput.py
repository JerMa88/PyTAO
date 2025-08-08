import re
import math
from .ESSfile import ESSfile
# from .Glib import Glib

class Oniominput(ESSfile):
    """
    Oniominput object to create Gaussian input file.
    """

    def __init__(self):
        """The object constructor."""
        super().__init__()
        self.TYPE = "log"
        self.PROGRAM = "Gaussian"
        self.VERSION = None
        self.REVISION = None
        self.COMPILE = None
        self.COMPILEDATE = None
        self.LINK0 = []
        self.KEYWORDS = []
        self.ROUTE = None
        self.CPUTIME = None
        self.FUNCTIONAL = None
        self.NPRIMITIVE = None
        self.NCARTESIAN = None
        self.OPTIMIZED = None
        self.RUNTIME = None
        self.BASISLABELS = []
        self.C = []
        self.CHARGE = None
        self.ETHERM = None
        self.EELEC = []
        self.EIGEN = []
        self.EINFO = "E(elec)"
        self.ENERGY = None
        self.EZPE = None
        self.GSOLV = None
        self.GTHERM = None
        self.HOMO = None
        self.HTHERM = None
        self.MOSYMM = []
        self.MULTIPLICITY = None
        self.SADDLEPOINT = None
        self.OCC = []
        self.PG = []
        self.S = []
        self.SSQUARED = []
        self.LOWMODEL = None
        self.HIGHMODEL = None
        self.LOWREAL = None
        self.ONIOMENERGY = None
        self.LOWREAL_MODEL = None
        self.DIPOLEX = None
        self.DIPOLEY = None
        self.DIPOLEZ = None
        self.DIPOLE = None
        self.GJFTEMPLATE = None
        self.OPT = 0
        self.STRUCTURE = 0
        self.STRUCTUREFILE = None
        self.MOVEFLAG = 0
        self.VERBOSE = 0
        self.TEMPLATEINPUT = 0
        self.GJFINPUT = None
        self.GJFOUTPUT = None
        self.STRUCTURENUMBER = 0

    def analyze(self, *args):
        self.digest()

    def digest(self):
        print(f"Gaussian out file is {self.FILENAME}")
        print(f"Gaussian oniom input file {self.GJFINPUT} is used as template input file.")
        print(f"Gaussian oniom new input file is {self.GJFOUTPUT}.")

        if self.STRUCTURENUMBER != 0:
            print(f"Structure No. {self.STRUCTURENUMBER} will be taken from log file.")
        else:
            print(f"The last structure will be taken from log file {self.FILENAME}.")

        totalstructure = 0
        NAtoms = 0
        try:
            with open(self.FILENAME, 'r') as logfile:
                for line in logfile:
                    if not line.strip():
                        continue
                    if re.search(r'^\s+NAtoms=\s*(\d+)', line):
                        NAtoms = int(re.search(r'^\s+NAtoms=\s*(\d+)', line).group(1))
                    if re.search(r'(^\s*Z-Matrix\s+orientation:)|(^\s*Standard\s+orientation:)|(^\s*Input\s+orientation:)', line):
                        totalstructure += 1
        except IOError as e:
            raise SystemExit(f"Could not read {self.FILENAME}\n{e}")

        print(f"There are {NAtoms} atoms in LOG file.")
        print(f"There are {totalstructure} structures in {self.FILENAME}.")

        if self.STRUCTURENUMBER == 0:
            self.STRUCTURENUMBER = totalstructure

        if self.STRUCTURENUMBER > totalstructure:
            print(f"There are {totalstructure} of structures in the log file.")
            print(f"You asked No. {self.STRUCTURENUMBER} of structures!")
            raise SystemExit("Please double check!")

        atomindex = 0
        structindicator = 0
        try:
            with open(self.GJFINPUT, 'r') as inputfile:
                for line in inputfile:
                    if structindicator == 0:
                        if re.search(r'^\s*-*\d+\s+\d+', line):
                            structindicator = 1
                        continue
                    else:
                        if not line.strip():
                            break
                        atomindex += 1
        except IOError as e:
            raise SystemExit(f"Could not read {self.GJFINPUT}\n{e}")

        print(f"There are {atomindex} atoms in template input file.")

        if atomindex != NAtoms:
            print(f"There are {NAtoms} atoms in log file, and {atomindex} atoms in template input file.")
            print("They are not equal. Please double check! ")
            raise SystemExit

        if self.VERBOSE == 1:
            print(f"Open gaussian log file  {self.FILENAME} for processing... ")
            print(f"Open template gaussian input file {self.GJFINPUT}  for processing... ")
            print(f"Open output gaussian input file {self.GJFOUTPUT} for writing... ")

        try:
            with open(self.FILENAME, 'r') as logfile, \
                 open(self.GJFINPUT, 'r') as inputfile, \
                 open(self.GJFOUTPUT, 'w') as outputgjffile:

                for line in inputfile:
                    outputgjffile.write(line)
                    if re.search(r'^\s*-*\d+\s+\d+', line):
                        break

                structureindex = 0
                log_lines = logfile.readlines()
                log_iter = iter(log_lines)

                for line in log_iter:
                    if re.search(r'(^\s*Z-Matrix\s+orientation:)|(^\s*Standard\s+orientation:)|(^\s*Input\s+orientation:)', line):
                        structureindex += 1
                        if structureindex > self.STRUCTURENUMBER:
                            break
                        if structureindex < self.STRUCTURENUMBER:
                            for _ in range(NAtoms + 4):
                                try:
                                    next(log_iter)
                                except StopIteration:
                                    break
                            continue
                        else:
                            for _ in range(4):
                                line = next(log_iter)
                                if not re.search(r'^\s+-+', line) and "Center" not in line and "Number" not in line:
                                    print(f"Line({line.strip()})")
                                    print("Gaussian log format may change. Pay attention to output structure(s).")

                            for i in range(1, NAtoms + 1):
                                log_line = next(log_iter)
                                match = re.search(r'^\s+.+\s+(\d+)\s+\d+\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)', log_line)
                                if match:
                                    logatom, currentX, currentY, currentZ = match.groups()
                                    input_line = next(inputfile)
                                    
                                    new_line = re.sub(r'\s(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+', f' {currentX}     {currentY}     {currentZ}    ', input_line)
                                    outputgjffile.write(new_line)

                                    gjf_match = re.search(r'^\s*([a-zA-Z]+)', new_line)
                                    if gjf_match:
                                        gjfatom = gjf_match.group(1)
                                        logatomsymbol = self.atom_convert(int(logatom))
                                        if logatomsymbol.upper() != gjfatom.upper():
                                            print(f"Atom {i} in LOG file is {logatomsymbol}, but {gjfatom} in template Gaussian input file.")
                                            print("Please double check.")
                                            raise SystemExit
                
                for line in inputfile:
                    outputgjffile.write(line)

        except IOError as e:
            raise SystemExit(f"File operation failed: {e}")