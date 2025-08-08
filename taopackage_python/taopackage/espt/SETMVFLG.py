import re
import math
from .ESSfile import ESSfile
# from .Glib import Glib

class SETMVFLG(ESSfile):
    """
    Oniom files object to reset moving flag in a Gaussian ONIOM input file.
    """

    def __init__(self):
        """The object constructor."""
        super().__init__()
        self.TYPE = "oniom"
        self.PROGRAM = "Gaussian"
        self.VERSION = None
        self.REVISION = None
        self.COMPILE = None
        self.COMPILEDATE = None
        self.LOWMODEL = None
        self.HIGHMODEL = None
        self.LOWREAL = None
        self.LOWREAL_MODEL = None
        self.GJFTEMPLATE = None
        self.OPT = 0
        self.STRUCTURE = 0
        self.STRUCTUREFILE = None
        self.MOVEFLAG = 0
        self.VERBOSE = 0
        self.TEMPLATEINPUT = 0
        self.UseONBCoord = None
        self.ModelGjfFile = None
        self.ModelONBFile = None
        self.ModelNewInput = None
        self.ATOMSModelGjf = []
        self.RESIDUEModelGjf = []
        self.RESIDUENUMModelGjf = []
        self.ATOMTYPEModelGjf = []
        self.ELEMENTNUMModelGjf = []
        self.ELEMENTModelGjf = []
        self.PARTIALCHARGModelGjf = []
        self.CARTCOORDModelGjf = []
        self.ATOMDEFINEModelGjf = []
        self.ATOMFREEZEFLAGModelGjf = []
        self.AtomLayerModelGjf = []
        self.ATOMINRESIDUEModelGjf = []
        self.ORIGINALLINEModelGjf = []
        self.LineNumModelGjf = []
        self.ATOMNUMModelGjf = 0
        self.ATOMNewFREEZEFLAG = []
        self.ModelONBFile = None
        self.ATOMSModelONB = []
        self.RESIDUEModelONB = []
        self.RESIDUENUMModelONB = []
        self.ATOMTYPEModelONB = []
        self.ELEMENTNUMModelONB = []
        self.ELEMENTModelONB = []
        self.PARTIALCHARGModelONB = []
        self.CARTCOORDModelONB = []
        self.ATOMDEFINEModelONB = []
        self.ATOMFREEZEFLAGModelONB = []
        self.ATOMINRESIDUEModelONB = []
        self.ORIGINALLINEModelONB = []
        self.AtomLayerModelONB = []
        self.AtomNameModelONB = []
        self.ATOMINRESIDUE = []
        self.RESIDUEWITHINCORE = []
        self.CORERESIDUE = []
        self.CORERESIDUENAME = []
        self.CORERESIDUENO = None
        self.RESIDFILE = None
        self.NEAR = 6.0
        self.RESIDUENEARCORE = None
        self.COREATOMSID = []
        self.COREATOMSTOT = None
        self.RESIDUEIDLIST = []
        self.RESIDUENAMELIST = []
        self.TOTALRESIDUENUM = None
        self.CARTCOORD4SetFlag = []
        self.TotalMovingAtomsBefore = 0
        self.TotalMovingResiduesBefore = 0
        self.TotalMovingAtomsAfter = 0
        self.TotalMovingResiduesAfter = 0
        self.DefaultModelNewInput = "ONIOM_NEW_Moving_Flag.gjf"
        self.GJFINPUT = None
        self.GJFOUTPUT = None

    def analyze(self):
        self.digest()

    def digest(self):
        debug = self.DEBUG
        modelgjf = self.ModelGjfFile
        modelonb = self.ModelONBFile
        useONBcoord = self.UseONBCoord
        residfile = self.RESIDFILE

        if debug >= 0:
            print(f"\nReading ONIOM input file {modelgjf}...")

        try:
            with open(modelgjf, 'r') as f:
                lines = f.readlines()
        except IOError as e:
            raise SystemExit(f"Could not read {modelgjf}\n{e}")

        structindicator = 0
        atomindex = 0
        lineindex = 0
        atom_lines = []
        for line in lines:
            lineindex += 1
            if structindicator == 0:
                if re.search(r'^\s*-*\d+\s+\d+', line):
                    if debug >= 1:
                        print(line, end='')
                    structindicator = 1
                continue
            else:
                if not line.strip():
                    break
                atom_lines.append((line, lineindex))

        self.CARTCOORD4SetFlag = [0.0] * (len(atom_lines) * 3)
        for line, lineindex in atom_lines:
            self.ORIGINALLINEModelGjf.append(line)
            match = re.search(r'^\s*([a-zA-Z]+)-([a-zA-Z0-9\*]+)-(-*\d*\.\d*)\s+(-*[01])\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+([HMLhml])', line)
            if match:
                if debug >= 3:
                    print(f"{'\t'.join(match.groups())}\t{atomindex}")
                self.ATOMSModelGjf.append(match.group(1))
                self.ATOMTYPEModelGjf.append(match.group(2))
                self.PARTIALCHARGModelGjf.append(float(match.group(3)))
                self.ATOMFREEZEFLAGModelGjf.append(int(match.group(4)))
                coords = [float(c) for c in match.groups()[4:7]]
                self.CARTCOORDModelGjf.extend(coords)
                self.AtomLayerModelGjf.append(match.group(8))
                self.LineNumModelGjf.append(lineindex)
                self.ATOMNewFREEZEFLAG.append(-1)

                if useONBcoord == 0:
                    self.CARTCOORD4SetFlag[3*atomindex : 3*atomindex+3] = coords
                atomindex += 1

        self.ATOMNUMModelGjf = atomindex
        if debug >= 0:
            print(f"There are {atomindex} atoms in file {modelgjf}. ")
            print("Done!\n")

        if debug >= 0:
            print(f"Reading ONIOM ONB file {modelonb}...")
        try:
            with open(modelonb, 'r') as f:
                onb_lines = f.readlines()
        except IOError as e:
            raise SystemExit(f"Could not read {modelonb}\n{e}")

        atomindex = 0
        resindex = -1
        residref = -999999
        resnameref = ""
        for line in onb_lines:
            if not line.strip():
                break
            self.ORIGINALLINEModelONB.append(line)
            match = re.search(r'^\s*([a-zA-Z]+)-([a-zA-Z0-9\*]+)-(-*\d*\.\d+)\s+(-*[01])\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+([HML])\s+(\S+)\s+(\S+)\s+(\d+)', line)
            if match:
                if debug >= 3:
                    print(f"{'\t'.join(match.groups())}\t{atomindex}")
                self.ATOMSModelONB.append(match.group(1))
                self.ATOMTYPEModelONB.append(match.group(2))
                self.PARTIALCHARGModelONB.append(float(match.group(3)))
                self.ATOMFREEZEFLAGModelONB.append(int(match.group(4)))
                coords = [float(c) for c in match.groups()[4:7]]
                self.CARTCOORDModelONB.extend(coords)
                self.AtomLayerModelONB.append(match.group(8))
                self.AtomNameModelONB.append(match.group(9))
                self.RESIDUEModelONB.append(match.group(10))
                self.RESIDUENUMModelONB.append(match.group(11))
                self.ATOMINRESIDUE.append(resindex)

                curresidname = self.RESIDUEModelONB[atomindex]
                curresidnum = self.RESIDUENUMModelONB[atomindex]

                if useONBcoord == 1:
                    self.CARTCOORD4SetFlag[3*atomindex : 3*atomindex+3] = coords
                
                atomindex += 1
                if residref != curresidnum or resnameref != curresidname:
                    resindex += 1
                    self.RESIDUEIDLIST.append(curresidnum)
                    self.RESIDUENAMELIST.append(curresidname)
                    self.RESIDUEWITHINCORE.append(0)
                    residref = curresidnum
                    resnameref = curresidname
                    self.ATOMINRESIDUE[atomindex-1] = resindex
                    if debug >= 2:
                        print(f"Encounter new residue {resindex}, name {curresidname}, index {curresidnum}.")

        if self.ATOMNUMModelGjf != atomindex:
            raise SystemExit(f"There are {atomindex} atoms in {modelonb}, but {self.ATOMNUMModelGjf} atoms in {modelgjf}!\nPlease check!")

        if debug >= 0:
            print(f"There are {atomindex} atoms in file {modelonb}. ")
        resindex += 1
        if debug >= 0:
            print(f"There are {resindex} residues in file {modelonb}.")
        self.TOTALRESIDUENUM = resindex
        if debug >= 0:
            print("Done!\n")

        if debug >= 1:
            print("Sanity check for Model system...")
        for i in range(self.ATOMNUMModelGjf):
            if self.ATOMSModelGjf[i] != self.ATOMSModelONB[i]:
                if debug >= 1:
                    print(f"Atom {i+1} line {self.LineNumModelGjf[i]} in file {modelgjf} is different \n  between {modelgjf} and {modelonb}.")
                    print(f" Original line in {modelgjf} is\n{self.ORIGINALLINEModelGjf[i]}")
                    print(f" Original line in {modelonb} is\n{self.ORIGINALLINEModelONB[i]}\n")

        if debug >= 1:
            print(f"Open {residfile} file for process.")
        try:
            with open(residfile, 'r') as f:
                coreres_lines = f.readlines()
        except IOError as e:
            raise SystemExit(f"Could not read {residfile}\n{e}")

        coreresindex = 0
        for line in coreres_lines:
            if not line.strip():
                continue
            match = re.search(r'\[(.+)\]\s+"(.+)"', line)
            if match:
                self.CORERESIDUENAME.append(match.group(1))
                self.CORERESIDUE.append(match.group(2))
                if debug >= 1:
                    print(f"Read in residue number {coreresindex+1} with residue name as ({match.group(1)}) residue number as ({match.group(2)}) ")
                coreresindex += 1
        
        self.CORERESIDUENO = coreresindex
        if coreresindex == 0:
            raise SystemExit(f"There is no residue number found in file {residfile}, please double check.")
        if debug >= 1:
            print(f"There are {coreresindex} residues in the core region. ")

        coreatomindex = 0
        for i in range(self.ATOMNUMModelGjf):
            if self.atombelong2core(i):
                self.COREATOMSID.append(i)
                coreatomindex += 1
                if debug >= 2:
                    print(f"Atom {i} (in residue {self.RESIDUEModelONB[i]} {self.RESIDUENUMModelONB[i]}) belongs to core region.")
        self.COREATOMSTOT = coreatomindex
        if debug >= 1:
            print(f"There are total {coreatomindex} atoms in the core region.")
        
        self.decideflag()

    def decideflag(self):
        debug = self.DEBUG
        totresiduewithin = 0
        for i in range(self.ATOMNUMModelGjf):
            if self.RESIDUEWITHINCORE[self.ATOMINRESIDUE[i]] == 1:
                continue
            if self.atomwithincore(i):
                self.RESIDUEWITHINCORE[self.ATOMINRESIDUE[i]] = 1
                curresidue = self.ATOMINRESIDUE[i]
                totresiduewithin += 1
                if debug >= 2:
                    print(f"Residue ({curresidue}) is close to core region.")
        
        if debug >= 1:
            print(f"There are {totresiduewithin} residues close to core region (including those residues in the core region). ")
        self.RESIDUENEARCORE = totresiduewithin

        for i in range(self.ATOMNUMModelGjf):
            if self.atombelong2core(i):
                self.ATOMNewFREEZEFLAG[i] = 0
                continue
            if self.RESIDUEWITHINCORE[self.ATOMINRESIDUE[i]] == 1:
                self.ATOMNewFREEZEFLAG[i] = 0

    def atomwithincore(self, atomid):
        debug = self.DEBUG
        for i in range(self.COREATOMSTOT):
            curcoreatom = self.COREATOMSID[i]
            distance = self.atomdistance(atomid, curcoreatom)
            if distance < self.NEAR:
                if debug >= 2:
                    print(f"Atom {atomid} is at least {distance} A to core region. ")
                return True
        if debug >= 2:
            print(f"Atom {atomid} is NOT close to core region. ")
        return False

    def atombelong2core(self, atomid):
        debug = self.DEBUG
        oriname = self.RESIDUEModelONB[atomid]
        oriid = self.RESIDUENUMModelONB[atomid]
        for j in range(self.CORERESIDUENO):
            curname = self.CORERESIDUENAME[j]
            curid = self.CORERESIDUE[j]
            if debug >= 2:
                print(f"Compare ({oriname}) with ({curname}) and ({oriid}) with ({curid})")
            if (curname in oriname or oriname in curname) and (curid in oriid or oriid in curid):
                if debug >= 2:
                    print(f"Match ({oriname}) with ({curname}) and ({oriid}) with ({curid})")
                return True
        return False

    def atomdistance(self, atomid1, atomid2):
        x1, y1, z1 = self.CARTCOORD4SetFlag[3*atomid1 : 3*atomid1+3]
        x2, y2, z2 = self.CARTCOORD4SetFlag[3*atomid2 : 3*atomid2+3]
        return math.sqrt((x1 - x2)**2 + (y1 - y2)**2 + (z1 - z2)**2)

    def flagsetsummary(self):
        debug = self.DEBUG
        totMvAtmB4 = 0
        totMvResB4 = 0
        totMvAtmAft = 0
        totMvResAft = 0
        residref = -999999
        resnameref = ""
        resindex = 0

        for i in range(self.ATOMNUMModelGjf):
            curresidname = self.RESIDUEModelONB[i]
            curresidnum = self.RESIDUENUMModelONB[i]

            if self.ATOMFREEZEFLAGModelGjf[i] == 0: totMvAtmB4 += 1
            if self.ATOMNewFREEZEFLAG[i] == 0: totMvAtmAft += 1

            if residref != curresidnum or resnameref != curresidname:
                resindex += 1
                residref = curresidnum
                resnameref = curresidname
                if self.ATOMFREEZEFLAGModelGjf[i] == 0: totMvResB4 += 1
                if self.ATOMNewFREEZEFLAG[i] == 0: totMvResAft += 1

        self.TotalMovingAtomsBefore = totMvAtmB4
        self.TotalMovingResiduesBefore = totMvResB4
        self.TotalMovingAtomsAfter = totMvAtmAft
        self.TotalMovingResiduesAfter = totMvResAft

        if debug >= 0:
            print(f"\nIn file {self.ModelGjfFile}, there are {totMvAtmB4} atoms, {totMvResB4} residues subject to geometry optimization.")
            print(f"\nAfter reset, there are {totMvAtmAft} atoms, {totMvResAft} residues subject to geometry optimization.\n")

    def write_model_oniom(self):
        debug = self.DEBUG
        modelnewgjf = self.ModelNewInput

        if debug >= 0:
            print(f"Open {modelnewgjf} to write new ONIOM input file...")
        
        try:
            with open(self.ModelGjfFile, 'r') as inputfile, open(modelnewgjf, 'w') as outputgjffile:
                input_iter = iter(inputfile)
                for line in input_iter:
                    outputgjffile.write(line)
                    if re.search(r'^\s*-*\d+\s+\d+', line):
                        break
                
                for i in range(self.ATOMNUMModelGjf):
                    currline = next(input_iter)
                    if self.ATOMFREEZEFLAGModelGjf[i] == self.ATOMNewFREEZEFLAG[i]:
                        outputgjffile.write(currline)
                        continue
                    
                    moveflag = self.ATOMNewFREEZEFLAG[i]
                    if debug >= 1:
                        print(f"\nAtom {i+1} {self.ATOMSModelGjf[i]} in residue {self.RESIDUEModelONB[i]} change flag from {self.ATOMFREEZEFLAGModelGjf[i]} to {moveflag}.")
                    if debug >= 2:
                        print(f"Before the line is \n{currline}")

                    if moveflag == 0:
                        new_line = re.sub(r'\s(-*[01])\s', f'  {moveflag} ', currline)
                    else:
                        new_line = re.sub(r'\s(-*[01])\s', f' {moveflag} ', currline)
                    
                    if debug >= 2:
                        print(f"After substitution the line is \n{new_line}")
                    outputgjffile.write(new_line)

                for line in input_iter:
                    outputgjffile.write(line)

        except IOError as e:
            raise SystemExit(f"File operation failed: {e}")