import re

class ESSfile:
    def __init__(self):
        self.PROGRAM = None
        self.TYPE = None
        self.DEBUG = 0
        self.FILENAME = None
        self.GJFTEMPLATE = None
        self.SPIN = None
        self.BASIS = None
        self.COMPLETE = 0
        self.JOBTYPE = None
        self.NBASIS = None
        self.THEORY = None
        self.TIME = [0, 0, 0, 0]
        self.TITLE = None
        self.ALPHA = None
        self.ATOMS = None
        self.BETA = None
        self.NATOMS = None
        self.OPT = 0
        self.STRUCTURE = 0
        self.DEBYECONVER = 4.803205382
        self.HOMO = None

    def prepare(self, filename, spin="Alpha"):
        self.FILENAME = filename
        self.SPIN = spin

    def atom_convert(self, value):
        num2sym = [
            "H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne",
            "Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar",
            "K", "Ca", "Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn", "Ga", "Ge", "As", "Se", "Br", "Kr",
            "Rb", "Sr", "Y", "Zr", "Nb", "Mo", "Tc", "Ru", "Rh", "Pd", "Ag", "Cd", "In", "Sn", "Sb", "Te", "I", "Xe",
            "Cs", "Ba", "La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu",
            "Hf", "Ta", "W", "Re", "Os", "Ir", "Pt", "Au", "Hg", "Tl", "Pb", "Bi", "Po", "At", "Rn",
            "Fr", "Ra", "Ac", "Th", "Pa", "U", "Np", "Pu", "Am", "Cm", "Bk", "Cf", "Es", "Fm", "Md", "No", "Lr",
            "Rf", "Db", "Sg", "Bh", "Hs", "Mt", "Ds", "Rg", "Uub", "Uut", "Uuq", "Uup"
        ]
        sym2num = {s: i + 1 for i, s in enumerate(num2sym)}
        sym2num['D'] = 1
        sym2num['T'] = 1

        if isinstance(value, str) and value.isalpha():
            return sym2num.get(value, "UDF")
        else:
            try:
                value = int(value)
                if 1 <= value <= len(num2sym):
                    return num2sym[value - 1]
                else:
                    return value
            except (ValueError, TypeError):
                return "UDF"

    def debug(self, debuglevel=None):
        if debuglevel is not None and str(debuglevel).isdigit():
            self.DEBUG = int(debuglevel)
        return self.DEBUG

    def get(self, attribute, *indices):
        if self.DEBUG >= 4:
            print(f"Get method called for {attribute}")

        if not hasattr(self, attribute):
            if self.DEBUG == 1:
                print(f"Requested property, {attribute}, is not currently coded.")
            return ""
        
        if attribute == "DEBUG":
            print("Please use the debug() method to access the DEBUG attribute.")
            return ""

        value = getattr(self, attribute)

        if value is None:
            return "undef"

        if indices:
            ref = value
            for i, index in enumerate(indices):
                if isinstance(ref, list):
                    if index < len(ref):
                        ref = ref[index]
                    else:
                        return "undef"
                else:
                    return "undef"
            return ref
        else:
            return value

    def MO_decoder(self, MO):
        MO = MO.lower()
        if MO == "homo":
            return self.HOMO - 1
        elif MO == "lumo":
            return self.HOMO
        elif MO == "shomo":
            return self.HOMO - 2
        else:
            return int(MO) - 1

    def print_attributes(self):
        for attr in sorted(self.__dict__.keys()):
            print(attr)
