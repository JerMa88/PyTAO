import re
import math
from .ESSfile import ESSfile

class GinputOniom(ESSfile):
    def __init__(self):
        super().__init__()
        self.PROGRAM = "GAUSSIAN"
        self.TYPE = "Input"
        self.ROUTE = None
        self.KEYWORDS = []
        self.OUTPUTFILE = ""
        self.ATOMLIST = []
        self.RESIDUE = []
        self.RESIDUENUM = []
        self.ATOMTYPE = []
        self.LAYERLIST = []
        self.MOVESYMBOL = []
        self.ELEMENTNUM = []
        self.ISLINKATOM = []
        self.LINKATOMTYPE = []
        self.LINKATOMINFO = []
        self.LINKEDATOMNUM = []
        self.ELEMENT = []
        self.PARTIALCHARG = []
        self.CARTCOORD = []
        self.ATOMDEFINE = []
        self.MISSPARMBONDLIST = []
        self.MISSPARMANGLELIST = []
        self.CHARGE = None
        self.EELEC = None
        self.MULTIPLICITY = None
        self.NATOMS = 0
        self.HCHARGE = 0.0
        self.MCHARGE = 0.0
        self.LCHARGE = 0.0
        self.RCHARGE = 0.0
        self.XDIPOLECAL = 0.0
        self.YDIPOLECAL = 0.0
        self.ZDIPOLECAL = 0.0
        self.TOTDIPOLECAL = 0.0
        self.RAW = 0

    def analyze(self, filename, spin="Alpha"):
        self.prepare(filename, spin)
        self.digest()

    def digest(self):
        struct_indicator = 0
        atom_index = 0

        with open(self.FILENAME, 'r') as f:
            lines = f.readlines()

        for line in lines:
            if not struct_indicator:
                if re.match(r"^\s*-*\d+\s+\d+", line):
                    struct_indicator = 1
                continue
            else:
                if not line.strip():
                    break
                atom_index += 1
                match = re.match(r"^\s+([a-zA-Z]{1,2})-([a-zA-Z0-9]{1,2})-(-*\d+\.\d+)\s+(-*[01])\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+([HLMhlm])", line)
                if match:
                    elem, atype, pcharge, move, x, y, z, layer = match.groups()
                    self.ELEMENT.append(elem)
                    self.ATOMTYPE.append(atype)
                    pcharge = float(pcharge)
                    self.PARTIALCHARG.append(pcharge)
                    self.MOVESYMBOL.append(int(move))
                    x, y, z = float(x), float(y), float(z)
                    self.CARTCOORD.extend([x, y, z])
                    self.LAYERLIST.append(layer)
                    self.ISLINKATOM.append(0)

                    self.XDIPOLECAL += x * pcharge * self.DEBYECONVER
                    self.YDIPOLECAL += y * pcharge * self.DEBYECONVER
                    self.ZDIPOLECAL += z * pcharge * self.DEBYECONVER

                    if layer.upper() == 'L':
                        self.LCHARGE += pcharge
                    elif layer.upper() == 'H':
                        self.HCHARGE += pcharge
                    elif layer.upper() == 'M':
                        self.MCHARGE += pcharge
                    self.RCHARGE += pcharge

                    link_match = re.search(r"\s+([a-zA-Z]-\S+)\s+(\d+)", line)
                    if link_match:
                        self.ISLINKATOM[-1] = 1
                        self.LINKATOMINFO.append(link_match.group(1))
                        self.LINKEDATOMNUM.append(int(link_match.group(2)))

        self.NATOMS = atom_index
        self.TOTDIPOLECAL = math.sqrt(self.XDIPOLECAL**2 + self.YDIPOLECAL**2 + self.ZDIPOLECAL**2)

    def write_charges(self):
        if self.RAW == 0:
            print(f"Total charge of real system is {self.RCHARGE:10.6f}.")
            print(f"Total charge of high layer is {self.HCHARGE:10.6f}.")
            print(f"Total charge of medium layer is {self.MCHARGE:10.6f}.")
            print(f"Total charge of low layer is {self.LCHARGE:10.6f}.")
            print(f"Total charge of high plus medium layer is {self.HCHARGE + self.MCHARGE:10.6f}.")
        else:
            print(f"Total charge of real system is {self.RCHARGE}")
            print(f"Total charge of high layer is {self.HCHARGE}")
            print(f"Total charge of medium layer is {self.MCHARGE}")
            print(f"Total charge of low layer is {self.LCHARGE}")
            print(f"Total charge of high plus medium layer is {self.HCHARGE + self.MCHARGE}")

    def dipole_moment(self):
        if self.RAW == 0:
            print(f"\nDipole moment (Debye) (X, Y, Z) is \n({self.XDIPOLECAL:15.4f}, {self.YDIPOLECAL:15.4f}, {self.ZDIPOLECAL:15.4f}).")
            print(f"Total Dipole moment (Debye) is {self.TOTDIPOLECAL:15.4f}.")
        else:
            print(f"\nDipole moment (X, Y, Z) is \n({self.XDIPOLECAL}, {self.YDIPOLECAL}, {self.ZDIPOLECAL}).")
            print(f"Total Dipole moment is {self.TOTDIPOLECAL}")
