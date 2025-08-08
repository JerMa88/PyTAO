import re
from .ESSfile import ESSfile
from .AMBERFF import AMBERFF

class ONIOMtoPDB(ESSfile):
    """
    This module provides methods to put optimized geometry from ONIOM file to PDB file.
    """
    # VERSION = '0.2'

    def __init__(self):
        """The object constructor."""
        super().__init__()

        self.TYPE = "ONIOMtoPDB"

        # Program info
        self.PROGRAM = "Gaussian"
        self.VERSION = None
        self.REVISION = None
        self.COMPILE = None
        self.COMPILEDATE = None
        
        # Operation info
        self.G_FILE_NAME = None
        self.PDB_FILE_NAME = None
        self.STEP_NUMBER = 0
        self.OUTPUT_FILE_NAME = None
        self.IS_LOG_FILE = 0
        self.IS_JOB_FILE = 0
        self.WHOLE_PDB_FILE = 0
        self.OutputCharge = 0
        self.ChargeDec = 2
        self.OutputOccupancy = 0
        self.Occupancy = 1.00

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
        """Set filename & spin then digest the file."""
        self.digest()
        return

    def digest(self):
        debug = self.DEBUG
        gfile = self.G_FILE_NAME
        pdbfile = self.PDB_FILE_NAME
        stepnumber = self.STEP_NUMBER
        outputfile = self.OUTPUT_FILE_NAME
        isLogFile = self.IS_LOG_FILE
        isJobFile = self.IS_JOB_FILE

        # Placeholder for flags & counters from PDB package defined for ONIOMtoPDB package
        pdb_atom_num = 0
        pdb_line_counter = 0

        # Read in PDB file
        if debug >= 1:
            print(f"Open {pdbfile} file for process.")

        try:
            with open(pdbfile, 'r') as pdbfile_handle:
                pdb_lines = pdbfile_handle.readlines()
        except IOError as e:
            raise SystemExit(f"Could not read {pdbfile}\n{e}")

        # set atom and residues counters as 0
        counter = 0
        resindex = -1
        pdb_line_counter = 0
        
        residref = -999999
        resnameref = ""
        amberffdum = AMBERFF(amber_lib_file="espt/amberff/all_amino03.lib", prep_folder="espt/prepfiles", debug=debug)
        
        # Process PDB file
        for line in pdb_lines:
            if debug >= 6:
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
                        if debug >= 4:
                            print(f"Atom is {curatomname}, residue is {curresidname}, Coordinates are {curX}, {curY}, {curZ},")
                else: # HETATM
                    match = re.search(r'^HETATM\s+\d+\s+(\S+)\s+(\S+)\s+(\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)', line)
                    if match:
                        curatomname, curresidname, curresidnum, curX, curY, curZ = match.groups()
                        if debug >= 4:
                            print(f"Atom is {curatomname}, residue is {curresidname}, Coordinates are {curX}, {curY}, {curZ},")

                if curatomname and curatomname[0].isdigit():
                    if debug >= 1:
                        print(f"Found nonstandard atom name {curatomname} in residue {curresidname}.")
                    curatomname = curatomname[1:] + curatomname[0]
                    if debug >= 1:
                        print(f"New atom name {curatomname} to meet AMBER standard name.")
                
                if amberffdum.residue_exists(curresidname):
                    curatmtyp = amberffdum.atom_type(curresidname, curatomname)
                    curelenum = amberffdum.element_number(curresidname, curatomname)
                    atomdefined = 1
                else:
                    if debug >= 2:
                        print(f"Residue {curresidname:>6s} does not exist in available force field. Atom with name {curatomname:>5s} may not be treated.")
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
                if debug >= 5:
                    print(f"Encounter new residue {resindex}, name {curresidname}, index {curresidnum}.")

        resindex += 1
        if debug >= 0:
            print(f"\nThere are {resindex} residues in the given PDB files.")
            print(f"There are {counter} atoms in the given PDB files.")
        self.PDB_TOTALRESIDUENUM = resindex
        self.PDB_NATOMS = counter

        if debug >= 0:
            print("\nRead in PDB file done!")
        
        if isJobFile == 1:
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
                    match = re.search(r'^\s*([a-zA-Z]+)-([a-zA-Z0-9*]+)-(-?\d*\.\d*)\s+(-?[01])\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+([HML])', line)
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
        else:
            self.read_in_oniom_log()

        if self.PDB_NATOMS != self.ONIOM_ATOMNUM:
            if debug >= 0:
                print(f"The number of atoms in {gfile} ({self.ONIOM_ATOMNUM}) is different from number of atoms in {pdbfile} ({self.PDB_NATOMS}).")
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
            print("Done with sanity check!")
    
    def read_in_oniom_log(self):
        debug = self.DEBUG
        gfile = self.G_FILE_NAME
        totalstructure = 0
        NAtoms = 0

        try:
            with open(gfile, 'r') as logfile:
                content = logfile.read()
        except IOError as e:
            raise SystemExit(f"Could not read {gfile}\n{e}")

        natoms_match = re.search(r'^\s+NAtoms=\s*(\d+)', content, re.MULTILINE)
        if natoms_match:
            NAtoms = int(natoms_match.group(1))
        
        orientation_matches = re.findall(r'^\s+(?:Z-Matrix|Standard)\s+orientation:', content, re.MULTILINE)
        totalstructure = len(orientation_matches)

        self.ONIOM_ATOMNUM = NAtoms
        if debug >= 1:
            print(f"\nThere are {NAtoms} atoms in {gfile} file.")
            print(f"\nThere are {totalstructure} structures in {gfile}.")

        if self.STEP_NUMBER == 0:
            self.STEP_NUMBER = totalstructure
        else:
            if debug >= 0:
                print(f"\nUpon request, geometry No. {self.STEP_NUMBER} from {gfile}. will be extracted.")

        if self.STEP_NUMBER > totalstructure:
            if debug >= 0:
                print(f"There are {totalstructure:4d} of structures in the log file.")
                print(f"You asked for No. {self.STEP_NUMBER:4d} of structures!")
            raise SystemExit("Please double check!")
        
        lines = content.split('\n')
        line1 = ""
        line2 = ""
        charge_reading_done = False
        for templine in lines:
            line1 = line2
            line2 = templine
            if (re.search(r'^\s*Charge\s+=\s+-?\d+\s+Multiplicity', line1) and
                not re.search(r'^\s*Charge\s+=\s+-?\d+\s+Multiplicity', line2)):
                if debug >= 1:
                    print(f"\nStart reading atom partial charges from Gaussian output file {gfile} \nat line:\n{line2}")
                
                # Create an iterator to read the next NAtoms lines
                line_iterator = iter(lines[lines.index(line2):])
                
                for i in range(NAtoms):
                    current_line = next(line_iterator, None)
                    if current_line is None: break
                    
                    match = re.search(r'\s*([a-zA-Z]+)-([a-zA-Z0-9*]+)-(-?\d*\.\d*)\s+.*([HMLhml])', current_line)
                    if match:
                        charge = float(match.group(3))
                        self.ONIOM_PARTIALCHARG.append(charge)
                        if debug >= 2:
                            print(f"Reading atom number {i+1}: Name ({match.group(1)}), type ({match.group(2)}), charge ({match.group(3)}).")
                    else:
                        self.ONIOM_PARTIALCHARG.append(0.0)

                charge_reading_done = True
                break

        structureindex = 0
        linecount = 0
        line_iter = iter(lines)
        for line in line_iter:
            linecount += 1
            if re.search(r'^\s*(?:Z-Matrix|Standard)\s+orientation:', line):
                structureindex += 1
                if structureindex > self.STEP_NUMBER:
                    break
                if structureindex < self.STEP_NUMBER:
                    for _ in range(NAtoms + 4):
                        next(line_iter, None)
                        linecount += 1
                    continue
                else:
                    # Skip header lines
                    for _ in range(4):
                        next(line_iter, None)
                        linecount += 1
                    
                    for i in range(NAtoms):
                        coord_line = next(line_iter, None)
                        self.ONIOM_ORIGINALLINE.append(coord_line)
                        linecount += 1
                        
                        match = re.search(r'^\s+\d+\s+(\d+)\s+\d+\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)', coord_line)
                        if match:
                            logatom, currentX, currentY, currentZ = match.groups()
                            if debug >= 5:
                                print(f"Taking coordinates ({float(currentX):16.10f} {float(currentY):16.10f} {float(currentZ):16.10f}) from log file.")
                            
                            logatomsymbol = self.atom_convert(logatom).upper()
                            
                            self.ONIOM_ATOMS.append(logatomsymbol)
                            self.ONIOM_CARTCOORD.extend([float(currentX), float(currentY), float(currentZ)])
                            self.ONIOM_LineNum.append(linecount)
                    break

    def write_output_pdb(self):
        debug = self.DEBUG
        wholepdbfile = self.WHOLE_PDB_FILE
        pdbfile = self.PDB_FILE_NAME
        outpdbfile = self.OUTPUT_FILE_NAME
        atomnum = self.PDB_NATOMS
        OutputCharge = self.OutputCharge
        ChargeDec = self.ChargeDec
        OutputOccupancy = self.OutputOccupancy
        occup = self.Occupancy

        try:
            with open(pdbfile, 'r') as pdbfile_handle:
                pdb_lines = pdbfile_handle.readlines()
        except IOError as e:
            raise SystemExit(f"Could not read {pdbfile}\n{e}")
        
        if debug >= 0:
            print(f"\nOpen {outpdbfile} to write new PDB input file...")

        try:
            with open(outpdbfile, 'w') as outputpdbfile_handle:
                atomindex = 0
                for line in pdb_lines:
                    if re.search(r'^(?:ATOM|HETATM)\s+\d+', line):
                        if atomindex >= atomnum: continue # Avoid index out of bounds
                        
                        currline = line
                        x = self.ONIOM_CARTCOORD[3 * atomindex]
                        y = self.ONIOM_CARTCOORD[3 * atomindex + 1]
                        z = self.ONIOM_CARTCOORD[3 * atomindex + 2]
                        
                        # PDB format uses fixed columns. Slicing is more robust than regex substitution.
                        # X: 30-38, Y: 38-46, Z: 46-54
                        # Python f-strings with alignment handle the space padding correctly.
                        x_str = f"{x:8.3f}"
                        y_str = f"{y:8.3f}"
                        z_str = f"{z:8.3f}"
                        
                        # Rebuild the line with new coordinates
                        currline = currline[:30] + x_str + y_str + z_str + currline[54:]
                        
                        if debug >= 6:
                            print(f"Original line:\n{line.rstrip()}")
                            print(f"Substituted line:\n{currline.rstrip()}")

                        # Output partial charge and/or given occupancy
                        # This section is complex and requires careful handling of PDB format.
                        # We will modify the Occupancy (54-60) and B-factor (60-66) columns.
                        if OutputCharge or OutputOccupancy:
                            # Ensure line is long enough
                            if len(currline) < 67:
                                currline = f"{currline.rstrip():<66}\n"
                            
                            occup_str = f"{self.Occupancy:6.2f}"
                            
                            charge_str = ""
                            if OutputCharge and self.ONIOM_PARTIALCHARG:
                                charge = self.ONIOM_PARTIALCHARG[atomindex]
                                charge_str = f"{charge:{ChargeDec+4}.{ChargeDec}f}" # Pad to fit B-factor field
                            
                            if OutputOccupancy:
                                currline = currline[:54] + occup_str + currline[60:]
                            
                            if OutputCharge:
                                # Replace B-factor with charge
                                currline = currline[:60] + f"{charge_str:>6}" + currline[66:]

                        outputpdbfile_handle.write(currline)
                        atomindex += 1
                    elif wholepdbfile == 1:
                        outputpdbfile_handle.write(line)
        except IOError as e:
            raise SystemExit(f"Could not open {outpdbfile}\n{e}")