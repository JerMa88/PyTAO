import re
from .ESSfile import ESSfile
from .Glib import rparser

class Glog(ESSfile):
    def __init__(self):
        super().__init__()
        self.TYPE = "log"
        self.PROGRAM = "Gaussian"
        self.VERSION = None
        self.REVISION = None
        self.COMPILE = None
        self.COMPILEDATE = None
        self.LINK0 = [None] * 11
        self.KEYWORDS = []
        self.ROUTE = None
        self.CPUTIME = None
        self.FUNCTIONAL = None
        self.NPRIMITIVE = None
        self.NCARTESIAN = None
        self.OPTIMIZED = 0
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
        self.JOBTYPE = ""
        self.ALPHA = None
        self.BETA = None # Initialize JOBTYPE

    def analyze(self, filename, spin="Alpha"):
        self.prepare(filename, spin)
        self.digest()

    def digest(self):
        c_flag = 0
        symm_flag = 0
        r_parsed = 0
        s_flag = 0
        s_count = 0
        c_count = 0
        d_count = 0
        eig_count = 0
        e_count = 0
        estate_count = 0
        orb_count = -1
        mo_count = 0
        pg_count = 0

        with open(self.FILENAME, 'r') as LOGFILE:
            for line in LOGFILE:
                line = line.strip()
                if not line:
                    continue

                # dashed line (signaling route, title, etc)
                if re.match(r"^\s-{4,}$", line):
                    d_count += 1
                    continue

                # parse route
                if r_parsed == 0 and d_count >= 4:
                    rparser(self)
                    r_parsed = 1

                # version info
                match = re.match(r"^\s+Gaussian\s+([0-9DV]+):\s+([a-zA-Z0-9-]+)-G\1Rev([a-zA-Z]+\.[\d\+]+)\s+(\d{1,2}-[a-zA-Z]+-\d{4})\s*", line)
                if match:
                    self.VERSION = match.group(1)
                    self.REVISION = match.group(3)
                    self.COMPILE = match.group(2)
                    self.COMPILEDATE = match.group(4)
                    continue

                # run date
                match = re.match(r"^\s+(\d{1,2}-[a-zA-Z]+-\d{4})\s*", line)
                if match:
                    self.RUNTIME = match.group(1)
                    continue

                # % commands
                match = re.match(r"^\s+%nproc(?:shared)*=(\d+)", line)
                if match:
                    self.LINK0[0] = line
                    continue

                match = re.match(r"^\s+%mem=(\d+)", line)
                if match:
                    self.LINK0[1] = int(match.group(1))
                    continue

                match = re.match(r"^\s+%chk=(.+)", line)
                if match:
                    self.LINK0[2] = match.group(1)
                    continue

                match = re.match(r"^\s+%subst\s+(.+)", line)
                if match:
                    self.LINK0[3] = match.group(1)
                    continue

                match = re.match(r"^\s+%(?:nproc)*linda(?:workers)*=(\d+)", line)
                if match:
                    self.LINK0[4] = int(match.group(1))
                    continue

                if re.match(r"^\s+%save", line):
                    self.LINK0[5] = 1
                    continue

                if re.match(r"^\s+%nosave", line):
                    self.LINK0[6] = 1
                    continue

                match = re.match(r"^\s+%kjob\s+(.+)", line)
                if match:
                    self.LINK0[7] = match.group(1)
                    continue

                match = re.match(r"^\s+%rwf=(.+)", line)
                if match:
                    self.LINK0[8] = match.group(1)
                    continue

                match = re.match(r"^\s+%int=(.+)", line)
                if match:
                    self.LINK0[9] = match.group(1)
                    continue

                match = re.match(r"^\s+%d2e=(.+)", line)
                if match:
                    self.LINK0[10] = match.group(1)
                    continue

                # route card
                match = re.match(r"^\s(#\s*[\+\/a-zA-Z0-9\*=\(\-?,\)\s]+)\Z", line)
                if match:
                    self.ROUTE = match.group(1).lower().strip()
                    continue
                elif re.match(r"^\s([\+\/a-zA-Z0-9=\(\-?,\)\s]+)\Z", line) and d_count == 3:
                    self.ROUTE += line.lower().strip()
                    continue

                # charge & multiplicity (multiple values and occurances)
                match = re.match(r"^\s+Charge\s+=\s+(-*\d+)\s+Multiplicity\s+=\s+(\d+)\s*", line)
                if match:
                    self.CHARGE = int(match.group(1))
                    self.MULTIPLICITY = int(match.group(2))
                    continue

                # full point group (multiple occurances)
                match = re.match(r"^\s+Full\s+point\s+group\s+([CDSIOT])([0-9DHISV\*]+)\s+.*", line)
                if match:
                    self.PG.append(f"{match.group(1)}({match.group(2)})")
                    pg_count += 1
                    continue

                # basis functions (multiple occurances)
                match = re.match(r"^\s+(\d+)\s+basis functions,*\s+(\d+)\s+primitive gaussians,*\s*(\d+)*\s*(cartesian basis functions)*\s*", line)
                if match:
                    self.NBASIS = int(match.group(1))
                    self.NPRIMITIVE = int(match.group(2))
                    if match.group(3):
                        self.NCARTESIAN = int(match.group(3))
                    continue

                # electrons (multiple occurances)
                # figure HOMO & LUMO, alphas fill first
                match = re.match(r"^\s+(\d+)\s+alpha electrons\s+(\d+)\s+beta electrons", line)
                if match:
                    self.ALPHA = int(match.group(1))
                    self.BETA = int(match.group(2))
                    if self.SPIN == "Alpha":
                        self.HOMO = self.ALPHA
                    else:
                        self.HOMO = self.BETA
                    if self.DEBUG >= 1:
                        print(f"ALPHA: {self.ALPHA}, BETA: {self.BETA}, HOMO: {self.HOMO}")
                    continue

                # orbital symmetries (multiple occurances)
                if re.match(r"^\s+Orbital (?i:S)ymmetries:\s*", line) or re.match(f"^\s+{self.SPIN}\s+Orbitals:\s*", line):
                    symm_flag = 1
                    orb_count += 1
                    continue

                if symm_flag == 1 and re.match(r"^\s*(\w*)\s+(?:\([123ABDEGHILMPSTU?'\"]{1,4}\)\s*){1,}$", line):
                    parts = line.split(None, 1)
                    if len(parts) > 1:
                        tmp = parts[1].replace(" ", "").replace("(", "")
                        sym = [s.lower() for s in tmp.split(")") if s]
                        if orb_count == -1:
                            orb_count = 0  # temporary hack
                        if len(self.MOSYMM) <= orb_count:
                            self.MOSYMM.extend([[] for _ in range(orb_count - len(self.MOSYMM) + 1)])
                        for s in sym:
                            self.MOSYMM[orb_count].append(s)
                            mo_count += 1
                            if (mo_count == self.NBASIS - 1 and self.VERSION == "98") or (mo_count == self.NBASIS):
                                mo_count = 0
                                symm_flag = 0
                    continue

                # SCF electronic energy (multiple occurances)
                match = re.match(r"^\s+SCF\s+Done:\s+.*\s+=\s+(-*\d+\.\d+)", line)
                if match:
                    self.EELEC.append(float(match.group(1)))
                    self.ENERGY = float(match.group(1))
                    e_count += 1
                    continue

                # <S^2> vlaue (multiple occurances)
                # generally not printed for closed shell theories
                match = re.match(r"^\s+S\*\*2\s+=\s+(\d+\.\d+)", line)
                if match:
                    self.SSQUARED.append(float(match.group(1)))
                    s_count += 1
                    continue

                # Delta G of solvation (occurs each SCF cycle on SCRF jobs)
                match = re.match(r"^\s+DeltaG\s+\(solv\)\s+\(kcal\/mol\)\s+=\s+(-*\d+\.\d+)", line)
                if match:
                    self.GSOLV = float(match.group(1))
                    continue

                # Optimization completion
                if re.match(r"^\s+Optimization\s+completed\.", line):
                    self.OPTIMIZED = 1
                    continue

                # Electronic State (multiple occurances)
                match = re.match(r"^\s+The\s+electronic\s+state\s+is\s+(\d+-[123ABDEGHILMPSTU?'\"]{1,3})", line)
                if match:
                    self.ESTATE.append(match.group(1))
                    estate_count += 1
                    continue

                # eigenvalues
                match = re.match(f"^\s+{self.SPIN}\s+([ocvirt]+.)\s+eigenvalues\s+--\s+(?:-*\d+\.\d+\s*){{1,}}$", line)
                if match:
                    pop = match.group(1)
                    tmp = re.sub(f"^\s+{self.SPIN}\s+\w+.\s+eigenvalues\s+--\s+", "", line)
                    tmp = tmp.replace("-", " -") # separate large negative eigenvalues
                    eig = [float(x) for x in tmp.split() if x]
                    if orb_count == -1:
                        orb_count = 0
                    if len(self.EIGEN) <= orb_count:
                        self.EIGEN.extend([[] for _ in range(orb_count - len(self.EIGEN) + 1)])
                        self.OCC.extend([[] for _ in range(orb_count - len(self.OCC) + 1)])
                    for val in eig:
                        self.EIGEN[orb_count].append(val)
                        self.OCC[orb_count].append(pop)
                        eig_count += 1
                        if (eig_count == self.NBASIS - 1 and self.VERSION == "98") or (eig_count == self.NBASIS):
                            eig_count = 0
                    continue

                # MO coeffients (square matrix, multiple occurances)
                if re.search(f"^\s+({self.SPIN})*Molecular Orbital Coefficients", line):
                    c_flag = 1
                    self.C = [] # Clear previous coefficients
                    self.BASISLABELS = [] # Clear previous basis labels
                    c_count = 0
                    continue

                if c_flag == 1:
                    match1 = re.match(r"^\s*(\d+)\s+(\d+)\s*(\w+)\s+(\d+[A-Z]+\s?\-?\+?[0-9]*)\s*(\-*\d+\.\d+)\s*(\-*\d+\.\d+)\s*(\-*\d+\.\d+)\s*(\-*\d+\.\d+)\s*(\-*\d+\.\d+)\s*", line)
                    match2 = re.match(r"^\s*(\d+)\s*(\d+[A-Z]+\s?\-?\+?[0-9]*)\s*(\-*\d+\.\d+)\s*(\-*\d+\.\d+)\s*(\-*\d+\.\d+)\s*(\-*\d+\.\d+)\s*(\-*\d+\.\d+)\s*", line)

                    if match1:
                        if len(self.BASISLABELS) <= c_count:
                            self.BASISLABELS.extend([[] for _ in range(c_count - len(self.BASISLABELS) + 1)])
                        self.BASISLABELS[c_count] = [int(match1.group(1)), int(match1.group(2)), match1.group(3), match1.group(4)]
                        if len(self.C) <= c_count:
                            self.C.extend([[] for _ in range(c_count - len(self.C) + 1)])
                        self.C[c_count].extend([float(match1.group(5)), float(match1.group(6)), float(match1.group(7)), float(match1.group(8)), float(match1.group(9))])
                        c_count += 1
                        if c_count == self.NBASIS:
                            c_flag = 0
                        continue
                    elif match2:
                        if len(self.BASISLABELS) <= c_count:
                            self.BASISLABELS.extend([[] for _ in range(c_count - len(self.BASISLABELS) + 1)])
                        self.BASISLABELS[c_count] = [int(match2.group(1)), self.BASISLABELS[c_count - 1][1], self.BASISLABELS[c_count - 1][2], match2.group(2)]
                        if len(self.C) <= c_count:
                            self.C.extend([[] for _ in range(c_count - len(self.C) + 1)])
                        self.C[c_count].extend([float(match2.group(3)), float(match2.group(4)), float(match2.group(5)), float(match2.group(6)), float(match2.group(7))])
                        c_count += 1
                        if c_count == self.NBASIS:
                            c_flag = 0
                        continue

                # density matrix
                if re.match(r"^\s+DENSITY MATRIX.", line):
                    c_flag = 0
                    continue

                # Saddle-point Order
                match = re.match(r"^\s+\*+\s+(\d+)\s+imaginary\sfrequencies\s\(negative\sSigns\)\s+\*+", line)
                if match:
                    self.SADDLEPOINT = int(match.group(1))
                    continue

                # ZPE (frequency runs only)
                match = re.match(r"^\s+Zero-point\s+correction=\s+(-*\d*.\d+)", line)
                if match:
                    self.EZPE = float(match.group(1))
                    self.ENERGY = self.EELEC[-1] + self.EZPE # Assuming EELEC is populated
                    self.EINFO = "E(elec) + E(ZPE)"
                    continue

                # Thermal corrections to E (freq runs only)
                match = re.match(r"^\s+Thermal\scorrection\sto\sEnergy=\s+(\d\.\d+)", line)
                if match:
                    self.ETHERM = float(match.group(1))
                    continue

                # Thermal corrections to H (freq runs only)
                match = re.match(r"^\s+Thermal\scorrection\sto\sEnthalpy=\s+(\d\.\d+)", line)
                if match:
                    self.HTHERM = float(match.group(1))
                    continue

                # Thermal corrections to G (freq runs only)
                match = re.match(r"^\s+Thermal\scorrection\sto\sGibbs\sFree\sEnergy=\s+(\d\.\d+)", line)
                if match:
                    self.GTHERM = float(match.group(1))
                    continue

                # Successful Job completion
                if re.match(f"^\s+Normal\s+termination\s+of\s+{self.PROGRAM}", line):
                    self.COMPLETE = 1
                    continue

                # Calculation time stored as days, hours, minutes, seconds.
                match = re.match(r"\s+Job\s+cpu\s+time:\s+(\d+)\s+days\s+(\d+)\s+hours\s+(\d+)\s+minutes\s+(\d+\.\d)\s+seconds", line)
                if match:
                    # Initialize TIME if it doesn't exist or is not a list of numbers
                    if not hasattr(self, 'TIME') or not isinstance(self.TIME, list) or not all(isinstance(x, (int, float)) for x in self.TIME):
                        self.TIME = [0.0, 0.0, 0.0, 0.0]
                    self.TIME[0] += float(match.group(1))
                    self.TIME[1] += float(match.group(2))
                    self.TIME[2] += float(match.group(3))
                    self.TIME[3] += float(match.group(4))
                    continue

        # Saddle-point Order for minima
        if hasattr(self, 'JOBTYPE') and "FREQ" in self.JOBTYPE and self.COMPLETE == 1:
            if self.SADDLEPOINT is None:
                self.SADDLEPOINT = 0

        # C(1) symmetry label hack
        if self.PG and self.PG[-1] == "C(1)":
            if self.VERSION == "98":
                for i in range(self.NBASIS - 1):
                    if len(self.MOSYMM) <= 0:
                        self.MOSYMM.append([])
                    if len(self.MOSYMM[0]) <= i:
                        self.MOSYMM[0].extend([None] * (i - len(self.MOSYMM[0]) + 1))
                    self.MOSYMM[0][i] = "a"
            else:
                for i in range(self.NBASIS):
                    if len(self.MOSYMM) <= 0:
                        self.MOSYMM.append([])
                    if len(self.MOSYMM[0]) <= i:
                        self.MOSYMM[0].extend([None] * (i - len(self.MOSYMM[0]) + 1))
                    self.MOSYMM[0][i] = "a"

    def molizer(self, tolerance=5, first_mo=1, last_mo=None):
        version = 1.3

        if last_mo is None:
            last_mo = self.HOMO + 10

        first_mo = self.MO_decoder(first_mo)
        last_mo = self.MO_decoder(last_mo)

        if first_mo > last_mo:
            raise ValueError("first_mo MUST be less than or equal to last_mo")

        # convert coefficients to % character
        abstot = [0.0] * len(self.C)
        for i in range(len(self.C)):
            for j in range(len(self.C[i])):
                abstot[i] += abs(self.C[i][j])

            # prevent division by 0 if Gaussian does not return a square matrix
            if abstot[i] == 0:
                abstot[i] = 1

        for i in range(len(self.C)):
            for j in range(len(self.C[i])):
                self.C[i][j] = (self.C[i][j] / abstot[i]) * 100

        # print out info
        print("***** MOlizer *****\n\n")
        print(f"Version {version}\tTolerance: {tolerance} \t{self.SPIN} MO range: {first_mo} - {last_mo} \n\n")
        print("Output Key:\n")
        print("Contracted   Atomic   Atom #   Orbital   % Psi Character\n")
        print("Gaussian #   Symbol             Type\n\n")

        # print MO information in two columns
        for i in range(first_mo - 1, last_mo):
            n = i + 1
            print(f"Molecular Orbital # {n} \tEigenvalue: {self.get("EIGEN", -1, i):5.5f} \n")
            for j in range(len(self.C[i])):
                x = abs(self.C[i][j])
                if x >= tolerance and x != 0:
                    print(f"  {self.BASISLABELS[j][0]:5.f} \t{self.BASISLABELS[j][2]} {self.BASISLABELS[j][1]} \t{self.BASISLABELS[j][3]} \t{x:5.3f} \n")