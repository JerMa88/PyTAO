import re
from .ESSfile import ESSfile
from .AMBERFF import AMBERFF

class PDBCRD2ONIOM(ESSfile):
    """
    This module provides methods to put coordinates from a PDB file into an ONIOM file.
    """

    def __init__(self):
        """The object constructor."""
        super().__init__()

        self.TYPE = "PDBCRD2ONIOM"

        # Program info
        self.PROGRAM = "Gaussian"
        self.VERSION = None
        self.REVISION = None
        self.COMPILE = None
        self.COMPILEDATE = None
        
        # Operation info
        self.G_FILE_NAME = None
        self.PDB_FILE_NAME = None
        self.OUTPUT_FILE_NAME = None
        self.IS_LOG_FILE = 0
        self.IS_JOB_FILE = 0

        # PDB file info
        self.PDB_ATOMS = []
        self.PDB_RESIDUE = []
        self.PDB_RESIDUENUM = []
        self.PDB_ATOMTYPE = []
        self.PDB_ELEMENTNUM = []
        self.PDB_ELEMENT = []
        self.PDB_PARTIALCHARG = []
        self.PDB_CARTCOORD = []
        self.PDB_ATOMDEFINE = []
        self.PDB_ATOMFREEZEFLAG = []
        self.PDB_ATOMINRESIDUE = []
        self.PDB_ORIGINALLINE = []
        self.PDB_LINENUM = []
        self.PDB_NATOMS = None
        self.PDB_TOTALRESIDUENUM = None
        self.PDB_RESIDUEIDLIST = []
        self.PDB_RESIDUENAMELIST = []
        
        # Gaussian ONIOM file info
        self.ONIOM_ATOMS = []
        self.ONIOM_RESIDUE = []
        self.ONIOM_RESIDUENUM = []
        self.ONIOM_ATOMTYPE = []
        self.ONIOM_ELEMENTNUM = []
        self.ONIOM_ELEMENT = []
        self.ONIOM_PARTIALCHARG = []
        self.ONIOM_CARTCOORD = []
        self.ONIOM_ATOMDEFINE = []
        self.ONIOM_ATOMFREEZEFLAG = []
        self.ONIOM_AtomLayer = []
        self.ONIOM_ATOMINRESIDUE = []
        self.ONIOM_ORIGINALLINE = []
        self.ONIOM_LineNum = []
        self.ONIOM_ATOMNUM = 0

    def analyze(self):
        """Set filename then digest the file."""
        self.digest()
        return

    def digest(self):
        debug = self.DEBUG
        gfile = self.G_FILE_NAME
        pdbfile = self.PDB_FILE_NAME
        outputfile = self.OUTPUT_FILE_NAME
        isLogFile = self.IS_LOG_FILE
        isJobFile = self.IS_JOB_FILE

        amberffdum = AMBERFF(debug)

        # Read in PDB file
        if debug >= 1:
            print(f"Open {pdbfile} file for process.")

        try:
            with open(pdbfile, 'r') as pdbfile_handle:
                pdb_lines = pdbfile_handle.readlines()
        except IOError as e:
            raise SystemExit(f"Could not read {pdbfile}\n{e}")

        counter = 0
        resindex = -1
        pdb_line_counter = 0
        residref = -999999
        resnameref = ""

        # Process PDB file for ONIOM input file
        for line in pdb_lines:
            if debug >= 5:
                print(line, end='')
            
            pdb_line_counter += 1

            if re.search(r'^(?:ATOM|HETATM)\s+\d+', line):
                self.PDB_ORIGINALLINE.append(line)
                self.PDB_LINENUM.append(pdb_line_counter)
                
                curatomname = curresidname = curresidnum = curX = curY = curZ = None
                
                if re.search(r'^ATOM\s+\d+', line):
                    match = re.search(r'^ATOM\s+\d+\s+(\S+)\s+(\S+)\s+(\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)', line)
                    if match:
                        curatomname, curresidname, curresidnum, curX, curY, curZ = match.groups()
                        if debug >= 3:
                            print(f"Atom is {curatomname}, residue is {curresidname}, Coordinates are {curX}, {curY}, {curZ},")

                    if curatomname and curatomname[0].isdigit():
                        if debug >= 1:
                            print(f"Found nonstandard atom name {curatomname} in residue {curresidname}.")
                        curatomname = curatomname[1:] + curatomname[0]
                        if debug >= 1:
                            print(f"New atom name {curatomname} to meet AMBER standard name.")
                else: # HETATM
                    match = re.search(r'^HETATM\s+\d+\s+(\S+)\s+(\S+)\s+(\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)', line)
                    if match:
                        curatomname, curresidname, curresidnum, curX, curY, curZ = match.groups()
                        if debug >= 3:
                            print(f"Atom is {curatomname}, residue is {curresidname}, Coordinates are {curX}, {curY}, {curZ},")

                if amberffdum.residue_exists(curresidname):
                    curatmtyp = amberffdum.atom_type(curresidname, curatomname)
                    curelenum = amberffdum.element_number(curresidname, curatomname)
                    atomdefined = 1
                else:
                    if debug >= 1:
                        print(f"Residue {curresidname:>6s} does not exist. Atom with name {curatomname:>5s} cannot be treated.")
                    curatmtyp = "UDF"
                    curelenum = "UDF"
                    atomdefined = 0
                    curelenum = 1
                
                self.PDB_ATOMS.append(curatomname)
                self.PDB_RESIDUE.append(curresidname)
                self.PDB_RESIDUENUM.append(curresidnum)
                self.PDB_ELEMENTNUM.append(curelenum)
                self.PDB_ELEMENT.append(self.atom_convert(curelenum))
                self.PDB_ATOMDEFINE.append(atomdefined)
                self.PDB_CARTCOORD.extend([float(curX), float(curY), float(curZ)])
                self.PDB_ATOMINRESIDUE.append(resindex)

                counter += 1
                
                if residref == curresidnum and resnameref == curresidname:
                    continue
                
                resindex += 1
                self.PDB_RESIDUEIDLIST.append(curresidnum)
                self.PDB_RESIDUENAMELIST.append(curresidname)
                residref = curresidnum
                resnameref = curresidname
                self.PDB_ATOMINRESIDUE[counter - 1] = resindex
                if debug >= 4:
                    print(f"Encounter new residue {resindex}, name {curresidname}, index {curresidnum}.")

        resindex += 1
        if debug >= 0:
            print(f"\nThere are {resindex} residues in the given PDB files.\n")
            print(f"There are {counter} atoms in the given PDB files.\n")
        self.PDB_TOTALRESIDUENUM = resindex
        self.PDB_NATOMS = counter
        
        if debug >= 0:
            print("\nRead in PDB file done!")

        # Read in Model GJF input file
        if debug >= 0:
            print(f"\nReading ONIOM input file {gfile}...")

        try:
            with open(gfile, 'r') as gfile_handle:
                gfile_lines = gfile_handle.readlines()
        except IOError as e:
            raise SystemExit(f"Could not read {gfile}\n{e}")

        structindicator = 0
        atomindex = 0
        lineindex = 0

        for line in gfile_lines:
            lineindex += 1
            if structindicator == 0:
                if re.search(r'^\s*-?\d+\s+\d+\s+-?\d+\s+\d+', line):
                    if debug >= 2:
                        print(line, end='')
                    structindicator = 1
                continue
            else:
                if re.search(r'^\s*$', line):
                    break
                
                self.ONIOM_ORIGINALLINE.append(line)
                match = re.search(r'^\s*([a-zA-Z]+)-([a-zA-Z0-9*]+)-(-?\d*\.\d*)\s+(-?[01])\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+([HMLhml])', line)
                if match:
                    g = match.groups()
                    if debug >= 3:
                        print(f"{g[0]}\t{g[1]}\t{g[2]}\t{g[3]}\t{g[4]}\t{g[5]}\t{g[6]}\t{g[7]}\t{atomindex}")
                    self.ONIOM_ATOMS.append(g[0])
                    self.ONIOM_ATOMTYPE.append(g[1])
                    self.ONIOM_PARTIALCHARG.append(float(g[2]))
                    self.ONIOM_ATOMFREEZEFLAG.append(int(g[3]))
                    self.ONIOM_CARTCOORD.extend([float(g[4]), float(g[5]), float(g[6])])
                    self.ONIOM_AtomLayer.append(g[7])
                    self.ONIOM_LineNum.append(lineindex)
                    atomindex += 1
        
        self.ONIOM_ATOMNUM = atomindex
        if debug >= 0:
            print(f"\nThere are {atomindex} atoms in file {gfile}.")
            print("\nRead in ONIOM job file done!")

        if self.PDB_NATOMS != self.ONIOM_ATOMNUM:
            if debug >= 0:
                print(f"\nThe number of atoms in {gfile} ({self.ONIOM_ATOMNUM}) is different from number of atoms in {pdbfile} ({self.PDB_NATOMS}).")
            raise SystemExit("Exit")

        if debug >= 3:
            print("\nSanity check for Model system...")
        for i in range(self.ONIOM_ATOMNUM):
            if self.ONIOM_ATOMS[i] != self.PDB_ELEMENT[i]:
                if debug >= 3:
                    print(f"Atom {i+1} (line {self.ONIOM_LineNum[i]} in file {gfile}) is different \n from {pdbfile}. (Line {self.PDB_LINENUM[i]})")
                    print(f" Original line in {gfile} is\n{self.ONIOM_ORIGINALLINE[i]}", end='')
                    print(f" Original line in {pdbfile} is\n{self.PDB_ORIGINALLINE[i]}", end='')
                    print("\n")
        
        if debug >= 3:
            print("\nDone with sanity check!")

    def write_output(self):
        debug = self.DEBUG
        gfile = self.G_FILE_NAME
        pdbfile = self.PDB_FILE_NAME
        outgjffile = self.OUTPUT_FILE_NAME
        atomnum = self.PDB_NATOMS

        if debug >= 0:
            print(f"\nReading ONIOM input file {gfile} to create file {outgjffile}...")

        try:
            with open(gfile, 'r') as gfile_handle:
                gfile_lines = gfile_handle.readlines()
        except IOError as e:
            raise SystemExit(f"Could not read {gfile}\n{e}")

        try:
            with open(outgjffile, 'w') as outputgjf_handle:
                gfile_iter = iter(gfile_lines)

                for line in gfile_iter:
                    outputgjf_handle.write(line)
                    if re.search(r'^\s*-?\d+\s+\d+\s+-?\d+\s+\d+', line):
                        break
                
                for i in range(self.ONIOM_ATOMNUM):
                    currline = next(gfile_iter)
                    
                    if debug >= 4:
                        print(f"Before substitution the line is \n{currline}", end='')
                    
                    x = self.PDB_CARTCOORD[3 * i]
                    y = self.PDB_CARTCOORD[3 * i + 1]
                    z = self.PDB_CARTCOORD[3 * i + 2]
                    
                    # Replace coordinates
                    replacement = f" {x:.3f}    {y:.3f}    {z:.3f}   "
                    currline = re.sub(r'\s(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+', replacement, currline)
                    
                    if debug >= 4:
                        print(f"After substitution the line is \n{currline}", end='')
                    
                    outputgjf_handle.write(currline)

                for line in gfile_iter:
                    outputgjf_handle.write(line)

        except IOError as e:
            raise SystemExit(f"Could not open {outgjffile}\n{e}")
        
        if debug >= 0:
            print(f"\nSuccessfully wrote file {outgjffile}!")