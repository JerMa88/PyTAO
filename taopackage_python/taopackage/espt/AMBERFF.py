import os
import re

class AMBERFF:
    def __init__(self, amber_lib_file="espt/amberff/all_amino03.lib", prep_folder="espt/prepfiles", debug=4):
        self.ffatmtyp = {}
        self.ffelenum = {}
        self.ffparchg = {}
        self.ffresiduelist = []
        self.debug = debug

        self.load_amber_lib(amber_lib_file)
        self.load_prep_files(prep_folder)

    def load_amber_lib(self, amber_lib_file):
        if self.debug >= 5:
            print(f"Open file {amber_lib_file} to read in AMBER residue template.")

        try:
            with open(amber_lib_file, 'r') as f:
                for line in f:
                    match = re.match(r"^!entry.(\S\S\S).unit.atoms\s+table", line)
                    if match:
                        curresid = match.group(1)
                        self.ffresiduelist.append(curresid)
                        self.ffatmtyp[curresid] = {}
                        self.ffelenum[curresid] = {}
                        self.ffparchg[curresid] = {}

                        while True:
                            try:
                                line = next(f)
                            except StopIteration:
                                break
                            match = re.match(r"\s+\"(\S+)\"\s+\"(\S+)\"\s+-*\d+\s+-*\d+\s+-*\d+\s+-*\d+\s+(\d+)\s+(-*\d+.\d+)", line)
                            if not match:
                                break
                            
                            curatmnam, curatmtyp, curelenum, curparchg = match.groups()
                            self.ffatmtyp[curresid][curatmnam] = curatmtyp
                            self.ffelenum[curresid][curatmnam] = int(curelenum)
                            self.ffparchg[curresid][curatmnam] = float(curparchg)
        except IOError as e:
            print(f"Could not read AMBER library file {amber_lib_file}\n{e}")

    def load_prep_files(self, prep_folder):
        try:
            for prepfile in os.listdir(prep_folder):
                if prepfile.startswith('.'):
                    continue
                if self.debug >= 5:
                    print(f"Reading prep file {prepfile}...")
                
                prepfilewpath = os.path.join(prep_folder, prepfile)
                try:
                    with open(prepfilewpath, 'r') as f:
                        lines = f.readlines()
                        for i, line in enumerate(lines):
                            if "CORR" in line:
                                match = re.match(r"^(\S\S\S)\s+", lines[i-1])
                                if match:
                                    curresid = match.group(1)
                                    self.ffresiduelist.append(curresid)
                                    self.ffatmtyp[curresid] = {}
                                    self.ffelenum[curresid] = {}
                                    self.ffparchg[curresid] = {}

                                    for j in range(i + 5, len(lines)):
                                        line = lines[j]
                                        match = re.match(r"\s+\d+\s+(\S+)\s+(\S+)\s+\S+\s+-*\d+\s+-*\d+\s+-*\d+\s+-*\d+.\d+\s+-*\d+.\d+\s+-*\d+.\d+\s+(-*\d+.\d+)\s+(\d+)", line)
                                        if not match:
                                            break
                                        
                                        curatmnam, curatmtyp, curparchg, curelenum = match.groups()
                                        self.ffatmtyp[curresid][curatmnam] = curatmtyp.upper()
                                        self.ffelenum[curresid][curatmnam] = int(curelenum)
                                        self.ffparchg[curresid][curatmnam] = float(curparchg)
                                        if self.debug >= 5:
                                            print(f"Atom with name {curatmnam} in residue {curresid} has type {self.ffatmtyp[curresid][curatmnam]}, element number {self.ffelenum[curresid][curatmnam]}, partial charges {self.ffparchg[curresid][curatmnam]}.")
                except IOError as e:
                    print(f"Could not read prep file {prepfile} in directory {prep_folder}\n{e}")
        except OSError as e:
            print(f"Could not open prep file folder {prep_folder}\n{e}")

    def atom_type(self, curresidue, curatomname):
        return self.ffatmtyp.get(curresidue, {}).get(curatomname)

    def element_number(self, curresidue, curatomname):
        return self.ffelenum.get(curresidue, {}).get(curatomname)

    def partial_charge(self, curresidue, curatomname):
        return self.ffparchg.get(curresidue, {}).get(curatomname)

    def residue_exists(self, curresidue):
        return any(res.upper() == curresidue.upper() for res in self.ffresiduelist)
