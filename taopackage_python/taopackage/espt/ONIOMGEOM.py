import re
import math
from .ESSfile import ESSfile

class ONIOMGEOM(ESSfile):
    def __init__(self):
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

        self.ModelGjfFile = None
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
        self.MovedModelGjf = []
        self.ProdIndexModelGjf = []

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

        self.ProdGjfFile = None
        self.ATOMSProdGjf = []
        self.RESIDUEProdGjf = []
        self.RESIDUENUMProdGjf = []
        self.ATOMTYPEProdGjf = []
        self.ELEMENTNUMProdGjf = []
        self.ELEMENTProdGjf = []
        self.PARTIALCHARGProdGjf = []
        self.CARTCOORDProdGjf = []
        self.ATOMDEFINEProdGjf = []
        self.ATOMFREEZEFLAGProdGjf = []
        self.ATOMINRESIDUEProdGjf = []
        self.ORIGINALLINEProdGjf = []
        self.AtomLayerProdGjf = []
        self.LineNumProdGjf = []
        self.ATOMNUMProdGjf = 0
        self.InModelProdGjf = []
        self.NeedReplaceProdGjf = []
        self.ModelAtmIndexProdGjf = []
        
        self.ProdONBFile = None
        self.ATOMSProdONB = []
        self.RESIDUEProdONB = []
        self.RESIDUENUMProdONB = []
        self.ATOMTYPEProdONB = []
        self.ELEMENTNUMProdONB = []
        self.ELEMENTProdONB = []
        self.PARTIALCHARGProdONB = []
        self.CARTCOORDProdONB = []
        self.ATOMDEFINEProdONB = []
        self.ATOMFREEZEFLAGProdONB = []
        self.ATOMINRESIDUEProdONB = []
        self.ORIGINALLINEProdONB = []
        self.AtomLayerProdONB = []
        self.AtomNameProdONB = []
        
        self.ProdNewInput = None
        self.DefaultProdNewInput = "Prod_ONIOM_NEW.gjf"

        self.GJFINPUT = None
        self.GJFOUTPUT = None
        self.STRUCTURENUMBER = 0
        
        self.tolerance = 0.0001
        self.atomprod = None
        self.atmtypprod = None
        self.chgprod = None
        self.moveprod = None
        self.layerprod = None
        self.coordprod = None

    def analyze(self):
        self.digest()

    def digest(self):
        modelgjf = self.ModelGjfFile
        modelonb = self.ModelONBFile
        prodgjf = self.ProdGjfFile
        prodonb = self.ProdONBFile
        prodnewgjf = self.ProdNewInput
        tol = self.tolerance

        if self.DEBUG >= 0:
            print(f"Reading Model system ONIOM input file {modelgjf}...")

        # Read Model GJF input file
        with open(modelgjf, 'r') as f:
            struct_indicator = 0
            atom_index = 0
            line_index = 0
            for line in f:
                line_index += 1
                if struct_indicator == 0:
                    if re.match(r"^\s*-*\d+\s+\d+\s+-*\d+\s+\d+", line):
                        if self.DEBUG >= 1:
                            print(line)
                        struct_indicator = 1
                    continue
                else:
                    if not line.strip():
                        break
                    self.ORIGINALLINEModelGjf.append(line)
                    match = re.match(r"^\s*([a-zA-Z]+)-([a-zA-Z0-9\*]+)-(-*\d*\.\d+)\s+(-*[01])\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+([HMLhml])", line)
                    if match:
                        if self.DEBUG >= 3:
                            print(f"{match.group(1)}\t{match.group(2)}\t{match.group(3)}\t{match.group(4)}\t{match.group(5)}\t{match.group(6)}\t{match.group(7)}\t{match.group(8)}\t{atom_index}")
                        self.ATOMSModelGjf.append(match.group(1))
                        self.ATOMTYPEModelGjf.append(match.group(2))
                        self.PARTIALCHARGModelGjf.append(float(match.group(3)))
                        self.ATOMFREEZEFLAGModelGjf.append(int(match.group(4)))
                        self.CARTCOORDModelGjf.extend([float(match.group(5)), float(match.group(6)), float(match.group(7))])
                        self.AtomLayerModelGjf.append(match.group(8))
                        self.MovedModelGjf.append(0)
                        self.ProdIndexModelGjf.append(0)
                        self.LineNumModelGjf.append(line_index)
                        atom_index += 1
                    else:
                        raise ValueError(f"Could not parse line in {modelgjf}: {line}")
            self.ATOMNUMModelGjf = atom_index
        
        if self.DEBUG >= 0:
            print(f"There are {self.ATOMNUMModelGjf} atoms in file {modelgjf}. ")
            print("Done!")

        if self.DEBUG >= 0:
            print(f"Reading Production system ONIOM input file {prodgjf}...")

        # Read Prod GJF input file
        with open(prodgjf, 'r') as f:
            struct_indicator = 0
            atom_index = 0
            line_index = 0
            for line in f:
                line_index += 1
                if struct_indicator == 0:
                    if re.match(r"^\s*-*\d+\s+\d+\s+-*\d+\s+\d+", line):
                        if self.DEBUG >= 1:
                            print(line)
                        struct_indicator = 1
                    continue
                else:
                    if not line.strip():
                        break
                    self.ORIGINALLINEProdGjf.append(line)
                    match = re.match(r"^\s*([a-zA-Z]+)-([a-zA-Z0-9\*]+)-(-*\d*\.\d+)\s+(-*[01])\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+([HMLhml])", line)
                    if match:
                        if self.DEBUG >= 3:
                            print(f"{match.group(1)}\t{match.group(2)}\t{match.group(3)}\t{match.group(4)}\t{match.group(5)}\t{match.group(6)}\t{match.group(7)}\t{match.group(8)}\t{atom_index}")
                        self.ATOMSProdGjf.append(match.group(1))
                        self.ATOMTYPEProdGjf.append(match.group(2))
                        self.PARTIALCHARGProdGjf.append(float(match.group(3)))
                        self.ATOMFREEZEFLAGProdGjf.append(int(match.group(4)))
                        self.CARTCOORDProdGjf.extend([float(match.group(5)), float(match.group(6)), float(match.group(7))])
                        self.AtomLayerProdGjf.append(match.group(8))
                        self.LineNumProdGjf.append(line_index)
                        self.InModelProdGjf.append(0)
                        self.NeedReplaceProdGjf.append(0)
                        self.ModelAtmIndexProdGjf.append(0)
                        atom_index += 1
                    else:
                        raise ValueError(f"Could not parse line in {prodgjf}: {line}")
            self.ATOMNUMProdGjf = atom_index

        if self.DEBUG >= 0:
            print(f"There are {self.ATOMNUMProdGjf} atoms in file {prodgjf}. ")
            print("Done!")

        if self.DEBUG >= 0:
            print(f"Reading Model system ONIOM ONB file {modelonb}...")

        # Read Model ONB input file
        with open(modelonb, 'r') as f:
            atom_index = 0
            for line in f:
                if not line.strip():
                    break
                self.ORIGINALLINEModelONB.append(line)
                match = re.match(r"^\s*([a-zA-Z]+)-([a-zA-Z0-9\*]+)-(-*\d*\.\d+)\s+(-*[01])\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+([HML])\s+(\S+)\s+(\S+)\s+(\d+)", line)
                if match:
                    if self.DEBUG >= 3:
                        print(f"{match.group(1)}\t{match.group(2)}\t{match.group(3)}\t{match.group(4)}\t{match.group(5)}\t{match.group(6)}\t{match.group(7)}\t{match.group(8)}\t{match.group(9)}\t{match.group(10)}\t{match.group(11)}\t{atom_index}")
                    self.ATOMSModelONB.append(match.group(1))
                    self.ATOMTYPEModelONB.append(match.group(2))
                    self.PARTIALCHARGModelONB.append(float(match.group(3)))
                    self.ATOMFREEZEFLAGModelONB.append(int(match.group(4)))
                    self.CARTCOORDModelONB.extend([float(match.group(5)), float(match.group(6)), float(match.group(7))])
                    self.AtomLayerModelONB.append(match.group(8))
                    self.AtomNameModelONB.append(match.group(9))
                    self.RESIDUEModelONB.append(match.group(10))
                    self.RESIDUENUMModelONB.append(int(match.group(11)))
                    atom_index += 1
                else:
                    raise ValueError(f"Could not parse line in {modelonb}: {line}")
            
            if self.ATOMNUMModelGjf != atom_index:
                raise ValueError(f"There are {atom_index} atoms in {modelonb}, but {self.ATOMNUMModelGjf} atoms in {modelgjf}!")

        if self.DEBUG >= 0:
            print(f"There are {atom_index} atoms in file {modelonb}. ")
            print("Done!")

        if self.DEBUG >= 0:
            print(f"Reading production system ONIOM ONB file {prodonb}...")

        # Read Production ONB input file
        with open(prodonb, 'r') as f:
            atom_index = 0
            for line in f:
                if not line.strip():
                    break
                self.ORIGINALLINEProdONB.append(line)
                match = re.match(r"^\s*([a-zA-Z]+)-([a-zA-Z0-9\*]+)-(-*\d*\.\d+)\s+(-*[01])\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+([HML])\s+(\S+)\s+(\S+)\s+(\d+)", line)
                if match:
                    if self.DEBUG >= 3:
                        print(f"{match.group(1)}\t{match.group(2)}\t{match.group(3)}\t{match.group(4)}\t{match.group(5)}\t{match.group(6)}\t{match.group(7)}\t{match.group(8)}\t{match.group(9)}\t{match.group(10)}\t{match.group(11)}\t{atom_index}")
                    self.ATOMSProdONB.append(match.group(1))
                    self.ATOMTYPEProdONB.append(match.group(2))
                    self.PARTIALCHARGProdONB.append(float(match.group(3)))
                    self.ATOMFREEZEFLAGProdONB.append(int(match.group(4)))
                    self.CARTCOORDProdONB.extend([float(match.group(5)), float(match.group(6)), float(match.group(7))])
                    self.AtomLayerProdONB.append(match.group(8))
                    self.AtomNameProdONB.append(match.group(9))
                    self.RESIDUEProdONB.append(match.group(10))
                    self.RESIDUENUMProdONB.append(int(match.group(11)))
                    atom_index += 1
                else:
                    raise ValueError(f"Could not parse line in {prodonb}: {line}")
            
            if self.ATOMNUMProdGjf != atom_index:
                raise ValueError(f"There are {atom_index} atoms in {prodonb}, but {self.ATOMNUMProdGjf} atoms in {prodgjf}!")

        if self.DEBUG >= 0:
            print(f"There are {atom_index} atoms in file {prodonb}. ")
            print("Done!")

        # Sanity check for Model system
        if self.DEBUG >= 0:
            print("Sanity check for Model system...")
        for i in range(self.ATOMNUMModelGjf):
            if self.ATOMSModelGjf[i] != self.ATOMSModelONB[i]:
                if self.DEBUG >= 0:
                    print(f"Atom {i+1} line {self.LineNumModelGjf[i]} in file {modelgjf} is different \n  between {modelgjf} and {modelonb}.\n")
                    print(f" Original line in {modelgjf} is\n{self.ORIGINALLINEModelGjf[i]}")
                    print(f" Original line in {modelonb} is\n{self.ORIGINALLINEModelONB[i]}\n\n")
        if self.DEBUG >= 0:
            print("Done!")

        # Sanity check for Production system
        if self.DEBUG >= 0:
            print("Sanity check for Production system...")
        for i in range(self.ATOMNUMProdGjf):
            if self.ATOMSProdGjf[i] != self.ATOMSProdONB[i]:
                if self.DEBUG >= 0:
                    print(f"Atom {i+1} line {self.LineNumProdGjf[i]} in file {prodgjf} is different \n  between {prodgjf} and {prodonb}.\n")
                    print(f" Original line in {prodgjf} is\n{self.ORIGINALLINEProdGjf[i]}")
                    print(f" Original line in {prodonb} is\n{self.ORIGINALLINEProdONB[i]}\n\n")
        if self.DEBUG >= 0:
            print("Done!")

        # Check each atom in model system if it moved from its original position in ONB file or not
        if self.DEBUG >= 0:
            print("Check each atom in model system if it moved from its original position in ONB file...")
        for i in range(self.ATOMNUMModelGjf):
            distance = self.atom_distance(self.CARTCOORDModelGjf[3*i], self.CARTCOORDModelGjf[3*i+1],
                                          self.CARTCOORDModelGjf[3*i+2],
                                          self.CARTCOORDModelONB[3*i], self.CARTCOORDModelONB[3*i+1],
                                          self.CARTCOORDModelONB[3*i+2])
            if distance > tol:
                self.MovedModelGjf[i] = 1
                if self.DEBUG >= 1:
                    print(f"Atom {i+1} in model system moved by {distance}.\n")
        if self.DEBUG >= 0:
            print("Done!")

        # Looking for corresponding atom in production system for each atom in model system
        #  if it moved from its original position in ONB file
        if self.DEBUG >= 0:
            print("Looking for corresponding atom in production system for each atom in model system\n")
            print(" if it moved from its original position in ONB file...\n")
        for i in range(self.ATOMNUMModelGjf):
            if self.MovedModelGjf[i] == 0:
                continue
            
            prod_index = self.FindModelAtomInProd(i)
            self.ProdIndexModelGjf[i] = prod_index

            self.InModelProdGjf[prod_index] = 1
            self.ModelAtmIndexProdGjf[prod_index] = i

            if self.MovedModelGjf[i] == 1:
                self.NeedReplaceProdGjf[prod_index] = 1
            
            if self.DEBUG >= 2:
                print(f"Match atom {i+1} in model system and atom {prod_index+1} in production system.\n")

            # Sanity check for matched atom pair
            if self.DEBUG >= 2:
                print("Sanity check for matched atoms\n")
            
            j = self.ProdIndexModelGjf[i]
            mismatch = 0
            if self.ATOMSModelGjf[i] != self.ATOMSProdGjf[j]:
                if self.DEBUG >= 1:
                    print(f"Atom mismatch: model atom {i+1} ({self.ATOMSModelGjf[i]}) : Production atom {j+1} ({self.ATOMSProdGjf[j]})\n")
                mismatch = 1
            if self.ATOMTYPEModelGjf[i] != self.ATOMTYPEProdGjf[j]:
                if self.DEBUG >= 1:
                    print(f"Atom type mismatch: model atom {i+1} ({self.ATOMTYPEModelGjf[i]}) : Production atom {j+1} ({self.ATOMTYPEProdGjf[j]})\n")
                mismatch = 1
            if self.PARTIALCHARGModelGjf[i] != self.PARTIALCHARGProdGjf[j]:
                if self.DEBUG >= 1:
                    print(f"Partial charge mismatch: model atom {i+1} ({self.PARTIALCHARGModelGjf[i]}) : Production atom {j+1} ({self.PARTIALCHARGProdGjf[j]})\n")
                mismatch = 1
            if self.ATOMFREEZEFLAGModelGjf[i] != self.ATOMFREEZEFLAGProdGjf[j]:
                if self.DEBUG >= 1:
                    print(f"Moving flag mismatch: model atom {i+1} ({self.ATOMFREEZEFLAGModelGjf[i]}) : Production atom {j+1} ({self.ATOMFREEZEFLAGProdGjf[j]})\n")
                mismatch = 1
            if self.AtomLayerModelGjf[i] != self.AtomLayerProdGjf[j]:
                if self.DEBUG >= 1:
                    print(f"Layer setup mismatch: model atom {i+1} ({self.AtomLayerModelGjf[i]}) : Production atom {j+1} ({self.AtomLayerProdGjf[j]})\n")
                mismatch = 1
            
            if mismatch == 1:
                if self.DEBUG >= 1:
                    print(f" Original line in {self.ModelGjfFile} line({self.LineNumModelGjf[i]}) is \n{self.ORIGINALLINEModelGjf[i]}")
                    print(f" Original line in {self.ProdGjfFile} line({self.LineNumProdGjf[j]}) is \n{self.ORIGINALLINEProdGjf[j]}\n")
        if self.DEBUG >= 0:
            print("Done!")

    def FindModelAtomInProd(self, atomindex):
        # ... (translation of the FindModelAtomInProd subroutine) ...
        debug = self.DEBUG
        modelgjf = self.ModelGjfFile
        modelonb = self.ModelONBFile
        prodgjf = self.ProdGjfFile
        prodonb = self.ProdONBFile

        for i in range(self.ATOMNUMProdGjf):
            distance = self.atom_distance(self.CARTCOORDModelONB[3*atomindex], self.CARTCOORDModelONB[3*atomindex+1],
                                          self.CARTCOORDModelONB[3*atomindex+2],
                                          self.CARTCOORDProdONB[3*i], self.CARTCOORDProdONB[3*i+1],
                                          self.CARTCOORDProdONB[3*i+2])
            
            if distance > self.tolerance:
                continue

            # Sanity check for matched atom pair.
            if self.ATOMSModelONB[atomindex] != self.ATOMSProdONB[i]:
                if debug >= 0:
                    print(f"Atom {atomindex+1} line {self.LineNumProdGjf[atomindex]} in {self.ModelGjfFile} in file {modelgjf} is different \n  between {modelonb} and {prodonb}.\n")
                    print(f" Line number in {prodgjf} is {self.LineNumProdGjf[i]}.\n")
                    print(f" Original line in {modelgjf} is\n{self.ORIGINALLINEModelGjf[atomindex]}")
                    print(f" Original line in {modelonb} is\n{self.ORIGINALLINEModelONB[atomindex]}")
                    print(f" Original line in {prodgjf} is\n{self.ORIGINALLINEProdGjf[i]}")
                    print(f" Original line in {prodonb} is\n{self.ORIGINALLINEProdONB[i]}\n")
                
            return i
        
        if debug >= 0:
            print(f"Could not match any atom in production system to atom {atomindex+1} in model system.\n")
            print(f"This atom is located at line {self.LineNumModelGjf[atomindex]} in {self.ModelGjfFile}.\n")
            print(f"Original line in {self.ModelGjfFile} is \n{self.ORIGINALLINEModelGjf[atomindex]}")
            print("Program ends here.\n")
        raise SystemExit("Could not find matching atom in production system.")

    def atom_distance(self, x1, y1, z1, x2, y2, z2):
        return math.sqrt((x1 - x2)**2 + (y1 - y2)**2 + (z1 - z2)**2)

    def write_prod_oniom(self):
        # ... (translation of the writeprodoniom subroutine) ...
        debug = self.DEBUG
        prodnewgjf = self.ProdNewInput

        if debug >= 0:
            print(f"Open {prodnewgjf} to write new ONIOM input file...")

        with open(self.ProdGjfFile, 'r') as infile, open(prodnewgjf, 'w') as outfile:
            # Keep everything before atom list
            for line in infile:
                outfile.write(line)
                if re.match(r"^\s*-*\d+\s+\d+\s+-*\d+\s+\d+", line):
                    break
            
            for i in range(self.ATOMNUMProdGjf):
                curr_line = next(infile)
                
                # Use original line if no replacement needed
                if self.NeedReplaceProdGjf[i] == 0:
                    outfile.write(curr_line)
                    continue
                
                # If replacement needed, take info from Model ONIOM input file as default
                model_index = self.ModelAtmIndexProdGjf[i]
                
                atom = self.ATOMSModelGjf[model_index]
                atom_typ = self.ATOMTYPEModelGjf[model_index]
                partial_charge = self.PARTIALCHARGModelGjf[model_index]
                move_flag = self.ATOMFREEZEFLAGModelGjf[model_index]
                layer = self.AtomLayerModelGjf[model_index]

                x = self.CARTCOORDModelGjf[3*model_index]
                y = self.CARTCOORDModelGjf[3*model_index+1]
                z = self.CARTCOORDModelGjf[3*model_index+2]

                # Use setup from Production input file if flags are set
                if self.atomprod == 1:
                    atom = self.ATOMSProdGjf[i]
                if self.atmtypprod == 1:
                    atom_typ = self.ATOMTYPEProdGjf[i]
                if self.chgprod == 1:
                    partial_charge = self.PARTIALCHARGProdGjf[i]
                if self.moveprod == 1:
                    move_flag = self.ATOMFREEZEFLAGProdGjf[i]
                if self.layerprod == 1:
                    layer = self.AtomLayerProdGjf[i]
                if self.coordprod == 1:
                    x = self.CARTCOORDProdGjf[3*i]
                    y = self.CARTCOORDProdGjf[3*i+1]
                    z = self.CARTCOORDProdGjf[3*i+2]
                
                if debug >= 2:
                    print(f"Before the line is \n{curr_line}")
                
                # Substitute values into the line
                # This part is tricky due to fixed-width fields and potential variations.
                # A more robust solution might involve parsing the line into components
                # and then re-assembling it. For now, I'll try direct regex substitution
                # similar to Perl, but it might be fragile.
                
                # Regex to capture element-atomtype-charge, freeze flag, and coordinates with layer
                # This regex needs to be very precise to avoid unintended replacements.
                # Assuming the format is consistent:
                # Element-AtomType-Charge   FreezeFlag   X   Y   Z   Layer
                
                # Example line: C-CT--0.122638       0     50.42455   35.15176   58.6587  L
                
                # Replace element-atomtype-charge part
                curr_line = re.sub(r"([a-zA-Z]{1,3})-([a-zA-Z0-9\*]{0,2})-(-*\d*\.\d+)", f"{atom}-{atom_typ}-{partial_charge}", curr_line, 1)
                
                # Replace freeze flag
                curr_line = re.sub(r"\s(-*[01])\s", f" {move_flag} ", curr_line, 1)
                
                # Replace coordinates and layer
                curr_line = re.sub(r"\s(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+([HML])", f" {x:15.7f} {y:15.7f} {z:15.7f} {layer}", curr_line, 1)

                if debug >= 2:
                    print(f"After substitution the line is \n{curr_line}")
                
                outfile.write(curr_line)
            
            # Write remaining lines from the input file
            for line in infile:
                outfile.write(line)
