import re
import math
from .ESSfile import ESSfile
# from .Glib import Glib

class Oniom(ESSfile):
    """
    Oniom object to treat Gaussian log file.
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
        self.MEDMODEL = None
        self.LOWMID = None
        self.MEDMID = None
        self.ONIOMENERGY = None
        self.LOWREAL_MODEL = None
        self.DIPOLEX = None
        self.DIPOLEY = None
        self.DIPOLEZ = None
        self.DIPOLE = None
        self.ISTHREELAYER = None
        self.GJFTEMPLATE = None
        self.OPT = 0
        self.InHatree = 0
        self.STRUCTURE = 0
        self.STRUCTUREFILE = None
        self.MOVEFLAG = 0
        self.VERBOSE = 0
        self.TEMPLATEINPUT = 0
        self.ISNORMAL = 0
        self.LAYERINFO = 0
        self.RAW = 0

    def analyze(self, *args):
        self.prepare(*args)
        self.digest()

    def digest(self):
        debug = self.DEBUG
        raw = self.RAW
        layerinfo = self.LAYERINFO
        Hlayer, Mlayer, Llayer = 0, 0, 0
        HFtoKcalmol = 627.509
        NAtoms = 0

        if debug >= 0:
            print(f"\nGaussian out file is {self.FILENAME}")
            if self.TEMPLATEINPUT == 1:
                print(f"\nGaussian oniom input file {self.GJFTEMPLATE} is used as template.")
            if self.OPT == 1:
                print("\nOptimization -o was used")
            if self.STRUCTURE == 1:
                print(f"\nOutput xyz structure file is {self.STRUCTUREFILE}.")
            if self.MOVEFLAG == 1:
                print("\nMoveflag -g is turned on")

        try:
            with open(self.FILENAME, 'r') as f:
                lines = f.readlines()
        except IOError as e:
            raise SystemExit(f"Could not read {self.FILENAME}\n{e}")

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
            print("Final ONIOM energy report for a two-layer ONIOM calculation (Hartree):")
            print("  This corresponds to the last complete step of an unfinished geometry optimization job.\n")
            if raw == 1:
                print(f"High Level Model:\t{self.HIGHMODEL}")
                print(f"Low  Level Model:\t{self.LOWMODEL}")
                print(f"Low  Level Real :\t{self.LOWREAL}")
                print(f"Low  Level Real-Model :\t{self.LOWREAL_MODEL}\n")
                print(f"ONIOM Energy :\t{self.ONIOMENERGY}\n")
                print(f"\nDipole moment (Debye) (X, Y, Z) is \n({self.DIPOLEX}, {self.DIPOLEY}, {self.DIPOLEZ}).")
                print(f"Total Dipole moment (Debye) is {self.DIPOLE:15.4f}\n")
            else:
                print(f"High Level Model:\t{self.HIGHMODEL:16.6f}")
                print(f"Low  Level Model:\t{self.LOWMODEL:16.6f}")
                print(f"Low  Level Real :\t{self.LOWREAL:16.6f}")
                print(f"Low  Level Real-Model :\t{self.LOWREAL_MODEL:16.6f}\n")
                print(f"ONIOM Energy :\t\t{self.ONIOMENERGY:16.6f}\n")
                print(f"\nDipole moment (Debye) (X, Y, Z) is \n({self.DIPOLEX:15.4f}, {self.DIPOLEY:15.4f}, {self.DIPOLEZ:15.4f}).")
                print(f"Total Dipole moment (Debye) is {self.DIPOLE:15.4f}.\n")
        else:
            print("Final ONIOM energy report for a three-layer ONIOM calculation(Hartree):")
            print("  This corresonds to the last complete step of an unfinished geometry optimization job.\n")
            if raw == 1:
                print(f"Low  Level Model:\t{self.LOWMODEL}")
                print(f"Med  Level Model:\t{self.MEDMODEL}")
                print(f"Low  Level Mid:\t\t{self.LOWMID}")
                print(f"High Level Model:\t{self.HIGHMODEL}")
                print(f"Med  Level Mid:\t\t{self.MEDMID}")
                print(f"Low  Level Real :\t{self.LOWREAL}")
                print(f"ONIOM Energy :\t{self.ONIOMENERGY}\n")
                print(f"\nDipole moment (Debye) (X, Y, Z) is \n({self.DIPOLEX}, {self.DIPOLEY}, {self.DIPOLEZ}).")
                print(f"Total Dipole moment (Debye) is {self.DIPOLE:15.4f}\n")
            else:
                print(f"Low  Level Model:\t{self.LOWMODEL:16.6f}")
                print(f"Med  Level Model:\t{self.MEDMODEL:16.6f}")
                print(f"Low  Level Mid:\t\t{self.LOWMID:16.6f}")
                print(f"High Level Model:\t{self.HIGHMODEL:16.6f}")
                print(f"Med  Level Mid:\t\t{self.MEDMID:16.6f}")
                print(f"Low  Level Real :\t{self.LOWREAL:16.6f}")
                print(f"ONIOM Energy :\t\t{self.ONIOMENERGY:16.6f}\n")
                print(f"\nDipole moment (Debye) (X, Y, Z) is \n({self.DIPOLEX:15.4f}, {self.DIPOLEY:15.4f}, {self.DIPOLEZ:15.4f}).")
                print(f"Total Dipole moment (Debye) is {self.DIPOLE:15.4f}.\n")

        if self.ISNORMAL == 0 and debug >= 0:
            print("Attention: this Gaussian calculation did not terminate normally!\n")

        LowReal_Model = self.LOWREAL_MODEL
        HighModel = self.HIGHMODEL
        ONIOMEnergy = self.ONIOMENERGY

        if self.OPT == 1:
            optsteps = 0
            if debug >= 0:
                print("OPT flag -o was turned on. Energy of each step will be printed.")
            
            if self.InHatree == 0:
                print("Energies along the optimization path (kcal/mol):")
            else:
                print("Energies along the optimization path (hatree):")

            if self.ISTHREELAYER == 0:
                print("Step Number\t     ONIOM \t\tHigh Model\t    Low (Real-Model)")
            else:
                print("Step Number\t   ONIOM \t\tHigh Model")

            for line in lines:
                if not line.strip(): continue

                if re.search(r'^\s+ONIOM:\s+gridpoint\s+1\s+method:\s+low\s+system:\s+model\s+energy:\s+(.+)', line):
                    self.LOWMODEL = float(re.search(r'^\s+ONIOM:\s+gridpoint\s+1\s+method:\s+low\s+system:\s+model\s+energy:\s+(.+)', line).group(1))
                elif re.search(r'^\s+ONIOM:\s+gridpoint\s+2\s+method:\s+high\s+system:\s+model\s+energy:\s+(.+)', line):
                    self.HIGHMODEL = float(re.search(r'^\s+ONIOM:\s+gridpoint\s+2\s+method:\s+high\s+system:\s+model\s+energy:\s+(.+)', line).group(1))
                    diffHighModelkcal = (self.HIGHMODEL - HighModel) * HFtoKcalmol
                    diffHighModelhatree = self.HIGHMODEL - HighModel
                elif re.search(r'^\s+ONIOM:\s+gridpoint\s+3\s+method:\s+low\s+system:\s+real\s+energy:\s+(.+)', line):
                    self.LOWREAL = float(re.search(r'^\s+ONIOM:\s+gridpoint\s+3\s+method:\s+low\s+system:\s+real\s+energy:\s+(.+)', line).group(1))
                    self.LOWREAL_MODEL = self.LOWREAL - self.LOWMODEL
                    diffLowReal_Modelkcal = (self.LOWREAL_MODEL - LowReal_Model) * HFtoKcalmol
                    diffLowReal_Modelhatree = self.LOWREAL_MODEL - LowReal_Model
                elif re.search(r'^\s+ONIOM:\s+gridpoint\s+4\s+method:\s+high\s+system:\s+model\s+energy:\s+(.+)', line):
                    self.HIGHMODEL = float(re.search(r'^\s+ONIOM:\s+gridpoint\s+4\s+method:\s+high\s+system:\s+model\s+energy:\s+(.+)', line).group(1))
                    diffHighModelkcal = (self.HIGHMODEL - HighModel) * HFtoKcalmol
                    diffHighModelhatree = self.HIGHMODEL - HighModel
                elif re.search(r'^\s+ONIOM:\s+extrapolated\s+energy\s+=(.+)', line):
                    self.ONIOMENERGY = float(re.search(r'^\s+ONIOM:\s+extrapolated\s+energy\s+=(.+)', line).group(1))
                    diffONIOMEnergykcal = (self.ONIOMENERGY - ONIOMEnergy) * HFtoKcalmol
                    diffONIOMEnergyhatree = self.ONIOMENERGY - ONIOMEnergy
                    optsteps += 1
                    if self.ISTHREELAYER == 0:
                        if self.InHatree == 0:
                            if raw == 0:
                                print(f" {optsteps:3d}     {diffONIOMEnergykcal:20.6f} {diffHighModelkcal:20.6f} {diffLowReal_Modelkcal:20.6f}")
                            else:
                                print(f"{optsteps}                  {diffONIOMEnergykcal}     {diffHighModelkcal}     {diffLowReal_Modelkcal}")
                        else:
                            if raw == 0:
                                print(f" {optsteps:3d}     {self.ONIOMENERGY:20.6f} {self.HIGHMODEL:20.6f} {self.LOWREAL_MODEL:20.6f}")
                            else:
                                print(f"{optsteps}             {self.ONIOMENERGY}     {self.HIGHMODEL}      {self.LOWREAL_MODEL}")
                    else:
                        if self.InHatree == 0:
                            if raw == 0:
                                print(f" {optsteps:3d}     {diffONIOMEnergykcal:20.6f} {diffHighModelkcal:20.6f}")
                            else:
                                print(f"{optsteps}                  {diffONIOMEnergykcal}     {diffHighModelkcal}")
                        else:
                            if raw == 0:
                                print(f" {optsteps:3d}     {self.ONIOMENERGY:20.6f} {self.HIGHMODEL:20.6f}")
                            else:
                                print(f"{optsteps}               {self.ONIOMENERGY}   {self.HIGHMODEL}")
            if debug >= 0:
                print(f"There are {optsteps} steps of optimization in this job.\n")

        if self.STRUCTURE == 1:
            if debug >= 1:
                print("STRUCTURE flag -s was used.")
                print(f"Certain part of structure will be extracted and saved to file {self.STRUCTUREFILE}.")

            # Findout which layers need to be extracted.
            layerinfo_str = str(layerinfo)
            if '1' in layerinfo_str: Hlayer = 1
            if '2' in layerinfo_str: Mlayer = 1
            if '3' in layerinfo_str: Llayer = 1

            # If user need level 2 in a two-layer ONIOM job, it should be L layer, not M layer
            if self.ISTHREELAYER == 0 and Mlayer == 1:
                Llayer = 1
            
            outatomsymbollist = []
            outatomlist = []
            outatomnumber = 0
            atomindex = 0

            # Construct list of atoms that need to be extracted and output
            if self.TEMPLATEINPUT == 1:
                try:
                    with open(self.GJFTEMPLATE, 'r') as templatefile:
                        if debug >= 0: print(f"Open {self.GJFTEMPLATE} for process.")
                        structindicator = 0
                        for line in templatefile:
                            if structindicator == 0:
                                if re.search(r'^\s*-*\d+\s+\d+', line):
                                    if debug >= 0: print(line, end='')
                                    structindicator = 1
                                continue
                            else:
                                if not line.strip(): break
                                atomindex += 1
                                
                                match_h = Hlayer == 1 and re.search(r'^\s*([a-zA-Z]+)-[a-zA-Z0-9\*]+--*\d*.\d*\s+-*\d\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+([Hh])', line_to_process)
                                match_m = Mlayer == 1 and re.search(r'^\s*([a-zA-Z]+)-[a-zA-Z0-9\*]+--*\d*.\d*\s+-*\d\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+([Mm])', line_to_process)
                                match_l = Llayer == 1 and re.search(r'^\s*([a-zA-Z]+)-[a-zA-Z0-9\*]+--*\d*.\d*\s+-*\d\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+([Ll])', line_to_process)
                                match_move =self.MOVEFLAG == 1 and re.search(r'^\s*([a-zA-Z]+)-[a-zA-Z0-9\*]+--*\d*.\d*\s+0\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)', line_to_process)

                                match = match_h or match_m or match_l or match_move
                                if match:
                                    symbol = re.search(r'^\s*([a-zA-Z]+)', line).group(1)
                                    if debug >= 1: print(f"{symbol}\t{atomindex}")
                                    outatomsymbollist.append(symbol)
                                    outatomlist.append(atomindex)
                                    outatomnumber += 1
                except IOError as e:
                    raise SystemExit(f"Could not read {self.GJFTEMPLATE}\n{e}")
                if debug >= 0: print(f"There are {outatomnumber} atoms selected for output structures.")
            else:
                # No template file is provided. Try to extract ONIOM job info from given log file.
                try:
                    with open(self.FILENAME, 'r') as goutfile:
                        line1 = ""
                        line2 = ""
                        atom_section_started = False
                        for templine in goutfile:
                            line1 = line2
                            line2 = templine
                            if not atom_section_started and re.search(r'^\s*Charge\s+=\s+-*\d+\s+Multiplicity', line1) and not re.search(r'^\s*Charge\s+=\s+-*\d+\s+Multiplicity', line2):
                                if debug >= 0: print(f"Start reading atom list from Gaussian output file {self.FILENAME} \nat line:\n{line2}", end='')
                                atom_section_started = True
                                atomindex = 1
                                line_to_process = line2
                                while True:
                                    if not line_to_process.strip(): break
                                    
                                    match_h = Hlayer == 1 and re.search(r'^\s*([a-zA-Z]+)-[a-zA-Z0-9\*]+--*\d*.\d*\s+-*\d\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+([Hh])', line_to_process)
                                    match_m = Mlayer == 1 and re.search(r'^\s*([a-zA-Z]+)-[a-zA-Z0-9\*]+--*\d*.\d*\s+-*\d\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+([Mm])', line_to_process)
                                    match_l = Llayer == 1 and re.search(r'^\s*([a-zA-Z]+)-[a-zA-Z0-9\*]+--*\d*.\d*\s+-*\d\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+([Ll])', line_to_process)
                                    match_move =self.MOVEFLAG == 1 and re.search(r'^\s*([a-zA-Z]+)-[a-zA-Z0-9\*]+--*\d*.\d*\s+0\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)\s+(-*\d*\.\d*)', line_to_process)

                                    match = match_h or match_m or match_l or match_move
                                    if match:
                                        symbol = re.search(r'^\s*([a-zA-Z]+)', line_to_process).group(1)
                                        if debug >= 2: print(f"{symbol}\t{atomindex}")
                                        outatomsymbollist.append(symbol)
                                        outatomlist.append(atomindex)
                                        outatomnumber += 1
                                    
                                    atomindex += 1
                                    line_to_process = next(goutfile, "")
                                
                                self.NATOMS = atomindex - 1
                                if debug >= 1: print(f"There are {self.NATOMS} atoms in gaussian output file {self.FILENAME}.")
                                break
                except IOError as e:
                    raise SystemExit(f"Could not read {self.FILENAME}\n{e}")
                if debug >= 0: print(f"There are {outatomnumber} atoms selected for output structures.")

            try:
                with open(self.STRUCTUREFILE, 'w') as xyzfile:
                    all_coords = []
                    for i, line in enumerate(lines):
                        if re.search(r'(^\s*Z-Matrix\s+orientation:)|(^\s*Standard\s+orientation:)|(^\s*Input\s+orientation:)', line):
                            coords_block = lines[i+5 : i+5+NAtoms]
                            currentXYZ = []
                            j = 0
                            for atom_num in range(1, NAtoms + 1):
                                if j < len(outatomlist) and atom_num == outatomlist[j]:
                                    parts = coords_block[atom_num-1].split()
                                    currentXYZ.extend(map(float, parts[3:]))
                                    j += 1
                            all_coords.append(currentXYZ)

                    if self.OPT == 1:
                        for i, coords in enumerate(all_coords):
                            xyzfile.write(f"{outatomnumber}\n")
                            xyzfile.write(f"ONIOM structure from Gaussian File {self.FILENAME} structure Number {i+1}.\n")
                            for j in range(outatomnumber):
                                xyzfile.write(f"{outatomsymbollist[j]:>10s} {coords[3*j]:20.6f}{coords[3*j+1]:20.6f}{coords[3*j+2]:20.6f}\n")
                    elif all_coords:
                        final_coords = all_coords[-1]
                        xyzfile.write(f"{outatomnumber}\n")
                        xyzfile.write(f"ONIOM structure from Gaussian File {self.FILENAME}\n")
                        for j in range(outatomnumber):
                            xyzfile.write(f"{outatomsymbollist[j]:>10s} {final_coords[3*j]:20.6f}{final_coords[3*j+1]:20.6f}{final_coords[3*j+2]:20.6f}\n")

            except IOError as e:
                raise SystemExit(f"Could not write to {self.STRUCTUREFILE}\n{e}")