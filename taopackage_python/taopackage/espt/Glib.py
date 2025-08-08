import re

def rparser(gauss):
    keywords = re.split(r"(?<!,)\s+", gauss.ROUTE)

    bases = ["gen", "[ceopst346]+-[1-3]+[\\+]*g", "d95v*", "shc", "lanl","tz", "(?:aug-)*cc-pv[dqt56]z",
             "sv", "sdd", "midix", "epr",  "ugbs", "mtsmall", "dg[dtz]+vp", "6-31g"]

    exchange = ["h*f*[sb](?:handh)*", "xa(?:lpha)*", "pw91", "mpw", "g96", "m*pbe", "o", "vsxc",
                "hcth", "tpss", "lsda"]

    jobtypes = ["sp", "opt","ts", "freq", "irc(?:max)*", "scan", "polar", "admp", "bomd", "force",
                "stable", "volume", "density=check", "guess=only", "rearchive", "mixed", "saddle"]

    theories = ["amber", "dreiding", "uff","[cimz]+ndo", "am1", "pm3m*", "hf","mp[2-5]",
                "ci", "cc[ds]{1,2}", "qci", "g[1-3]", "cbs", "w1", "cas", "gvb", "sac-ci"]

    for keyword in keywords:
        gauss.KEYWORDS.append(keyword)

        if re.match(r"^#[npt]*\Z", keyword):
            continue

        if re.search(r".+/", keyword) and gauss.JOBTYPE is None:
            gauss.JOBTYPE = "SP"

        if re.search(r".+/\/.+/.+", keyword) and gauss.JOBTYPE is None:
            gauss.JOBTYPE = "OPT SP"

        for jt in jobtypes:
            match = re.match(f"^([fp]*{jt})", keyword)
            if match:
                tmp = match.group(1)
                if gauss.COMPLETE == 0 and gauss.JOBTYPE and "OPT" in gauss.JOBTYPE:
                    gauss.JOBTYPE = f"{gauss.JOBTYPE} {tmp.upper()}"
                else:
                    gauss.JOBTYPE = tmp.upper()
                break
        else:
            for theory in theories:
                match = re.match(f"^((?:[ur]*){theory}[a-b0-9\\(\\)]*)", keyword)
                if match:
                    gauss.THEORY = match.group(1).upper()
                    if "/" not in keyword:
                        break
            else:
                if not re.search(r"[=\\(](?![1-3dpf,]{1,7}\\))", keyword):
                    for functional in exchange:
                        match = re.match(f"^((?:[ur])*){functional}(?:[13]*)t*[belmnpsvwy125-9]*)", keyword)
                        if match:
                            gauss.THEORY = "DFT"
                            gauss.FUNCTIONAL = match.group(1).upper().replace("AND", "and")
                            if "/" not in keyword:
                                break
                    else:
                        for basis in bases:
                            match = re.search(f"/({basis}(?:.*))", keyword)
                            if match:
                                gauss.BASIS = match.group(1).upper()
                                gauss.BASIS = gauss.BASIS.replace("**", "(d,p)")
                                gauss.BASIS = gauss.BASIS.replace("*", "(d)")
                                if "/" not in keyword:
                                    break

    if gauss.DEBUG >= 1:
        print(f"Gaussian job type = {gauss.JOBTYPE}")
