import re
from .ESSfile import ESSfile
from .Glib import rparser

class Gfchk(ESSfile):
    def __init__(self):
        super().__init__()
        self.PROGRAM = "Gaussian"
        self.TYPE = "fchk"
        self.ROUTE = None
        self.KEYWORDS = []
        self.FUNCTIONAL = None
        self.IRCCOORD = []
        self.IRCENERGY = []
        self.IRCSTEP = []
        self.IRCGRADIENT = []
        self.IRCPOINTS = 0
        self.C = []
        self.CARTCOORD = []
        self.CHARGE = None
        self.EIGEN = []
        self.EELEC = None
        self.ESCF = None
        self.ENERGY = None
        self.EINFO = "E(elec)"
        self.GRADIENT = []
        self.HESSIAN = []
        self.HOMO = None
        self.MULTIPLICITY = None
        self.MASS = []
        self.NREDINT = 0
        self.REDINTANGLE = 0
        self.REDINTBOND = 0
        self.REDINTCOORD = []
        self.REDINTDIHEDRAL = 0
        self.REDINTGRADIENT = []
        self.REDINTHESSIAN = []
        self.SSQUARED = []

    def analyze(self, filename, spin="Alpha"):
        self.prepare(filename, spin)
        self.digest()

    def digest(self):
        with open(self.FILENAME, 'r') as f:
            lines = f.readlines()

        i = 0
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
                continue

            if i == 0:
                self.TITLE = line.strip()
                i += 1
                continue

            if not self.ROUTE:
                self.ROUTE = line.lower().strip()
                rparser(self)
                i += 1
                continue

            match = re.match(r"^(\w+\s*\w*\s*\w*)\s+[IR]\s+N?=?\s*(-*\d+\.?\d*E?[+-]?\d*)", line)
            if match:
                key, value = match.groups()
                key = key.strip().replace(" ", "")
                if hasattr(self, key):
                    try:
                        setattr(self, key, int(value))
                    except ValueError:
                        setattr(self, key, float(value))
                i += 1
                continue

            # Handle array data
            match = re.match(r"^(\w+\s*\w*\s*\w*)\s+[IR]\s+N=\s*(\d+)", line)
            if match:
                key, size = match.groups()
                key = key.strip().replace(" ", "")
                size = int(size)
                data = []
                i += 1
                while len(data) < size:
                    data.extend(lines[i].split())
                    i += 1
                
                if hasattr(self, key):
                    setattr(self, key, [float(x) for x in data])
                continue

            i += 1

        if self.SPIN.lower() == 'alpha':
            self.HOMO = self.ALPHA
        else:
            self.HOMO = self.BETA

    def sci2dec(self, value):
        if value is None:
            return None
        return float(value)
