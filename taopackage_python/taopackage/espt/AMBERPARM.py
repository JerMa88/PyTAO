import re

class AMBERPARM:
    def __init__(self, amber_parm99_file="espt/amberff/parm99.dat", amber_gaff_file="espt/amberff/gaff.dat"):
        self.parm99_stretch = []
        self.parm99_bend = []
        self.gaff_stretch = []
        self.gaff_bend = []

        self.load_parm_file(amber_parm99_file, self.parm99_stretch, self.parm99_bend)
        self.load_parm_file(amber_gaff_file, self.gaff_stretch, self.gaff_bend, gaff=True)

    def load_parm_file(self, file_path, stretch_list, bend_list, gaff=False):
        try:
            with open(file_path, 'r') as f:
                for line in f:
                    if gaff:
                        stretch_match = re.match(r"^\s*([a-z]\S?)\s*-([a-z]\S?)\s+(\d+.\d+)\s+(\d+.\d+)", line)
                        bend_match = re.match(r"^\s*([a-z]\S?)\s*-([a-z]\S?)\s*-\s*([a-z]\S?)\s+(\d*.\d*)\s+(\d*.\d*)", line)
                    else:
                        stretch_match = re.match(r"^\s*([A-Z]\S?)\s*-([A-Z]\S?)\s+(\d+.\d+)\s+(\d+.\d+)", line)
                        bend_match = re.match(r"^\s*([A-Z]\S?)\s*-([A-Z]\S?)\s*-\s*([A-Z]\S?)\s+(\d*.\d*)\s+(\d*.\d*)", line)

                    if stretch_match:
                        stretch_list.append(stretch_match.groups())
                    elif bend_match:
                        bend_list.append(bend_match.groups())
        except IOError as e:
            print(f"Could not read AMBER parameter file {file_path}\n{e}")

    def bond_stretch_lookup(self, atom_type1, atom_type2, debug=0):
        for params in self.parm99_stretch:
            if self.bond_match(atom_type1, atom_type2, params[0], params[1]):
                if debug >= 1:
                    print(f"Found missing parameter for {atom_type1} and {atom_type2} in Parm99.dat as {params[2]}  {params[3]}")
                return float(params[2]), float(params[3])
        
        for params in self.gaff_stretch:
            if self.bond_match(atom_type1, atom_type2, params[0], params[1]):
                if debug >= 1:
                    print(f"Found missing parameter for {atom_type1} and {atom_type2} in gaff.dat as {params[2]}  {params[3]}")
                return float(params[2]), float(params[3])

        print(f"Could not find bond stretch paramters for bond {atom_type1}-{atom_type2}.")
        print("Dummy value (0.0) for bond stretch froce and bond length are used.")
        return 0.0, 0.0

    def bond_match(self, atom1_type1, atom1_type2, atom2_type1, atom2_type2):
        return (atom1_type1.upper() == atom2_type1.upper() and atom1_type2.upper() == atom2_type2.upper()) or \
               (atom1_type1.upper() == atom2_type2.upper() and atom1_type2.upper() == atom2_type1.upper())

    def bond_bend_lookup(self, atom_type1, atom_type2, atom_type3, debug=0):
        for params in self.parm99_bend:
            if self.angle_match(atom_type1, atom_type2, atom_type3, params[0], params[1], params[2]):
                if debug >= 1:
                    print(f"Found missing parameter for {atom_type1}-{atom_type2}-{atom_type3} in Parm99.dat as {params[3]}  {params[4]}")
                return float(params[3]), float(params[4])

        for params in self.gaff_bend:
            if self.angle_match(atom_type1, atom_type2, atom_type3, params[0], params[1], params[2]):
                if debug >= 1:
                    print(f"Found missing parameter for {atom_type1}-{atom_type2}-{atom_type3} in gaff.dat as {params[3]}  {params[4]}")
                return float(params[3]), float(params[4])

        if debug >= 1:
            print(f"Could not find bond stretch paramters for bond {atom_type1}-{atom_type2}.")
            print("Dummy value (0.0) for bond stretch froce and bond length are used.")
        return 0.0, 0.0

    def angle_match(self, angle1_atom1, angle1_atom2, angle1_atom3, angle2_atom1, angle2_atom2, angle2_atom3):
        return angle1_atom2.upper() == angle2_atom2.upper() and \
               ((angle1_atom1.upper() == angle2_atom1.upper() and angle1_atom3.upper() == angle2_atom3.upper()) or \
                (angle1_atom1.upper() == angle2_atom3.upper() and angle1_atom3.upper() == angle2_atom1.upper()))
