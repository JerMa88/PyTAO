import re
from .ESSfile import ESSfile

class EXTRACTCHARGE(ESSfile):
    def __init__(self):
        super().__init__()
        self.TYPE = "log"
        self.PROGRAM = "Gaussian"
        self.VERSION = None
        self.REVISION = None
        self.COMPILE = None
        self.COMPILEDATE = None
        self.CHARGE = None
        self.SCFDONE = None
        self.HIGHMODEL = None
        self.LOWREAL = None
        self.MEDMODLE = None
        self.LOWMID = None
        self.MEDMID = None
        self.ONIOMENERGY = None
        self.LOWREAL_MODEL = None
        self.DIPOLEX = None
        self.DIPOLEY = None
        self.DIPOLEZ = None
        self.DIPOLE = None
        self.ISTHREELAYER = None
        self.VERBOSE = 0
        self.ISNORMAL = 0
        self.CHARGETYPE = 1
        self.OUTPUTFILE = None
        self.GAUSSFILE = None

    def analyze(self, filename, spin="Alpha"):
        self.prepare(filename, spin)
        self.digest()

    def digest(self):
        natoms = 0
        charge_list = []
        current_atom_no = []
        current_atom_sym = []

        with open(self.GAUSSFILE, 'r') as f:
            lines = f.readlines()

        for line in lines:
            if "NAtoms=" in line:
                natoms = int(line.split()[1])
                break

        if natoms == 0:
            for i, line in enumerate(lines):
                if "Standard orientation:" in line or "Input orientation:" in line or "Z-Matrix orientation:" in line:
                    for j in range(i + 5, len(lines)):
                        if "--" in lines[j]:
                            break
                        natoms += 1
                    break

        if self.CHARGETYPE == 1:  # Mulliken
            for i, line in enumerate(lines):
                if "Mulliken atomic charges:" in line:
                    for j in range(i + 2, i + 2 + natoms):
                        parts = lines[j].split()
                        current_atom_no.append(int(parts[0]))
                        current_atom_sym.append(parts[1])
                        charge_list.append(float(parts[2]))
                    break
        elif self.CHARGETYPE == 2:  # APT
            for i, line in enumerate(lines):
                if "APT atomic charges:" in line:
                    for j in range(i + 2, i + 2 + natoms):
                        parts = lines[j].split()
                        current_atom_no.append(int(parts[0]))
                        current_atom_sym.append(parts[1])
                        charge_list.append(float(parts[2]))
                    break
        elif self.CHARGETYPE == 3:  # NPA
            for i, line in enumerate(lines):
                if "Summary of Natural Population Analysis:" in line:
                    for j in range(i + 6, i + 6 + natoms):
                        parts = lines[j].split()
                        current_atom_sym.append(parts[0])
                        current_atom_no.append(int(parts[1]))
                        charge_list.append(float(parts[2]))
                    break

        with open(self.OUTPUTFILE, 'w') as f:
            for i, charge in enumerate(charge_list):
                f.write(f" {charge:9.6f}")
                if (i + 1) % 8 == 0:
                    f.write("\n")
            f.write("\n")
