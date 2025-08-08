import re
import math
from .ESSfile import ESSfile
# from .Glib import Glib

class ONIOMLog(ESSfile):
    """
    ONIOMLog object to treat Gaussian log file.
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
        self.LOWMODEL = None
        self.HIGHMODEL = None
        self.LOWREAL = None
        self.MEDMODEL = None
        self.LOWMID = None
        self.MEDMID = None
        self.ONIOMENERGY = None
        self.LOWREAL_MODEL = None
        self.GJFTEMPLATE = None
        self.OPT = 0
        self.STRUCTURE = 0
        self.STRUCTUREFILE = None
        self.MOVEFLAG = 0
        self.VERBOSE = 0
        self.TEMPLATEINPUT = 0
        self.ISNORMAL = 0

    def analyze(self, filename, debug_level):
        """
        Set filename & spin then digest the file.
        """
        self.FILENAME = filename
        self.DEBUG = debug_level
        self.digest()

    def digest(self):
        """
        For items with multiple occurances, the last value is reported
        """
        debug = self.DEBUG
        infocontrol = 1

        if debug >= infocontrol:
            print(f"Gaussian out file is {self.FILENAME}")

        self.ISNORMAL = 0

        try:
            with open(self.FILENAME, 'r') as logfile:
                lines = logfile.readlines()
        except IOError as e:
            raise SystemExit(f"Could not read {self.FILENAME}\n{e}")

        NAtoms = 0
        for i, line in enumerate(lines):
            if not line.strip():
                continue

            if re.search(r'^\s+NAtoms=\s*(\d+)', line):
                NAtoms = int(re.search(r'^\s+NAtoms=\s*(\d+)', line).group(1))
            elif re.search(r'^\s+ONIOM:\s+gridpoint\s+1\s+method:\s+low\s+system:\s+model\s+energy:\s+(.+)', line):
                self.LOWMODEL = float(re.search(r'^\s+ONIOM:\s+gridpoint\s+1\s+method:\s+low\s+system:\s+model\s+energy:\s+(.+)', line).group(1))
            elif re.search(r'^\s+ONIOM:\s+gridpoint\s+2\s+method:\s+high\s+system:\s+model\s+energy:\s+(.+)', line):
                self.HIGHMODEL = float(re.search(r'^\s+ONIOM:\s+gridpoint\s+2\s+method:\s+high\s+system:\s+model\s+energy:\s+(.+)', line).group(1))
            elif re.search(r'^\s+ONIOM:\s+gridpoint\s+3\s+method:\s+low\s+system:\s+real\s+energy:\s+(.+)', line):
                self.LOWREAL = float(re.search(r'^\s+ONIOM:\s+gridpoint\s+3\s+method:\s+low\s+system:\s+real\s+energy:\s+(.+)', line).group(1))
                if self.LOWMODEL is not None:
                    self.LOWREAL_MODEL = self.LOWREAL - self.LOWMODEL
                self.ISTHREELAYER = 0
            elif re.search(r'^\s+ONIOM:\s+gridpoint\s+2\s+method:\s+med\s+system:\s+model\s+energy:\s+(.+)', line):
                self.MEDMODEL = float(re.search(r'^\s+ONIOM:\s+gridpoint\s+2\s+method:\s+med\s+system:\s+model\s+energy:\s+(.+)', line).group(1))
            elif re.search(r'^\s+ONIOM:\s+gridpoint\s+3\s+method:\s+low\s+system:\s+mid\s+energy:\s+(.+)', line):
                self.LOWMID = float(re.search(r'^\s+ONIOM:\s+gridpoint\s+3\s+method:\s+low\s+system:\s+mid\s+energy:\s+(.+)', line).group(1))
            elif re.search(r'^\s+ONIOM:\s+gridpoint\s+4\s+method:\s+high\s+system:\s+model\s+energy:\s+(.+)', line):
                self.HIGHMODEL = float(re.search(r'^\s+ONIOM:\s+gridpoint\s+4\s+method:\s+high\s+system:\s+model\s+energy:\s+(.+)', line).group(1))
            elif re.search(r'^\s+ONIOM:\s+gridpoint\s+5\s+method:\s+med\s+system:\s+mid\s+energy:\s+(.+)', line):
                self.MEDMID = float(re.search(r'^\s+ONIOM:\s+gridpoint\s+5\s+method:\s+med\s+system:\s+mid\s+energy:\s+(.+)', line).group(1))
            elif re.search(r'^\s+ONIOM:\s+gridpoint\s+6\s+method:\s+low\s+system:\s+real\s+energy:\s+(.+)', line):
                self.LOWREAL = float(re.search(r'^\s+ONIOM:\s+gridpoint\s+6\s+method:\s+low\s+system:\s+real\s+energy:\s+(.+)', line).group(1))
                self.ISTHREELAYER = 1
            elif re.search(r'^\s+ONIOM:\s+extrapolated\s+energy\s+=(.+)', line):
                self.ONIOMENERGY = float(re.search(r'^\s+ONIOM:\s+extrapolated\s+energy\s+=(.+)', line).group(1))
            elif re.search(r'^\s+ONIOM:\s+Dipole\s+moment\s+\(Debye\):', line):
                if i + 1 < len(lines):
                    match = re.search(r'^\s+X=\s+(.+)\s+Y=\s+(.+)\s+Z=\s+(.+)\s+Tot=\s+(.+)', lines[i+1])
                    if match:
                        self.DIPOLEX, self.DIPOLEY, self.DIPOLEZ, self.DIPOLE = map(float, match.groups())
            elif re.search(r'^\s+Normal\s+termination', line):
                self.ISNORMAL = 1

        if self.ISTHREELAYER == 0:
            if debug >= infocontrol:
                print("Final ONIOM energy Report for two layer ONIOM calculation(Hartree):\n")
                print(f"High Level Model:\t{self.HIGHMODEL}")
                print(f"Low  Level Model:\t{self.LOWMODEL}")
                print(f"Low  Level Real :\t{self.LOWREAL}")
                print(f"Low  Level Real-Model :\t{self.LOWREAL_MODEL}\n")
                print(f"ONIOM Energy :\t{self.ONIOMENERGY}\n")
                if self.DIPOLEX is not None:
                    print(f"Dipole moment on X :\t{self.DIPOLEX}")
                    print(f"Dipole moment on Y :\t{self.DIPOLEY}")
                    print(f"Dipole moment on Z :\t{self.DIPOLEZ}")
                    print(f"Dipole moment (Total):\t{self.DIPOLE}\n\n")
        else:
            if debug >= infocontrol:
                print("Final ONIOM energy Report for three layer ONIOM calculation(Hartree):\n")
                print(f"Low  Level Model:\t{self.LOWMODEL}")
                print(f"Med  Level Model:\t{self.MEDMODEL}")
                print(f"Low  Level Mid:\t\t{self.LOWMID}")
                print(f"High Level Model:\t{self.HIGHMODEL}")
                print(f"Med  Level Mid:\t\t{self.MEDMID}")
                print(f"Low  Level Real :\t{self.LOWREAL}")
                print(f"ONIOM Energy :\t{self.ONIOMENERGY}\n")
                if self.DIPOLEX is not None:
                    print(f"Dipole moment on X :\t{self.DIPOLEX}")
                    print(f"Dipole moment on Y :\t{self.DIPOLEY}")
                    print(f"Dipole moment on Z :\t{self.DIPOLEZ}")
                    print(f"Dipole moment (Total):\t{self.DIPOLE}\n\n")

        if self.ISNORMAL == 0:
            if debug >= 0:
                print(f"Attention: this Gaussian calculation {self.FILENAME} did not terminate normally!")