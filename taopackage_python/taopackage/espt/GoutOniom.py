import re
import math
from .ESSfile import ESSfile
# from .Glib import Glib
from .AMBERPARM import AMBERPARM

def bond_match(bond1atm1, bond1atm2, bond2atm1, bond2atm2):
    """Subroutine to compare if two bonds are the same."""
    ucbond1atm1 = bond1atm1.upper()
    ucbond1atm2 = bond1atm2.upper()
    ucbond2atm1 = bond2atm1.upper()
    ucbond2atm2 = bond2atm2.upper()

    if (ucbond1atm1 == ucbond2atm1 and ucbond1atm2 == ucbond2atm2):
        return True
    if (ucbond1atm1 == ucbond2atm2 and ucbond1atm2 == ucbond2atm1):
        return True
    return False

def angle_match(angle1atm1, angle1atm2, angle1atm3, angle2atm1, angle2atm2, angle2atm3):
    """Subroutine to compare if two bond angles are the same."""
    ucangle1atm1 = angle1atm1.upper()
    ucangle1atm2 = angle1atm2.upper()
    ucangle1atm3 = angle1atm3.upper()
    ucangle2atm1 = angle2atm1.upper()
    ucangle2atm2 = angle2atm2.upper()
    ucangle2atm3 = angle2atm3.upper()

    if ucangle1atm2 == ucangle2atm2:
        if (ucangle1atm1 == ucangle2atm1 and ucangle1atm3 == ucangle2atm3):
            return True
        if (ucangle1atm1 == ucangle2atm3 and ucangle1atm3 == ucangle2atm1):
            return True
    return False

class GoutOniom(ESSfile):
    """
    Read in ONIOM gaussian log file for parameters look up.
    Information obtained includes input stream (atom list with atom type), link
    atom type, missing paramters list.
    """

    def __init__(self):
        """The object constructor."""
        super().__init__()
        self.PROGRAM = "GAUSSIAN"
        self.TYPE = "Log"
        self.ROUTE = None
        self.KEYWORDS = []
        self.OUTPUTFILE = ""

        # molecular info - using 1-based indexing like Perl
        self.ATOMLIST = [None]
        self.RESIDUE = [None]
        self.ATOMTYPE = [None]
        self.LAYERLIST = [None]
        self.ELEMENTNUM = [None]
        self.ISLINKATOM = [None]
        self.LINKATOMTYPE = [None]
        self.ELEMENT = [None]
        self.PARTIALCHARG = [None]
        self.CARTCOORD = [None] * 3 # Will be flattened
        self.ATOMDEFINE = [None]
        self.MISSPARMBONDLIST = []
        self.MISSPARMANGLELIST = []

        self.FOUNDSTRETCHL1 = []
        self.FOUNDSTRETCHL2 = []
        self.FOUNDSTRETCHPARML1 = []
        self.FOUNDSTRETCHPARML2 = []
        self.FOUNDSTRETCHNUM = None

        self.FOUNDSTRETCHL1REDUCE = []
        self.FOUNDSTRETCHL2REDUCE = []
        self.FOUNDSTRETCHPARML1REDUCE = []
        self.FOUNDSTRETCHPARML2REDUCE = []
        self.FOUNDSTRETCHNUMREDUCE = None
        
        self.FOUNDBENDL1 = []
        self.FOUNDBENDL2 = []
        self.FOUNDBENDL3 = []
        self.FOUNDBENDPARML1 = []
        self.FOUNDBENDPARML2 = []
        self.FOUNDBENDNUM = None

        self.FOUNDBENDL1REDUCE = []
        self.FOUNDBENDL2REDUCE = []
        self.FOUNDBENDL3REDUCE = []
        self.FOUNDBENDPARML1REDUCE = []
        self.FOUNDBENDPARML2REDUCE = []
        self.FOUNDBENDNUMREDUCE = None

        self.MISSPARMBONDNUM = 0
        self.MISSPARMANGLENUM = 0
      
        self.CHARGE = None
        self.EELEC = None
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

        self.RAW = 0
        self.PARMLOOKUP = 0

    def analyze(self, *args):
        self.prepare(*args)
        self.digest()

    def digest(self):
        debug = self.DEBUG
        if debug >= 1:
            print(f"Open {self.FILENAME} file for process.")

        try:
            with open(self.FILENAME, 'r') as f:
                lines = f.readlines()
        except IOError as e:
            raise SystemExit(f"Could not read {self.FILENAME}\n{e}")

        line1 = ""
        line2 = ""
        start_index = -1

        # Find the start of the atom list
        for i, templine in enumerate(lines):
            line1 = line2
            line2 = templine
            if (re.search(r'^\s*Charge\s+=\s+-*\d+\s+Multiplicity', line1) and 
                not re.search(r'^\s*Charge\s+=\s+-*\d+\s+Multiplicity', line2)):
                if debug >= 1:
                    print(f"Start reading atom list from Gaussian output file {self.FILENAME} \nat line:\n{line2}", end='')
                start_index = i
                break
        
        # Process atom list
        if start_index != -1:
            counter = 1
            for i in range(start_index, len(lines)):
                line1 = lines[i]
                if re.search(r'^\s*$', line1):
                    break

                match = re.search(r'\s*([a-zA-Z]+)-([a-zA-Z0-9\*]+)-(-*\d*\.\d*)\s+-*\d\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+([HMLhml])', line1)
                if match:
                    name, type, charge_str, x_str, y_str, z_str, layer = match.groups()
                    charge, x, y, z = float(charge_str), float(x_str), float(y_str), float(z_str)

                    self.ATOMLIST.append(name)
                    self.ATOMTYPE.append(type)
                    self.LAYERLIST.append(layer)
                    self.ISLINKATOM.append(0)

                    if debug >= 1:
                        print(f"Reading atom number {counter}: Name ({name}), type ({type}), layer ({layer}).")

                    if layer.upper() == "L": self.LCHARGE += charge
                    if layer.upper() == "H": self.HCHARGE += charge
                    if layer.upper() == "M": self.MCHARGE += charge
                    self.RCHARGE += charge
                    self.XDIPOLECAL += x * charge * self.DEBYECONVER
                    self.YDIPOLECAL += y * charge * self.DEBYECONVER
                    self.ZDIPOLECAL += z * charge * self.DEBYECONVER

                    link_match = re.search(r'\s+[HMLhml]\s+([a-zA-Z])-(\S+)', line1)
                    if link_match:
                        self.ISLINKATOM[counter] = 1
                        self.LINKATOMTYPE.append(link_match.group(2))
                        if debug >= 1:
                            print(f" Atom number {counter} is a link atom ({link_match.group(1)}), and has type ({link_match.group(2)}).")
                    else:
                        self.LINKATOMTYPE.append(None) # Keep list in sync

                    counter += 1
            
            self.NATOMS = counter - 1
            if debug >= 1:
                print(f"There are {self.NATOMS} atoms in gaussian output file {self.FILENAME}.")

        self.TOTDIPOLECAL = math.sqrt(self.XDIPOLECAL**2 + self.YDIPOLECAL**2 + self.ZDIPOLECAL**2)

        # Process for missing parameters
        missbondcounter = 0
        missanglecounter = 0
        for line in lines:
            bond_match = re.search(r'\s+Bondstretch\s+undefined\s+between\s+atoms\s+(\d+)\s+(\d+)', line)
            if bond_match:
                self.MISSPARMBONDLIST.extend([int(bond_match.group(1)), int(bond_match.group(2))])
                missbondcounter += 1
                if debug >= 1:
                    print(f"Bond stretch parameter is missing between atom {bond_match.group(1)} and {bond_match.group(2)}.")

            angle_match = re.search(r'\s+Angle\s+bend\s+undefined\s+between\s+atoms\s+(\d+)\s+(\d+)\s+(\d+)', line)
            if angle_match:
                self.MISSPARMANGLELIST.extend([int(angle_match.group(1)), int(angle_match.group(2)), int(angle_match.group(3))])
                missanglecounter += 1
                if debug >= 1:
                    print(f"Bend parameter is missing for bond angle defined by atom {angle_match.group(1)}, {angle_match.group(2)} and {angle_match.group(3)}.")

        self.MISSPARMBONDNUM = missbondcounter
        self.MISSPARMANGLENUM = missanglecounter

        if self.PARMLOOKUP == 1 and debug >= 0:
            print(f"\nThere are {missbondcounter} bond stretch parameters missing, and {missanglecounter} bond angle bend missing.")

    def lookup_parms(self):
        debug = self.DEBUG
        amberparmdum = AMBERPARM()
        foundstrechnum = 0
        foundbendnum = 0

        if debug >= 1:
            print("Now look up missing bond stretch parameters...")
        for i in range(self.MISSPARMBONDNUM):
            atomnum1 = self.MISSPARMBONDLIST[2*i]
            atomnum2 = self.MISSPARMBONDLIST[2*i+1]
            atomtyp1_orig = self.ATOMTYPE[atomnum1]
            atomtyp2_orig = self.ATOMTYPE[atomnum2]

            if debug >= 1:
                print(f"Looking up bond stetech for atom {atomnum1} ({atomtyp1_orig}) and {atomnum2} ({atomtyp2_orig}).")
            curparm = amberparmdum.bond_stretch_lookup(atomtyp1_orig, atomtyp2_orig, debug)
            self.FOUNDSTRETCHL1.append(atomtyp1_orig)
            self.FOUNDSTRETCHL2.append(atomtyp2_orig)
            self.FOUNDSTRETCHPARML1.append(curparm[0])
            self.FOUNDSTRETCHPARML2.append(curparm[1])
            foundstrechnum += 1

            if self.ISLINKATOM[atomnum1] == 1:
                atomtyp1 = self.LINKATOMTYPE[atomnum1]
                if debug >= 1:
                    print(f"Looking up bond stretch for link atom {atomnum1} ({atomtyp1}) and {atomnum2} ({atomtyp2_orig}).")
                curparm = amberparmdum.bond_stretch_lookup(atomtyp1, atomtyp2_orig, debug)
                self.FOUNDSTRETCHL1.append(atomtyp1)
                self.FOUNDSTRETCHL2.append(atomtyp2_orig)
                self.FOUNDSTRETCHPARML1.append(curparm[0])
                self.FOUNDSTRETCHPARML2.append(curparm[1])
                foundstrechnum += 1

            if self.ISLINKATOM[atomnum2] == 1:
                atomtyp2 = self.LINKATOMTYPE[atomnum2]
                atomtyp1 = self.ATOMTYPE[atomnum1] # Reset to original or linked version if both are links
                if self.ISLINKATOM[atomnum1] == 1: atomtyp1 = self.LINKATOMTYPE[atomnum1]
                if debug >= 1:
                    print(f"Looking up bond stretch for atom {atomnum1} ({atomtyp1}) and link atom {atomnum2} ({atomtyp2}).")
                curparm = amberparmdum.bond_stretch_lookup(atomtyp1, atomtyp2, debug)
                self.FOUNDSTRETCHL1.append(atomtyp1)
                self.FOUNDSTRETCHL2.append(atomtyp2)
                self.FOUNDSTRETCHPARML1.append(curparm[0])
                self.FOUNDSTRETCHPARML2.append(curparm[1])
                foundstrechnum += 1

        self.FOUNDSTRETCHNUM = foundstrechnum
        if debug >= 0:
            print(f"\nThere are {foundstrechnum} bond stretch parameter processed before reduction.")

        if debug >= 1:
            print("Now look up missing bond angle bend parameters...")
        for i in range(self.MISSPARMANGLENUM):
            atomnum1 = self.MISSPARMANGLELIST[3*i]
            atomnum2 = self.MISSPARMANGLELIST[3*i+1]
            atomnum3 = self.MISSPARMANGLELIST[3*i+2]
            atomtyp1_orig = self.ATOMTYPE[atomnum1]
            atomtyp2_orig = self.ATOMTYPE[atomnum2]
            atomtyp3_orig = self.ATOMTYPE[atomnum3]

            if debug >= 1:
                print(f"Looking up bond angle bend for atom {atomnum1} ({atomtyp1_orig}), {atomnum2} ({atomtyp2_orig}) and {atomnum3} ({atomtyp3_orig}).")
            curparm = amberparmdum.bond_bend_lookup(atomtyp1_orig, atomtyp2_orig, atomtyp3_orig, debug)
            self.FOUNDBENDL1.append(atomtyp1_orig)
            self.FOUNDBENDL2.append(atomtyp2_orig)
            self.FOUNDBENDL3.append(atomtyp3_orig)
            self.FOUNDBENDPARML1.append(curparm[0])
            self.FOUNDBENDPARML2.append(curparm[1])
            foundbendnum += 1

            if self.ISLINKATOM[atomnum1] == 1:
                atomtyp1 = self.LINKATOMTYPE[atomnum1]
                if debug >= 1:
                    print(f"Looking up bond angle bend for atom {atomnum1} ({atomtyp1}), {atomnum2} ({atomtyp2_orig}) and {atomnum3} ({atomtyp3_orig}).")
                curparm = amberparmdum.bond_bend_lookup(atomtyp1, atomtyp2_orig, atomtyp3_orig, debug)
                self.FOUNDBENDL1.append(atomtyp1)
                self.FOUNDBENDL2.append(atomtyp2_orig)
                self.FOUNDBENDL3.append(atomtyp3_orig)
                self.FOUNDBENDPARML1.append(curparm[0])
                self.FOUNDBENDPARML2.append(curparm[1])
                foundbendnum += 1

            if self.ISLINKATOM[atomnum3] == 1:
                atomtyp3 = self.LINKATOMTYPE[atomnum3]
                atomtyp1 = self.ATOMTYPE[atomnum1]
                if self.ISLINKATOM[atomnum1] == 1: atomtyp1 = self.LINKATOMTYPE[atomnum1]
                if debug >= 1:
                    print(f"Looking up bond angle bend for atom {atomnum1} ({atomtyp1}), {atomnum2} ({atomtyp2_orig}) and {atomnum3} ({atomtyp3}).")
                curparm = amberparmdum.bond_bend_lookup(atomtyp1, atomtyp2_orig, atomtyp3, debug)
                self.FOUNDBENDL1.append(atomtyp1)
                self.FOUNDBENDL2.append(atomtyp2_orig)
                self.FOUNDBENDL3.append(atomtyp3)
                self.FOUNDBENDPARML1.append(curparm[0])
                self.FOUNDBENDPARML2.append(curparm[1])
                foundbendnum += 1

        self.FOUNDBENDNUM = foundbendnum
        if debug >= 0:
            print(f"\nThere are {foundbendnum} bond angle bend parameter processed before reduction.")

    def parm_reduction(self):
        debug = self.DEBUG
        foundstretchnumreduce = 0
        foundbendnumreduce = 0

        # Remove redundant bond stretch parameters.
        for i in range(self.FOUNDSTRETCHNUM):
            atmtyp1 = self.FOUNDSTRETCHL1[i]
            atmtyp2 = self.FOUNDSTRETCHL2[i]
            needtake = True
            for j in range(foundstretchnumreduce):
                cmpatmtyp1 = self.FOUNDSTRETCHL1REDUCE[j]
                cmpatmtyp2 = self.FOUNDSTRETCHL2REDUCE[j]
                if bond_match(atmtyp1, atmtyp2, cmpatmtyp1, cmpatmtyp2):
                    if debug >= 1:
                        print(f"Bond {atmtyp1}-{atmtyp2} and {cmpatmtyp1}-{cmpatmtyp2} are the same.")
                    needtake = False
                    break
            if needtake:
                self.FOUNDSTRETCHL1REDUCE.append(atmtyp1)
                self.FOUNDSTRETCHL2REDUCE.append(atmtyp2)
                self.FOUNDSTRETCHPARML1REDUCE.append(self.FOUNDSTRETCHPARML1[i])
                self.FOUNDSTRETCHPARML2REDUCE.append(self.FOUNDSTRETCHPARML2[i])
                foundstretchnumreduce += 1
        self.FOUNDSTRETCHNUMREDUCE = foundstretchnumreduce
        if debug >= 0:
            print(f"\nThere are {foundstretchnumreduce} set of unique bone stretch parameters.")

        # Remove redundant bond bend parameters.
        for i in range(self.FOUNDBENDNUM):
            atmtyp1 = self.FOUNDBENDL1[i]
            atmtyp2 = self.FOUNDBENDL2[i]
            atmtyp3 = self.FOUNDBENDL3[i]
            needtake = True
            for j in range(foundbendnumreduce):
                cmpatmtyp1 = self.FOUNDBENDL1REDUCE[j]
                cmpatmtyp2 = self.FOUNDBENDL2REDUCE[j]
                cmpatmtyp3 = self.FOUNDBENDL3REDUCE[j]
                if angle_match(atmtyp1, atmtyp2, atmtyp3, cmpatmtyp1, cmpatmtyp2, cmpatmtyp3):
                    if debug >= 1:
                        print(f"Bond angle {atmtyp1}-{atmtyp2}-{atmtyp3} and {cmpatmtyp1}-{cmpatmtyp2}-{cmpatmtyp3} are the same.")
                    needtake = False
                    break
            if needtake:
                self.FOUNDBENDL1REDUCE.append(atmtyp1)
                self.FOUNDBENDL2REDUCE.append(atmtyp2)
                self.FOUNDBENDL3REDUCE.append(atmtyp3)
                self.FOUNDBENDPARML1REDUCE.append(self.FOUNDBENDPARML1[i])
                self.FOUNDBENDPARML2REDUCE.append(self.FOUNDBENDPARML2[i])
                foundbendnumreduce += 1
        self.FOUNDBENDNUMREDUCE = foundbendnumreduce
        if debug >= 0:
            print(f"\nThere are {foundbendnumreduce} set of unique bone bend parameters.")

    def output_parm(self, filename):
        try:
            with open(filename, 'w') as f:
                for i in range(self.FOUNDSTRETCHNUMREDUCE):
                    f.write(f"Hrmstr1 {self.FOUNDSTRETCHL1REDUCE[i]:>4s} {self.FOUNDSTRETCHL2REDUCE[i]:>4s} "
                            f"{self.FOUNDSTRETCHPARML1REDUCE[i]:10.4f} {self.FOUNDSTRETCHPARML2REDUCE[i]:10.4f}\n")
                
                for i in range(self.FOUNDBENDNUMREDUCE):
                    f.write(f"HrmBnd1 {self.FOUNDBENDL1REDUCE[i]:>4s} {self.FOUNDBENDL2REDUCE[i]:>4s} {self.FOUNDBENDL3REDUCE[i]:>4s} "
                            f"{self.FOUNDBENDPARML1REDUCE[i]:10.4f} {self.FOUNDBENDPARML2REDUCE[i]:10.4f}\n")
        except IOError as e:
            raise SystemExit(f"Could not open file {filename}\n{e}")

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
            print(f"\nDipole moment (Debye) (X, Y, Z) is \n({self.XDIPOLECAL}, {self.YDIPOLECAL}, {self.ZDIPOLECAL}).")
            print(f"Total Dipole moment (Debye) is {self.TOTDIPOLECAL}")