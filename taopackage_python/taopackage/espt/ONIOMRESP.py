import re
import math
from .ESSfile import ESSfile
# from .Glib import Glib

class ONIOMRESP(ESSfile):
    """
    Oniom RESP object to facilitate RESP charge fitting.
    """

    def __init__(self):
        super().__init__()
        self.TYPE = "oniom"
        self.PROGRAM = "Gaussian"
        self.G_FILE_NAME = None
        self.OUTPUT_FILE = None
        self.MODE = None
        self.CapH_Num = None
        self.Map_File = None
        self.Have_Map_File = None
        self.Charge_Comp_File = None
        self.Qin_File = None
        self.Step_Num = 0
        self.IS_LOG_FILE = None
        self.IS_JOB_FILE = 0
        self.NAtoms = 0
        self.ATOMSGfile = []
        self.ATOMTYPEGfile = []
        self.PARTIALCHARGGfile = []
        self.ATOMFREEZEFLAGGfile = []
        self.CARTCOORDGfile = []
        self.AtomLayerGfile = []
        self.MovedGfile = []
        self.LineNumGfile = []
        self.Original_Line = []
        self.IsLinkAtom = []
        self.LinkAtomEle = []
        self.LinkAtomType = []
        self.LinkedAtomNum = []
        self.Set_Mid = None
        self.ISTWOLAYER = None
        self.ISTHREELAYER = None
        self.Layers = None
        self.HaveListFile = None
        self.AtomListFile = None
        self.DefaultScale = 0.723886
        self.DefaultLinkAtom = "H"
        self.Element_NUM = []
        self.CARTCOORD = []
        self.Charge = 0
        self.Multiplicity = 1
        self.RESP_charges = []
        self.ATOMNUMGfile = None
        self.NeedNewRESPGfile = []
        self.RESPChargeIndexGfile = []

    def analyze(self):
        self.digest()

    def digest(self):
        if self.MODE == 1:
            self.modeone()
        elif self.MODE == 2:
            self.modetwo()
        elif self.MODE == 3:
            self.modethree()

    def modeone(self):
        """
        Parses a Gaussian ONIOM log file to extract geometry and layer information,
        then generates a new Gaussian input file for a single-point ESP calculation
        on the high-layer (or high+medium layer) model system, adding capping atoms.
        """
        debug = self.DEBUG
        gfile = self.G_FILE_NAME
        outputfile = self.OUTPUT_FILE
        stepnum_req = self.Step_Num
        set_mid = self.Set_Mid
        have_list_file = self.HaveListFile
        atom_list_file = self.AtomListFile

        # --- Part 1: First pass on Gaussian log file to get general info ---
        if debug >= 1:
            print(f"Open Gaussian Log file {gfile} ......\n")

        try:
            with open(gfile, 'r') as logfile:
                content = logfile.read()
        except IOError as e:
            raise SystemExit(f"Could not read {gfile}\n{e}")

        # Extract NAtoms
        natoms_match = re.search(r'^\s*NAtoms=\s*(\d+)', content, re.I | re.M)
        self.NAtoms = int(natoms_match.group(1)) if natoms_match else 0

        # Check for normal termination
        is_normal = True if re.search(r'^\s*Normal\s+termination', content, re.I | re.M) else False

        # Find charge and multiplicity for High and Medium layers
        high_chg_mult_match = re.search(r'^\s*Charge\s*=\s*(-?\d+)\s+Multiplicity\s*=\s*(\d+)\s+for\s+high.+model\s+system', content, re.I | re.M)
        mid_chg_mult_match = re.search(r'^\s*Charge\s*=\s*(-?\d+)\s+Multiplicity\s*=\s*(\d+)\s+for\s+med.+mid\s+system', content, re.I | re.M)
        high_charge = int(high_chg_mult_match.group(1)) if high_chg_mult_match else 0
        high_multiplicity = int(high_chg_mult_match.group(2)) if high_chg_mult_match else 1
        mid_charge = int(mid_chg_mult_match.group(1)) if mid_chg_mult_match else 0
        mid_multiplicity = int(mid_chg_mult_match.group(2)) if mid_chg_mult_match else 1

        # Check for 2-layer or 3-layer ONIOM
        if re.search(r'^\s*ONIOM:\s+gridpoint\s+1\s+method:\s+low\s+system:\s+model', content, re.I | re.M):
            self.ISTWOLAYER = True
            self.ISTHREELAYER = False
            self.Layers = 2
        elif re.search(r'^\s*ONIOM:\s+gridpoint\s+6\s+method:\s+low\s+system:\s+real', content, re.I | re.M):
            self.ISTHREELAYER = True
            self.ISTWOLAYER = False
            self.Layers = 3
        else:
            if debug >= 0:
                print(f"\n Attention: given file {gfile} may not be an ONIOM job.")
                print("Still try to proceed, but please double check log file and output files.")
            self.ISTWOLAYER = False
            self.ISTHREELAYER = False
            self.Layers = 1

        # Count total steps
        orientation_blocks = re.findall(r'^\s*(?:Standard|Z-Matrix)\s+orientation:', content, re.I | re.M)
        total_steps = len(orientation_blocks)

        if not is_normal and debug >= 0:
            print(f"Warning: It occurs that {gfile} does not terminate normally.\n")
            print("Please find out why before you proceed on RESP charges fitting.\n")

        if total_steps > 1 and debug >= 0:
            print(f"\n There are {total_steps - 1} steps optimization in {gfile}.\n")

        # If NAtoms not found, count them manually from an orientation block
        if self.NAtoms == 0:
            if debug >= 0:
                print(f"NAtoms info is not presented in {gfile}. \n\nTrying to find number of atoms in another way...\n\n")
            first_orientation_match = re.search(r'^\s*(?:Standard|Z-Matrix)\s+orientation:.*?-----\n(.*?)^\s*-----', content, re.I | re.M | re.S)
            if first_orientation_match:
                atom_lines = first_orientation_match.group(1).strip().split('\n')
                self.NAtoms = len(atom_lines)

        if debug >= 0:
            print(f"There are {self.NAtoms} atoms in file {gfile}.\n\n")

        # Determine which step geometry to use
        if stepnum_req == 0:
            stepnum = total_steps
        elif stepnum_req >= total_steps:
            if debug >= 0:
                print(f"\n Given step number {stepnum_req} is greater than found step number {total_steps - 1}. Use found step number instead.")
            stepnum = total_steps
        else:
            # In optimization, step N is after the (N+1)th orientation block
            stepnum = stepnum_req + 1

        if total_steps > 1 and debug >= 2:
            print(f"\n The actual step number {stepnum - 1}, geometry after number {stepnum} orientation block is used.\n")

        # --- Part 2: Second pass to extract detailed atom info and coordinates ---
        link_host_ele, link_atom_ele, link_index, host_ele, host_index = [], [], [], [], []
        scale1, scale2, scale3 = [], [], []
        link_host_ele_in, link_atom_ele_in, link_index_in, host_index_in, link_host_layer = [], [], [], [], []

        lines = content.split('\n')
        line_iterator = iter(enumerate(lines))

        step_counter = 0
        in_symbolic_zmtx = False

        for i, line in line_iterator:
            # Extract link atom scaling factors from "ONIOM: Cut" lines
            cut_match_3 = re.search(r'^\s*ONIOM:\s+Cut between\s+([a-zA-Z]+)\s+/[a-zA-Z]+\s+(\d+)\s+and\s+([a-zA-Z]+)\s+(\d+)\s+factor=\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', line, re.I)
            cut_match_2 = re.search(r'^\s*ONIOM:\s+Cut between\s+([a-zA-Z]+)\s+/[a-zA-Z]+\s+(\d+)\s+and\s+([a-zA-Z]+)\s+(\d+)\s+factor=\s+([\d.]+)\s+([\d.]+)', line, re.I)

            if cut_match_3 and self.ISTHREELAYER:
                link_host_ele.append(cut_match_3.group(1))
                link_index.append(int(cut_match_3.group(2)))
                host_ele.append(cut_match_3.group(3))
                host_index.append(int(cut_match_3.group(4)))
                scale1.append(float(cut_match_3.group(5)))
                scale2.append(float(cut_match_3.group(6)))
                scale3.append(float(cut_match_3.group(7)))
            elif cut_match_2 and self.ISTWOLAYER:
                link_host_ele.append(cut_match_2.group(1))
                link_index.append(int(cut_match_2.group(2)))
                host_ele.append(cut_match_2.group(3))
                host_index.append(int(cut_match_2.group(4)))
                scale1.append(float(cut_match_2.group(5)))
                scale2.append(float(cut_match_2.group(6)))

            # Find the start of the input atom specification
            if not in_symbolic_zmtx and 'Symbolic Z-matrix:' in line:
                in_symbolic_zmtx = True
                # Skip charge/multiplicity lines
                lines_to_skip = 6 if self.ISTHREELAYER else 3
                for _ in range(lines_to_skip):
                    next(line_iterator)

                # Read NAtoms lines of atom specifications
                for atom_i in range(self.NAtoms):
                    idx, atom_line = next(line_iterator)
                    self.Original_Line.append(atom_line)
                    self.LineNumGfile.append(idx + 1)

                    link_match = re.search(r'\s*([a-zA-Z]+)-([a-zA-Z0-9*]+)-(-?[\d.]+)\s+(-?\d)\s+[\d.-]+\s+[\d.-]+\s+[\d.-]+\s+([HML])\s+([a-zA-Z]+)-([a-zA-Z0-9*]+)\s+(\d+)', atom_line, re.I)
                    no_link_match = re.search(r'\s*([a-zA-Z]+)-([a-zA-Z0-9*]+)-(-?[\d.]+)\s+(-?\d)\s+[\d.-]+\s+[\d.-]+\s+[\d.-]+\s+([HML])\s*$', atom_line, re.I)

                    if link_match:
                        self.ATOMSGfile.append(link_match.group(1))
                        self.ATOMTYPEGfile.append(link_match.group(2))
                        self.PARTIALCHARGGfile.append(float(link_match.group(3)))
                        self.ATOMFREEZEFLAGGfile.append(int(link_match.group(4)))
                        self.AtomLayerGfile.append(link_match.group(5).upper())
                        self.IsLinkAtom.append(1)
                        self.LinkAtomEle.append(link_match.group(6))
                        self.LinkAtomType.append(link_match.group(7))
                        self.LinkedAtomNum.append(int(link_match.group(8)))
                        # For sanity check
                        link_host_ele_in.append(link_match.group(1))
                        link_atom_ele_in.append(link_match.group(6))
                        link_index_in.append(atom_i + 1)
                        host_index_in.append(int(link_match.group(8)))
                        link_host_layer.append(link_match.group(5).upper())
                    elif no_link_match:
                        self.ATOMSGfile.append(no_link_match.group(1))
                        self.ATOMTYPEGfile.append(no_link_match.group(2))
                        self.PARTIALCHARGGfile.append(float(no_link_match.group(3)))
                        self.ATOMFREEZEFLAGGfile.append(int(no_link_match.group(4)))
                        self.AtomLayerGfile.append(no_link_match.group(5).upper())
                        self.IsLinkAtom.append(0)
                        self.LinkAtomEle.append(None)
                        self.LinkAtomType.append(None)
                        self.LinkedAtomNum.append(None)
                    else: # Append placeholders if line doesn't match
                        for lst in [self.ATOMSGfile, self.ATOMTYPEGfile, self.PARTIALCHARGGfile, self.ATOMFREEZEFLAGGfile, self.AtomLayerGfile]: lst.append(None)
                        for lst in [self.IsLinkAtom, self.LinkAtomEle, self.LinkAtomType, self.LinkedAtomNum]: lst.append(None)


            # Locate and extract coordinates for the desired step
            if re.search(r'^\s*(?:Standard|Z-Matrix)\s+orientation:', line, re.I):
                step_counter += 1
                if step_counter == stepnum:
                    # Skip header lines to get to coordinates
                    for _ in range(4):
                        next(line_iterator)
                    # Read NAtoms lines of coordinates
                    for _ in range(self.NAtoms):
                        _, coord_line = next(line_iterator)
                        parts = coord_line.split()
                        coords = [float(c) for c in parts[3:6]]
                        self.CARTCOORDGfile.extend(coords)
                    break # Found desired geometry, exit main loop

        # --- Part 3: Generate output file ---
        model_atom, model_x, model_y, model_z = [], [], [], []
        model_index = 0

        # --- Branch A: No Atom List File Provided ---
        if not have_list_file:
            # Grab atoms from High layer, and optionally Medium layer
            for i in range(self.NAtoms):
                layer = self.AtomLayerGfile[i]
                is_high = layer in ['H', 'h']
                is_mid = layer in ['M', 'm']
                if is_high or (set_mid and is_mid):
                    model_atom.append(self.ATOMSGfile[i])
                    model_x.append(self.CARTCOORDGfile[3 * i])
                    model_y.append(self.CARTCOORDGfile[3 * i + 1])
                    model_z.append(self.CARTCOORDGfile[3 * i + 2])
                    model_index += 1
            
            # Determine which layer contains host atoms for capping
            chosen_layer = "L" if self.ISTWOLAYER or set_mid else "M"
            
            cap_h_num = 0
            
            # Loop through found link atoms to create caps
            for i in range(len(link_index_in)):
                curr_link_host_idx = link_index[i] - 1
                curr_host_idx = host_index[i] - 1

                # Check if the link's host atom is in the correct layer to be capped
                if self.AtomLayerGfile[curr_link_host_idx].upper() != chosen_layer:
                    continue

                cap_h_num += 1
                scale_factor = scale1[i]

                # Calculate new coordinates for the capping atom (H)
                link_host_coord = self.CARTCOORDGfile[3 * curr_link_host_idx : 3 * curr_link_host_idx + 3]
                host_coord = self.CARTCOORDGfile[3 * curr_host_idx : 3 * curr_host_idx + 3]

                new_x = host_coord[0] + (link_host_coord[0] - host_coord[0]) * scale_factor
                new_y = host_coord[1] + (link_host_coord[1] - host_coord[1]) * scale_factor
                new_z = host_coord[2] + (link_host_coord[2] - host_coord[2]) * scale_factor

                model_atom.append(self.LinkAtomEle[curr_link_host_idx])
                model_x.append(new_x)
                model_y.append(new_y)
                model_z.append(new_z)
                model_index += 1

            # Write the Gaussian input file
            if debug >= 1:
                print(f"Open output file {outputfile} to generate Gaussian input for ESP calculation......\n\n")
            with open(outputfile, 'w') as outfile:
                outfile.write(f"%chk={outputfile}.chk\n")
                outfile.write("%mem=2000MB\n%nprocshared=2\n")
                outfile.write("#p hf/6-31g(d) iop(6/33=2) pop=mk sp test scf=(xqc,tight)\n\n")
                outfile.write(f"Gaussian Calc for RESP fitting based on {gfile}\n")

                if self.ISTWOLAYER:
                    outfile.write("two-layer oniom calculation. H(igh) layer is extracted.\n")
                elif set_mid:
                    outfile.write("three-layer oniom calculation. H(igh) and M(iddle) region are extracted.\n")
                else:
                    outfile.write("three-layer oniom calculation. H(igh) region is extracted.\n")
                
                outfile.write(f"There are {cap_h_num} capping atoms.\n\n")

                charge = mid_charge if set_mid and self.ISTHREELAYER else high_charge
                multiplicity = mid_multiplicity if set_mid and self.ISTHREELAYER else high_multiplicity
                outfile.write(f"{charge}  {multiplicity}\n")

                for i in range(model_index):
                    outfile.write(f"   {model_atom[i]:<4s}{model_x[i]:15.7f} {model_y[i]:15.7f} {model_z[i]:15.7f}\n")
                outfile.write("\n\n")

        # --- Branch B: Atom List File IS Provided ---
        else:
            if debug >= 1:
                print(f"Open atom list file {atom_list_file} ......\n\n")

            # Parse the custom atom list file
            list_atom, list_host, list_scale, list_link_element, has_link = [], [], [], [], []
            try:
                with open(atom_list_file, 'r') as f:
                    atom_list_lines = f.readlines()
            except IOError as e:
                raise SystemExit(f"Could not read {atom_list_file}\n{e}")

            # This complex block handles the '...' range syntax from the Perl script
            processed_lines = []
            skip_mode = False
            for line in atom_list_lines:
                line = line.strip()
                if not line: continue
                if line == '...':
                    skip_mode = True
                    continue
                
                parts = line.split()
                if not skip_mode:
                    processed_lines.append(parts)
                else:
                    start_atom = int(processed_lines[-1][0])
                    end_atom = int(parts[0])
                    
                    # Fill in the range
                    if end_atom > start_atom:
                        for i in range(start_atom + 1, end_atom):
                            processed_lines.append([str(i)])
                    elif start_atom > end_atom:
                        for i in range(start_atom - 1, end_atom, -1):
                            processed_lines.append([str(i)])

                    processed_lines.append(parts)
                    skip_mode = False
            
            # Now parse the processed list
            for parts in processed_lines:
                list_atom.append(int(parts[0]))
                if len(parts) == 1:
                    has_link.append(False)
                    list_host.append(None)
                    list_scale.append(None)
                    list_link_element.append(None)
                else:
                    has_link.append(True)
                    list_host.append(int(parts[1]))
                    list_scale.append(float(parts[2]) if len(parts) > 2 else self.DefaultScale)
                    list_link_element.append(parts[3] if len(parts) > 3 else self.DefaultLinkAtom)

            # Add atoms specified in the list to the model
            for i in range(len(list_atom)):
                atom_idx = list_atom[i] - 1
                model_atom.append(self.ATOMSGfile[atom_idx])
                model_x.append(self.CARTCOORDGfile[3 * atom_idx])
                model_y.append(self.CARTCOORDGfile[3 * atom_idx + 1])
                model_z.append(self.CARTCOORDGfile[3 * atom_idx + 2])
                model_index += 1

            list_link_atom_num = sum(has_link)
            
            # Add capping atoms defined in the list
            for i in range(len(list_atom)):
                if not has_link[i]:
                    continue
                
                curr_host_idx = list_atom[i] - 1
                curr_link_host_idx = list_host[i] - 1 # This is the atom to be replaced by a cap
                scale_factor = list_scale[i]

                link_host_coord = self.CARTCOORDGfile[3 * curr_link_host_idx : 3 * curr_link_host_idx + 3]
                host_coord = self.CARTCOORDGfile[3 * curr_host_idx : 3 * curr_host_idx + 3]

                new_x = host_coord[0] + (link_host_coord[0] - host_coord[0]) * scale_factor
                new_y = host_coord[1] + (link_host_coord[1] - host_coord[1]) * scale_factor
                new_z = host_coord[2] + (link_host_coord[2] - host_coord[2]) * scale_factor

                model_atom.append(list_link_element[i])
                model_x.append(new_x)
                model_y.append(new_y)
                model_z.append(new_z)
                model_index += 1

            # Write the Gaussian input file
            if debug >= 1:
                print(f"Open output file {outputfile} to generate Gaussian input for ESP calculation......\n\n")
            with open(outputfile, 'w') as outfile:
                outfile.write(f"%chk={outputfile}.chk\n")
                outfile.write("%mem=2000MB\n%nprocshared=2\n")
                outfile.write("#p hf/6-31g(d) iop(6/33=2) pop=mk sp test scf=(xqc,tight)\n\n")
                outfile.write(f"Gaussian Calc for RESP fitting based on {gfile}\n")
                outfile.write(f"Atoms are extracted using atom list file {atom_list_file}.\n")
                outfile.write(f"There are {list_link_atom_num} capping atoms added.\n\n")
                outfile.write("0 1\n") # Default charge/multiplicity when using a list file

                for i in range(model_index):
                    outfile.write(f"{model_atom[i]:<4s} {model_x[i]:15.7f} {model_y[i]:15.7f} {model_z[i]:15.7f}\n")
                outfile.write("\n\n")

    def modetwo(self):
        debug = self.DEBUG
        gfile = self.G_FILE_NAME
        outputfile = self.OUTPUT_FILE
        capHnum = self.CapH_Num

        if debug >= 1:
            print(f"Open Gaussian Log file {gfile} ......\n")

        try:
            with open(gfile, 'r') as f:
                lines = f.readlines()
        except IOError as e:
            raise SystemExit(f"Could not read {gfile}\n{e}")

        NAtoms = 0
        isnormal = 0
        for line in lines:
            if not line.strip():
                continue
            if re.search(r'^\s*NAtoms=\s*(\d+)', line, re.I):
                NAtoms = int(re.search(r'^\s*NAtoms=\s*(\d+)', line, re.I).group(1))
            if re.search(r'^\s*Normal\s+termination', line, re.I):
                isnormal = 1
            match = re.search(r'^\s*Charge\s*=\s*(-*\d+)\s+Multiplicity\s*=\s*(\d+)', line, re.I)
            if match:
                if debug >= 1:
                    print(f"In {gfile}, charge is {match.group(1)}, multiplicity is {match.group(2)}.\n")
                self.Charge = int(match.group(1))
                self.Multiplicity = int(match.group(2))

        if isnormal == 0 and debug >= 0:
            print(f"Warning: It occurs that {gfile} does not terminate normally.\n")
            print("Please find out why before you proceed on RESP charges fitting.\n")

        if NAtoms == 0:
            if debug >= 0:
                print(f"NAtoms info is not presented in {gfile}. \n\nTrying to find number of atoms in another way...\n")
            for i, line in enumerate(lines):
                if re.search(r'(^\s*Z-Matrix\s+orientation:)|(^\s*Standard\s+orientation:)|(^\s*Input\s+orientation:)', line, re.I):
                    for j in range(i + 5, len(lines)):
                        if not lines[j].strip() or re.search(r'^\s*-+', lines[j]):
                            break
                        NAtoms += 1
                    break

        if debug >= 0:
            print(f"There are {NAtoms} atoms in file {gfile}.\n")
        self.NAtoms = NAtoms

        # Read atom info from log file
        for i, line in enumerate(lines):
            if re.search(r'(^\s*Z-Matrix\s+orientation:)|(^\s*Standard\s+orientation:)|(^\s*Input\s+orientation:)', line, re.I):
                for j in range(i + 5, i + 5 + NAtoms):
                    parts = lines[j].split()
                    self.Element_NUM.append(int(parts[1]))
                    self.CARTCOORD.extend([float(c) for c in parts[3:]])
                break

        if debug >= 1:
            print(f"Open RESP setup file {outputfile} for writing ......\n")
        try:
            with open(outputfile, 'w') as respfile:
                respfile.write(f"Resp charges fitting for {gfile} with zero charge on last {capHnum} atoms\n\n")
                respfile.write(" &cntrl\n")
                respfile.write(" nmol = 1,\n")
                respfile.write(" ihfree = 1,\n")
                respfile.write(" ioutopt = 1,\n")
                respfile.write(" qwt = 0.0005,\n")
                respfile.write(" &end\n")
                respfile.write("    1.0\n")
                respfile.write("Resp charges fitting setup\n")
                respfile.write(f"{self.Charge:5d}{NAtoms:5d}\n")
                for i in range(NAtoms):
                    respfile.write(f"{self.Element_NUM[i]:5d}{0:5d}\n")
                if capHnum > 0:
                    for i in range(NAtoms - capHnum, NAtoms):
                        respfile.write("    1    0.0\n")
                        respfile.write(f"{1:5d}{i + 1:5d}\n")
                respfile.write("\n\n")
        except IOError as e:
            raise SystemExit(f"Could not write to {outputfile}\n{e}")

        if debug >= 0:
            print(f"Finish writing {outputfile}!\n ")

    def modethree(self):
        debug = self.DEBUG
        gfile = self.G_FILE_NAME
        outputfile = self.OUTPUT_FILE
        qinfile = self.Qin_File
        havemapfile = self.Have_Map_File
        mapfile = self.Map_File
        chgcompfile = self.Charge_Comp_File

        layersatm = {'H': 0, 'M': 0, 'L': 0}

        if debug >= 1:
            print(f"Open Gaussian ONIOM input file {gfile} ......\n")
        try:
            with open(gfile, 'r') as f:
                lines = f.readlines()
        except IOError as e:
            raise SystemExit(f"Could not read {gfile}\n{e}")

        atomindex = 0
        lineindex = 0
        structindicator = 0
        structurestart = 0
        for line in lines:
            lineindex += 1
            if structindicator == 0:
                if re.search(r'^\s*-*\d+\s+\d+', line):
                    if debug >= 3:
                        print(line, end='')
                    structindicator = 1
                    structurestart = lineindex
                continue
            else:
                if not line.strip():
                    break
                if debug >= 6:
                    print(line, end='')
                self.Original_Line.append(line)
                match = re.search(r'^\s*([a-zA-Z]+)-([a-zA-Z0-9\*]+)-(-*\d*\.\d+)\s+(-*[01])\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+(-*\d+\.\d+)\s+([HML])', line)
                if match:
                    if debug >= 5:
                        print(f"{'\t'.join(match.groups())}\t{atomindex}")
                    self.ATOMSGfile.append(match.group(1))
                    self.ATOMTYPEGfile.append(match.group(2))
                    self.PARTIALCHARGGfile.append(float(match.group(3)))
                    self.ATOMFREEZEFLAGGfile.append(int(match.group(4)))
                    self.CARTCOORDGfile.extend([float(c) for c in match.groups()[4:7]])
                    self.AtomLayerGfile.append(match.group(8))
                    self.LineNumGfile.append(lineindex)
                    self.NeedNewRESPGfile.append(0)
                    self.RESPChargeIndexGfile.append(-1)
                    layersatm[match.group(8)] += 1
                    atomindex += 1

        self.ATOMNUMGfile = atomindex
        if debug >= 1:
            print(f"There are {atomindex} atoms in file {gfile}. ")
            print(f"There are {layersatm['H']} atoms in H layer.")
            print(f"There are {layersatm['M']} atoms in M layer.")
            print(f"There are {layersatm['L']} atoms in L layer.")

        if debug >= 0:
            print(f"\nOpen RESP charge file {qinfile} ......\n")
        try:
            with open(qinfile, 'r') as f:
                for line in f:
                    if not line.strip():
                        break
                    self.RESP_charges.extend([float(x) for x in line.split()])
        except IOError as e:
            raise SystemExit(f"Could not read {qinfile}\n{e}")

        totalchgnum = len(self.RESP_charges)
        if debug >= 4:
            print(f"\nRead in {totalchgnum} RESP charges.")

        if not havemapfile:
            if debug >= 0:
                print("No map file provided for atoms need new charges.")
                print(f"Charges will be taken from {qinfile}, and assigned to QM atoms in {gfile} in sequence. \n")
            try:
                with open(gfile, 'r') as oniominfile, open(outputfile, 'w') as oniomoutfile, open(chgcompfile, 'w') as chgcompf:
                    chgcompf.write("Compare old and new charges for following atoms\n")
                    chgcompf.write(f"Old charges from {gfile}. New charges from {qinfile}\n")
                    chgcompf.write(f"{'Atom':>5s}{'Type':>5s}{'OldCharge':>15s}{'NewCharge':>15s}{'SerialNum':>10s}{'LineNum':>10s}{'ChargeNum':>11s}{'Layer':>7s}{'X':>15s}{'Y':>15s}{'Z':>15s}\n")
                    for i in range(structurestart):
                        oniomoutfile.write(next(oniominfile))
                    
                    respchgindex = 0
                    for i in range(atomindex):
                        line = next(oniominfile)
                        if self.AtomLayerGfile[i].upper() == 'H':
                            if debug >= 4:
                                print("-"*66)
                                print(self.Original_Line[i], end='')
                            currnewchg = self.RESP_charges[respchgindex]
                            if debug >= 5:
                                print(f" New charge is {currnewchg}")
                            respchgindex += 1
                            currnewline = self.Original_Line[i]
                            if currnewchg == 0.0:
                                if debug >= 0:
                                    print(f"\nWarning: zero charge 0.000000 will be used for atom {i+1}.")
                                    print(f" Original line:\n {currnewline}")
                                    print(f" located at line {structurestart + i + 1} in {gfile}.\n")
                            currnewline = re.sub(r"-(-*\d*\.\d+)", f"-{currnewchg}", currnewline)
                            if debug >= 4:
                                print(currnewline, end='')
                            oniomoutfile.write(currnewline)
                            chgcompf.write(f"{self.ATOMSGfile[i]:>5s}{self.ATOMTYPEGfile[i]:>5s}{self.PARTIALCHARGGfile[i]:15.7f}{currnewchg:15.7f}{i+1:10d}{self.LineNumGfile[i]:10d}{respchgindex:11d}{self.AtomLayerGfile[i]:>7s}{self.CARTCOORDGfile[3*i]:15.7f}{self.CARTCOORDGfile[3*i+1]:15.7f}{self.CARTCOORDGfile[3*i+2]:15.7f}\n")
                        else:
                            oniomoutfile.write(self.Original_Line[i])
                    if debug >= 4:
                        print("-"*66)
                    for line in oniominfile:
                        oniomoutfile.write(line)
            except IOError as e:
                raise SystemExit(f"File operation failed: {e}")
        else:
            if debug >= 0:
                print(f"Map file {mapfile} was provided for atoms need new charges.")
                print(f"Charges will be taken from {qinfile}, and assigned to atoms in {gfile} using this file. \n")
            if debug >= 0:
                print(f"\nOpen map file {mapfile} ......\n")
            try:
                with open(mapfile, 'r') as f:
                    map_lines = f.readlines()
            except IOError as e:
                raise SystemExit(f"Could not read {mapfile}\n{e}")
            
            # ... rest of the logic for havemapfile == 1