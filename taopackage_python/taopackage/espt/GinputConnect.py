import re
import math
from .ESSfile import ESSfile
# from .Glib import Glib

class GinputConnect(ESSfile):
    """
    Object to search for isolated atoms and atoms with multiple bonds in a Gaussian input file.
    """

    def __init__(self):
        """The object constructor."""
        super().__init__()
        
        self.PROGRAM = "GAUSSIAN"
        self.TYPE = "Input"

        # Link 0 & Route commands
        self.ROUTE = None
        self.KEYWORDS = []
        self.OUTPUTFILE = ""

        # Connectivity info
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
        self.EELEC = None  # SCF electronic energy
        self.MULTIPLICITY = None
        self.NATOMS = None
        
        self.HCHARGE = 0.0
        self.MCHARGE = 0.0
        self.LCHARGE = 0.0
        self.RCHARGE = 0.0

        self.XDIPOLECAL = 0.0
        self.YDIPOLECAL = 0.0
        self.ZDIPOLECAL = 0.0
        self.TOTDIPOLECAL = 0.0

        # 2D array to store connectivity table
        self.CONNECTTABLE = []
        
        # Store total connections number of each atom
        self.CONNECTBONDTABLE = []
        
        # Store number of connections of each atom from its connectivity line
        self.TOTALCONNECTIONSTABLE = []
        
        # Maximum bonds that we can handle
        self.MAXBONDS = 10
        
        # Threshold for connections numbers
        self.Cnumber = None
        
        # Flag to indicate if this atom is connected
        self.CONNECTEDFLAG = []

    def analyze(self, *args):
        """Set filename & spin then digest the file."""
        self.prepare(*args)
        self.digest()
        return

    def digest(self):
        debug = self.DEBUG
        isONIOM = 1
        
        structindicator = 0
        atomindex = 0
        ConnetTableIndicator = 0

        try:
            with open(self.FILENAME, 'r') as f:
                for line in f:
                    if structindicator == 0:
                        if re.search(r'^\s*-*\d+\s+\d+', line):
                            if debug >= 1:
                                print(line, end='')
                            structindicator = 1
                        continue
                    else:
                        if re.search(r'^\s*$', line):
                            break
                        
                        atomindex += 1
                        
                        match = re.search(r'^\s*([a-zA-Z]+)-([a-zA-Z0-9\*]+)-(-*\d+\.\d+)\s+(-*[01])\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+([HLMhlm])', line)
                        if match:
                            isONIOM = 1
                            
                            if self.DEBUG == 1:
                                print(f"{match.group(1)}\t{match.group(2)}\t{match.group(3)}\t{match.group(4)}\t{match.group(5)}\t{match.group(6)}\t{match.group(7)}\t{match.group(8)}\t{atomindex}")
                            
                            # Pad lists to use 1-based indexing like Perl
                            if atomindex == 1:
                                for lst in [self.ELEMENT, self.ATOMTYPE, self.PARTIALCHARG, self.MOVESYMBOL, self.LAYERLIST, self.ISLINKATOM, self.LINKATOMINFO, self.LINKEDATOMNUM]:
                                    lst.append(None)
                                self.CARTCOORD.extend([None]*3)

                            self.ELEMENT.append(match.group(1))
                            self.ATOMTYPE.append(match.group(2))
                            self.PARTIALCHARG.append(float(match.group(3)))
                            self.MOVESYMBOL.append(match.group(4))
                            self.CARTCOORD.extend([float(match.group(5)), float(match.group(6)), float(match.group(7))])
                            self.LAYERLIST.append(match.group(8))
                            self.ISLINKATOM.append(0)
                            
                            self.XDIPOLECAL += float(match.group(5)) * float(match.group(3)) * self.DEBYECONVER
                            self.YDIPOLECAL += float(match.group(6)) * float(match.group(3)) * self.DEBYECONVER
                            self.ZDIPOLECAL += float(match.group(7)) * float(match.group(3)) * self.DEBYECONVER

                            layer = match.group(8).upper()
                            if layer == "L": self.LCHARGE += float(match.group(3))
                            if layer == "H": self.HCHARGE += float(match.group(3))
                            if layer == "M": self.MCHARGE += float(match.group(3))
                            self.RCHARGE += float(match.group(3))

                            link_match = re.search(r'^\s*[a-zA-Z]+-[a-zA-Z0-9\*]+--*\d+\.\d+\s+-*[01]\s+-*\d+\.\d+\s+-*\d+\.\d+\s+-*\d+\.\d+\s+[HLMhlm]\s+([a-zA-Z]-\S+)\s+(\d+)', line)
                            if link_match:
                                self.ISLINKATOM[atomindex] = 1
                                self.LINKATOMINFO.append(link_match.group(1))
                                self.LINKEDATOMNUM.append(link_match.group(1))
                                if debug >= 1:
                                    print(f" Atom number {atomindex} is a link atom info({link_match.group(1)}).")
                        
                        elif re.search(r'^\s*[a-zA-Z]+\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)', line):
                            isONIOM = 0

        except IOError as e:
            raise SystemExit(f"Could not read {self.FILENAME}\n{e}")

        if isONIOM == 1:
            print("This is an ONIOM input file.")
        else:
            print("This is a non-ONIOM input file.")

        self.TOTDIPOLECAL = math.sqrt(self.XDIPOLECAL**2 + self.YDIPOLECAL**2 + self.ZDIPOLECAL**2)
        
        print(f"There are {atomindex} atoms.")
        
        # Initialize connectivity tables using 1-based indexing
        self.CONNECTBONDTABLE = [0] * (atomindex + 1)
        self.TOTALCONNECTIONSTABLE = [0] * (atomindex + 1)
        self.CONNECTEDFLAG = [0] * (atomindex + 1)
        self.CONNECTTABLE = [[0] * (self.MAXBONDS + 1) for _ in range(atomindex + 1)]

        try:
            with open(self.FILENAME, 'r') as f:
                structindicator = 0
                ConnetTableIndicator = 0
                for line in f:
                    if structindicator == 0:
                        if re.search(r'^\s*-*\d+\s+\d+', line):
                            structindicator = 1
                        continue
                    elif ConnetTableIndicator == 0:
                        if re.search(r'^\s*$', line):
                            ConnetTableIndicator = 1
                    elif re.search(r'^\s*$', line):
                        break
                    else:
                        currconnetline = line.split()
                        CurrLineElementNumber = len(currconnetline)
                        
                        if debug >= 4:
                            print(f"There are {CurrLineElementNumber} elements in current line. They are {' '.join(currconnetline)}")

                        if CurrLineElementNumber < 1:
                            print("There is no element found in current line.")
                            print(f"Current line is ({line})")
                            raise SystemExit("Encounter strange situation. \nExit.")
                        
                        elif CurrLineElementNumber < 2:
                            # Nothing to be done
                            pass
                        
                        elif CurrLineElementNumber % 2 == 0:
                            print(f"There are {CurrLineElementNumber} (even number) elements found in current line.")
                            print(f"Current line is ({line})")
                            raise SystemExit("Encounter strange situation. \nExit.")
                        
                        else:
                            curconnections = (CurrLineElementNumber - 1) // 2
                            curratom = int(currconnetline[0])
                            
                            if debug >= 5:
                                print(f"Process atom {curratom}.")
                            if debug >= 4:
                                print(f"Current atom {curratom} connects to {curconnections} atoms:", end='')

                            self.CONNECTBONDTABLE[curratom] += curconnections
                            self.TOTALCONNECTIONSTABLE[curratom] = curconnections
                            self.CONNECTEDFLAG[curratom] = 1
                            
                            for i in range(1, curconnections + 1):
                                connectedatom = int(currconnetline[2 * i - 1])
                                self.CONNECTTABLE[curratom][i] = connectedatom
                                self.CONNECTBONDTABLE[connectedatom] += 1
                                self.CONNECTEDFLAG[connectedatom] = 1
                                if debug >= 4:
                                    print(f"{connectedatom}  ", end='')
                            
                            if debug >= 4:
                                print()

        except IOError as e:
            raise SystemExit(f"Could not read {self.FILENAME}\n{e}")

        maxbonds = 0
        # Check for any isolated atoms
        for i in range(1, atomindex + 1):
            if self.CONNECTEDFLAG[i] == 0:
                print(f"Atom {i} is an isolated atom.")
            
            if maxbonds < self.CONNECTBONDTABLE[i]:
                maxbonds = self.CONNECTBONDTABLE[i]
        
        if self.Cnumber is not None and self.Cnumber >= 0:
            maxbonds = self.Cnumber

        # Find all the atoms with the most connections
        for i in range(1, atomindex + 1):
            if maxbonds <= self.CONNECTBONDTABLE[i]:
                curbonds = self.CONNECTBONDTABLE[i]
                atomWmaxbonds = i
                atomElenWmaxbonds = self.ELEMENT[i]
                print(f"Atom {atomWmaxbonds} ({atomElenWmaxbonds}) has {curbonds} connections.")

    def writecharges(self):
        """Write out total charge."""
        debug = self.DEBUG
        
        print(f"Total charge of real system is {self.RCHARGE:10.6f}.")
        print(f"Total charge of high layer is {self.HCHARGE:10.6f}.")
        print(f"Total charge of medium layer is {self.MCHARGE:10.6f}.")
        print(f"Total charge of low layer is {self.LCHARGE:10.6f}.")
        print(f"Total charge of high plus medium layer is {self.HCHARGE + self.MCHARGE:10.6f}.")