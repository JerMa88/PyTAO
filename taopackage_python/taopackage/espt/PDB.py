import re
import math
from .ESSfile import ESSfile
from .AMBERFF import AMBERFF

class PDB(ESSfile):
    def __init__(self):
        super().__init__()
        self.PROGRAM = "PDB"
        self.TYPE = "pdb"
        self.ROUTE = None
        self.KEYWORDS = []
        self.ATOMS = []
        self.RESIDUE = []
        self.RESIDUENUM = []
        self.ATOMTYPE = []
        self.ELEMENTNUM = []
        self.ELEMENT = []
        self.PARTIALCHARG = []
        self.CARTCOORD = []
        self.ATOMDEFINE = []
        self.ATOMFREEZEFLAG = []
        self.ATOMINRESIDUE = []
        self.ORIGINALLINE = []
        self.CORERESIDUE = []
        self.CORERESIDUENAME = []
        self.CORERESIDUENO = None
        self.RESIDFILE = None
        self.NEAR = None
        self.CORESET = None
        self.RESIDUENEARCORE = None
        self.COREATOMSID = []
        self.COREATOMSTOT = None
        self.RESIDUEIDLIST = []
        self.RESIDUENAMELIST = []
        self.RESIDUEWITHINCORE = []
        self.TOTALRESIDUENUM = None
        self.CHARGE = None
        self.EELEC = None
        self.MULTIPLICITY = None
        self.NATOMS = None

    def analyze(self, filename):
        self.prepare(filename)
        self.digest()

    def digest(self):
        debug = self.DEBUG
        amberff_obj = AMBERFF()

        if self.RESIDFILE == "THERE_IS_NO_CORE_RESIDUE_SET_HERE":
            if debug >= 0:
                print("\nNo core residues list provided. All atom are free to move (0) during geometry optimization.\n")
            self.CORESET = 0
        else:
            if debug >= 0:
                print(f"\nCore residues list file {self.RESIDFILE} provided.\n")
                print(f"All residues within {self.NEAR} angstroms from core region are free to move (0) during geometry optimization.\n")
            self.CORESET = 1

        if self.CORESET == 1:
            if debug >= 1:
                print(f"\nOpen {self.RESIDFILE} file for process.\n")
            with open(self.RESIDFILE, 'r') as f:
                coreres_index = 0
                for line in f:
                    if not line.strip():
                        continue
                    match = re.match(r'^\[(.+)\]\s+"(.+)"', line)
                    if match:
                        self.CORERESIDUENAME.append(match.group(1))
                        self.CORERESIDUE.append(match.group(2))
                        coreres_index += 1
                        if debug >= 1:
                            print(f"\nRead in residue number {coreres_index} with residue name as ({match.group(1)}) residue number as ({match.group(2)}) \n")
            self.CORERESIDUENO = coreres_index
            if coreres_index == 0:
                print(f"\nThere is no residue number found in file {self.RESIDFILE}, please double check.\n")
                raise SystemExit()
            if debug >= 1:
                print(f"\nThere are {coreres_index} residues in the core region. \n")

        if debug >= 1:
            print(f"\nOpen {self.FILENAME} file for process.\n")
        with open(self.FILENAME, 'r') as f:
            counter = 0
            res_index = -1
            resid_ref = -999999
            resname_ref = ""
            for line in f:
                if debug >= 3:
                    print(line)
                if re.match(r"^ATOM\s+\d+" , line) or re.match(r"^HETATM\s+\d+", line):
                    self.ORIGINALLINE.append(line)
                    if re.match(r"^ATOM\s+\d+", line):
                        match = re.match(r"^ATOM\s+\d+\s+(\S+)\s+(\S+)\s+(\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)", line)
                    else:
                        match = re.match(r"^HETATM\s+\d+\s+(\S+)\s+(\S+)\s+(\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)", line)
                    
                    if match:
                        cur_atom_name = match.group(1)
                        cur_resid_name = match.group(2)
                        cur_resid_num = int(match.group(3))
                        cur_X = float(match.group(4))
                        cur_Y = float(match.group(5))
                        cur_Z = float(match.group(6))

                        if re.match(r"^[0-9]", cur_atom_name):
                            if debug >= 1:
                                print(f"Found nonstandard atom name {cur_atom_name} in residue {cur_resid_name}.\n")
                            cur_atom_name = re.sub(r"^([0-9])(\S+)", r"\\2\\1", cur_atom_name)
                            if debug >= 1:
                                print(f"\nNew atom name {cur_atom_name} to meet AMBER standard name.\n")

                        if amberff_obj.residue_exists(cur_resid_name):
                            cur_atm_typ = amberff_obj.atom_type(cur_resid_name, cur_atom_name)
                            cur_ele_num = amberff_obj.element_number(cur_resid_name, cur_atom_name)
                            cur_par_chg = amberff_obj.partial_charge(cur_resid_name, cur_atom_name)
                            atom_defined = 1
                        else:
                            if debug >= 0:
                                print(f"\nResidue {cur_resid_name:6s} does not exist in database. Atom with name {cur_atom_name:5s} may not be defined.\n")
                            cur_atm_typ = "UDF"
                            cur_ele_num = "UDF"
                            cur_par_chg = 0.0
                            atom_defined = 0
                            cur_ele_num = 1

                        self.ATOMS.append(cur_atom_name)
                        self.RESIDUE.append(cur_resid_name)
                        self.RESIDUENUM.append(cur_resid_num)
                        self.ATOMTYPE.append(cur_atm_typ if cur_atm_typ is not None else "UDF")
                        self.PARTIALCHARG.append(cur_par_chg if cur_par_chg is not None else 0.0000)
                        self.ELEMENTNUM.append(cur_ele_num if cur_ele_num is not None else "UDF")
                        self.ELEMENT.append(self.atom_convert(cur_ele_num) if cur_ele_num is not None else "UDF")
                        self.ATOMDEFINE.append(atom_defined)
                        self.CARTCOORD.extend([cur_X, cur_Y, cur_Z])
                        self.ATOMINRESIDUE.append(res_index)

                        if self.CORESET == 1:
                            self.ATOMFREEZEFLAG.append(-1)
                        else:
                            self.ATOMFREEZEFLAG.append(0)

                        counter += 1

                        if not (resid_ref == cur_resid_num and resname_ref == cur_resid_name):
                            res_index += 1
                            self.RESIDUEIDLIST.append(cur_resid_num)
                            self.RESIDUENAMELIST.append(cur_resid_name)
                            self.RESIDUEWITHINCORE.append(0)
                            resid_ref = cur_resid_num
                            resname_ref = cur_resid_name
                            self.ATOMINRESIDUE[counter-1] = res_index
                            if debug >= 2:
                                print(f"\nEncounter new residue {res_index}, name {cur_resid_name}, index {cur_resid_num}.\n")

            self.TOTALRESIDUENUM = res_index + 1
            self.NATOMS = counter
            if debug >= 0:
                print(f"\nThere are {self.TOTALRESIDUENUM} residues in the PDB file.\n")
                print(f"\nThere are {self.NATOMS} atoms in the given PDB files.\n")

            if self.CORESET == 1:
                core_atom_index = 0
                for i in range(self.NATOMS):
                    if self.atom_belong_to_core(i):
                        self.COREATOMSID.append(i)
                        core_atom_index += 1
                        if debug >= 2:
                            print(f"\nAtom {i} (in residue {self.RESIDUE[i]} {self.RESIDUENUM[i]}) belongs to core region.\n")
                self.COREATOMSTOT = core_atom_index
                if debug >= 1:
                    print(f"\nThere are total {core_atom_index} atoms in the core region.\n")
                self.decide_flag()

    def decide_flag(self):
        debug = self.DEBUG
        tot_residue_within = 0

        if self.CORESET == 0:
            return

        for i in range(self.NATOMS):
            if self.RESIDUEWITHINCORE[self.ATOMINRESIDUE[i]] == 1:
                continue
            if self.atom_within_core(i):
                self.RESIDUEWITHINCORE[self.ATOMINRESIDUE[i]] = 1
                tot_residue_within += 1
                if debug >= 2:
                    print(f"\nResidue ({self.ATOMINRESIDUE[i]}) is close to core region.\n")

        if debug >= 1:
            print(f"\nThere are {tot_residue_within} residues close to core region (including those residues in the core region). \n")
        self.RESIDUENEARCORE = tot_residue_within

        for i in range(self.NATOMS):
            if self.atom_belong_to_core(i):
                self.ATOMFREEZEFLAG[i] = 0
            elif self.RESIDUEWITHINCORE[self.ATOMINRESIDUE[i]] == 1:
                self.ATOMFREEZEFLAG[i] = 0
            else:
                self.ATOMFREEZEFLAG[i] = -1

    def is_backbone(self, atomid):
        # This method is not used in the provided Perl digest, but is defined in the Perl module.
        # I will translate it as it is part of the original functionality.
        if self.ATOMTYPE[atomid] == "C": return True
        if self.ATOMTYPE[atomid] == "O": return True
        if self.ATOMTYPE[atomid] == "N": return True
        if self.ATOMTYPE[atomid] == "H":
            if atomid > 0 and self.ATOMTYPE[atomid-1] == "N": return True
        return False

    def atom_within_core(self, atomid):
        debug = self.DEBUG
        for i in range(self.COREATOMSTOT):
            cur_core_atom = self.COREATOMSID[i]
            distance = self.atom_distance(atomid, cur_core_atom)
            if distance < self.NEAR:
                if debug >= 2:
                    print(f"\nAtom {atomid} is at least {distance} A to core region. \n")
                return True
        if debug >= 2:
            print(f"\nAtom {atomid} is NOT close to core region. \n")
        return False

    def atom_distance(self, atomid1, atomid2):
        x1, y1, z1 = self.CARTCOORD[3*atomid1:3*atomid1+3]
        x2, y2, z2 = self.CARTCOORD[3*atomid2:3*atomid2+3]
        return math.sqrt((x1 - x2)**2 + (y1 - y2)**2 + (z1 - z2)**2)

    def atom_belong_to_core(self, atomid):
        debug = self.DEBUG
        ori_name = self.RESIDUE[atomid]
        ori_id = self.RESIDUENUM[atomid]
        for j in range(self.CORERESIDUENO):
            cur_name = self.CORERESIDUENAME[j]
            cur_id = self.CORERESIDUE[j]
            if ((re.search(cur_name, ori_name) or re.search(ori_name, cur_name)) and \
                (re.search(str(cur_id), str(ori_id)) or re.search(str(ori_id), str(cur_id)))):
                if debug >= 2:
                    print(f"\nCompare ({ori_name}) with ({cur_name}) and ({ori_id}) with ({cur_id})\n")
                    print(f"\nMatch ({ori_name}) with ({cur_name}) and ({ori_id}) with ({cur_id})\n")
                return True
        return False

    def write_oniom(self, filename):
        debug = self.DEBUG
        oniompdb_filename = f"{filename}.onb"

        if debug >= 0:
            print(f"\nWrite ONIOM input file {filename} from PDB file.\n")

        with open(oniompdb_filename, 'w') as oniompdb_f, open(filename, 'w') as oniomgjf_f:
            if debug >= 1:
                print(f"\nGaussian output file name is {filename}\n")
                print(f"\nOpening file {filename} for output ...\n")

            oniomgjf_f.write(f"%chk={filename}.chk\n%mem=3700MB\n%nprocshared=4\n\n")
            oniomgjf_f.write("#P ONIOM(B3LYP/6-31G(d):AMBER=HardFirst) geom=connectivity nosymm iop(2/15=3) test\n\n")
            oniomgjf_f.write(f"ONIOM inputfile generated by pdb2oniom from PDB file {self.FILENAME}. No connectivity generated.\n")
            oniomgjf_f.write(f"Please use GaussView read {filename}, and generate connectivity information.\n\n")
            oniomgjf_f.write("0 1 0 1 0 1\n")

            for i in range(self.NATOMS):
                currfrozenflag = self.ATOMFREEZEFLAG[i]
                if self.ATOMDEFINE[i] == 1:
                    oniomgjf_f.write(f" {self.ELEMENT[i]}-{self.ATOMTYPE[i]}-{self.PARTIALCHARG[i]:.6f}\t {currfrozenflag:2d}  {self.CARTCOORD[3*i]:15.7f} {self.CARTCOORD[3*i+1]:15.7f} {self.CARTCOORD[3*i+2]:15.7f}   L\n")
                    oniompdb_f.write(f" {self.ELEMENT[i]}-{self.ATOMTYPE[i]}-{self.PARTIALCHARG[i]:.6f}\t {currfrozenflag:2d}  {self.CARTCOORD[3*i]:15.7f} {self.CARTCOORD[3*i+1]:15.7f} {self.CARTCOORD[3*i+2]:15.7f}   L {self.ATOMS[i]:6s} {self.RESIDUE[i]:5s} {self.RESIDUENUM[i]:7d}\n")
                else:
                    oniomgjf_f.write(f" {self.ATOMS[i]}-{self.ATOMTYPE[i]}-{self.PARTIALCHARG[i]:.6f}\t {currfrozenflag:2d}  {self.CARTCOORD[3*i]:15.7f} {self.CARTCOORD[3*i+1]:15.7f} {self.CARTCOORD[3*i+2]:15.7f}   L\n")
                    oniompdb_f.write(f" {self.ATOMS[i]}-{self.ATOMTYPE[i]}-{self.PARTIALCHARG[i]:.6f}\t {currfrozenflag:2d}  {self.CARTCOORD[3*i]:15.7f} {self.CARTCOORD[3*i+1]:15.7f} {self.CARTCOORD[3*i+2]:15.7f}   L {self.ATOMS[i]:6s} {self.RESIDUE[i]:5s} {self.RESIDUENUM[i]:7d}\n")
            oniomgjf_f.write("\n\n\n")

    def write_pdb(self, filename):
        debug = self.DEBUG
        total_atom = 0

        if debug >= 0:
            print(f"\nWrite PDB file {filename}.\n")

        with open(filename, 'w') as newpdb_f:
            for i in range(self.NATOMS):
                if self.RESIDUEWITHINCORE[self.ATOMINRESIDUE[i]] == 0:
                    continue
                total_atom += 1
                newpdb_f.write(self.ORIGINALLINE[i])

        if debug >= 1:
            print(f"\nThere are {self.RESIDUENEARCORE} residues and {total_atom} atoms in output file {filename}.\n")
