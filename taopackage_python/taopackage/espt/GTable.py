import re
from .ONIOMLog import ONIOMLog

class GTable:
    """
    This module creates a table based on Gaussian energies.
    """
    VERSION = '0.01'

    def __init__(self):
        """The object constructor."""
        self.TYPE = "gtable"
        self.PROGRAM = "Gaussian"
        self.DEBUG = 0
        self.RAW = 0
        
        # Arrays for ONIOM Energies
        self.ONIOMtotal = []
        self.ONIOMRealLow = []
        self.ONIOMModelLow = []
        self.ONIOMModelHigh = []
        self.ONIOMModelMed = []
        self.ONIOMMidLow = []
        self.ONIOMMidMed = []
        self.ONIOMReal_HihgLow = []
        
        self.LOGFILELIST = []
        self.LOGFILENAMELIST = []
        
        self.InputFilename = None
        self.OutputFilename = None
        
        self.ISTHREELAYER = None

    def analyze(self):
        """Set filename & spin then digest the file."""
        self.digest()
        return

    def digest(self):
        cur_oniom = ONIOMLog()

        debug = self.DEBUG
        raw = self.RAW

        blocknum = 0
        blocktag = None
        conversionfactor = 627.5095

        if debug >= 0:
            print(f"Open input file {self.InputFilename} for process...\n")

        try:
            with open(self.InputFilename, 'r') as input_file, \
                 open(self.OutputFilename, 'w') as output_file:
                
                # Main loop to process the input control file
                for line in input_file:
                    if not line.strip() or line.strip().startswith('#'):
                        continue

                    label_match = re.search(r'^\s*<\s*LABEL\s*>\s*(.*)\s*</LABEL\s*>', line, re.I)
                    if label_match:
                        blocktag = label_match.group(1).strip()
                        continue
                    
                    # Find beginning of an ONIOM block
                    if re.search(r'^\s*<\s*ONIOM\s*>', line, re.I):
                        blocknum += 1
                        if blocktag is None:
                            blocktag = "ONIOM jobs output"
                        
                        if debug >= 1:
                            print(f"The label of block {blocknum} is {blocktag}.")
                        if debug >= 2:
                            print("Since ONIOMSTART is used for this block, all log files will be treated as ONIOM jobs.")
                        
                        output_file.write("=================================================\n")
                        output_file.write(f"Output for block {blocknum}: {blocktag}\n")
                        
                        logindex = 0
                        # Reset lists for the new block
                        self.ONIOMtotal = []
                        self.ONIOMRealLow = []
                        self.ONIOMModelLow = []
                        self.ONIOMModelHigh = []
                        self.ONIOMModelMed = []
                        self.ONIOMMidLow = []
                        self.ONIOMMidMed = []
                        self.LOGFILELIST = []
                        self.LOGFILENAMELIST = []
                        self.ONIOMReal_HihgLow = []
                        
                        end_of_block_found = False
                        # Loop for processing lines within an ONIOM block
                        for oniom_line in input_file:
                            currline = oniom_line.strip()
                            if not currline or currline.startswith('#'):
                                continue
                            
                            # Check for end of the block
                            if re.search(r'^\s*<\s*/ONIOM\s*>', currline, re.I):
                                output_file.write("-------------------------------------------------\n")
                                output_file.write("Relative values in kcal/mol:\n\n")

                                if self.ISTHREELAYER == 0:
                                    output_file.write(f'{"ONIOM Total":>23s}\t {"Model High":>23s}\t {"Model Low":>23s}\t {"Real Low":>23s}\t {"Real-Model Low":>23s}\n\n')
                                else:
                                    output_file.write(f'{"ONIOM Total":>23s}\t {"Model High":>23s}\t {"Middle Medium":>23s}\t {"Real Low":>23s}\n\n')
                                
                                for i in range(logindex):
                                    output_file.write(self.LOGFILENAMELIST[i] + "\n")
                                    
                                    prec = 12 if raw == 1 else 6
                                    
                                    if self.ISTHREELAYER == 0: # 2-Layer
                                        output_file.write(
                                            f"{(self.ONIOMtotal[i] - self.ONIOMtotal[0]) * conversionfactor:23.{prec}f}\t "
                                            f"{(self.ONIOMModelHigh[i] - self.ONIOMModelHigh[0]) * conversionfactor:23.{prec}f}\t "
                                            f"{(self.ONIOMModelLow[i] - self.ONIOMModelLow[0]) * conversionfactor:23.{prec}f}\t "
                                            f"{(self.ONIOMRealLow[i] - self.ONIOMRealLow[0]) * conversionfactor:23.{prec}f}\t "
                                            f"{(self.ONIOMReal_HihgLow[i] - self.ONIOMReal_HihgLow[0]) * conversionfactor:23.{prec}f}\n\n"
                                        )
                                    else: # 3-Layer
                                        output_file.write(
                                            f"{(self.ONIOMtotal[i] - self.ONIOMtotal[0]) * conversionfactor:23.{prec}f}\t "
                                            f"{(self.ONIOMModelHigh[i] - self.ONIOMModelHigh[0]) * conversionfactor:23.{prec}f}\t "
                                            f"{(self.ONIOMMidMed[i] - self.ONIOMMidMed[0]) * conversionfactor:23.{prec}f}\t "
                                            f"{(self.ONIOMRealLow[i] - self.ONIOMRealLow[0]) * conversionfactor:23.{prec}f}\n\n"
                                        )

                                output_file.write("=================================================\n\n\n")
                                end_of_block_found = True
                                break # Exit inner ONIOM block loop
                            
                            # Sanity checks for nested blocks
                            if re.search(r'^\s*<\s*ONIOM\s*>', currline, re.I):
                                if debug >= 0: print(f"Encountered a start of another ONIOM block before reaching end of the current block {blocknum}.")
                                raise SystemExit("Exit")
                            if re.search(r'^\s*<\s*Gaussian\s*>', currline, re.I):
                                if debug >= 0: print(f"Encountered a start of another normal Gaussian block before reaching end of the current block {blocknum}.")
                                raise SystemExit("Exit")

                            # Process a log file entry
                            filewpath = currline
                            currfilename = filewpath.split('/')[-1]
                            
                            self.LOGFILELIST.append(filewpath)
                            self.LOGFILENAMELIST.append(currfilename)
                            
                            if debug >= 0: print(f"Process ONIOM output file {currfilename} ...\n")
                            
                            cur_oniom.analyze(filename = filewpath, debug_level = debug)

                            if cur_oniom.ISNORMAL == 0 and debug >= 0:
                                print(f"File {currfilename} exited abnormally. Its results may not be used for energy comparison.")

                            if logindex == 0:
                                self.ISTHREELAYER = cur_oniom.ISTHREELAYER
                                if debug >= 3:
                                    layer_msg = "three layer" if self.ISTHREELAYER else "not three layer"
                                    print(f"The first log file is {layer_msg} ONIOM calculation.")
                                
                                output_file.write(f"Absolute values in Hartree:\n")
                                if self.ISTHREELAYER == 0:
                                    output_file.write(f'{"ONIOM Total":>23s}\t {"Model High":>23s}\t {"Model Low":>23s}\t {"Real Low":>23s}\t {"Real-Model Low":>23s}\n\n')
                                else:
                                    output_file.write(f'{"ONIOM Total":>23s}\t {"Model High":>23s}\t {"Middle Medium":>23s}\t {"Real Low":>23s}\n\n')

                            elif self.ISTHREELAYER != cur_oniom.ISTHREELAYER:
                                if debug >= 0:
                                    print(f"Layer type mismatch! File {self.LOGFILENAMELIST[0]} and {currfilename} are different.")
                                raise SystemExit("Exit here.")
                            
                            prec = 12 if raw == 1 else 6
                            output_file.write(currfilename + "\n")

                            if self.ISTHREELAYER == 0: # 2-Layer job
                                self.ONIOMtotal.append(cur_oniom.ONIOMENERGY)
                                self.ONIOMRealLow.append(cur_oniom.LOWREAL)
                                self.ONIOMModelLow.append(cur_oniom.LOWMODEL)
                                self.ONIOMModelHigh.append(cur_oniom.HIGHMODEL)
                                self.ONIOMReal_HihgLow.append(cur_oniom.LOWREAL_MODEL)
                                output_file.write(
                                    f"{cur_oniom.ONIOMENERGY:23.{prec}f}\t "
                                    f"{cur_oniom.HIGHMODEL:23.{prec}f}\t "
                                    f"{cur_oniom.LOWMODEL:23.{prec}f}\t "
                                    f"{cur_oniom.LOWREAL:23.{prec}f}\t "
                                    f"{cur_oniom.LOWREAL_MODEL:23.{prec}f}\n\n"
                                )
                            else: # 3-Layer job
                                self.ONIOMtotal.append(cur_oniom.ONIOMENERGY)
                                self.ONIOMRealLow.append(cur_oniom.LOWREAL)
                                self.ONIOMModelLow.append(cur_oniom.LOWMODEL)
                                self.ONIOMModelHigh.append(cur_oniom.HIGHMODEL)
                                self.ONIOMModelMed.append(cur_oniom.MEDMODEL)
                                self.ONIOMMidLow.append(cur_oniom.LOWMID)
                                self.ONIOMMidMed.append(cur_oniom.MEDMID)
                                output_file.write(
                                    f"{cur_oniom.ONIOMENERGY:23.{prec}f}\t "
                                    f"{cur_oniom.HIGHMODEL:23.{prec}f}\t "
                                    f"{cur_oniom.MEDMID:23.{prec}f}\t "
                                    f"{cur_oniom.LOWREAL:23.{prec}f}\n\n"
                                )
                            
                            logindex += 1
                        
                        if not end_of_block_found and debug >= 0:
                            print(f"End of block {blocknum} is missing.")
                        
                        continue # Move to the next line in the outer loop
                    
                    # Find beginning of a normal Gaussian job block
                    if re.search(r'^\s*<\s*Gaussian\s*>', line, re.I):
                        blocknum += 1
                        if debug >= 0:
                            print(f"The label of block {blocknum} is {blocktag}.")
                            print("Since Gaussian tag is used for this block, all log files are normal Gaussian job log files.")
                            print("Current version of gtable cannot treat normal Gaussian log files. This block will be skipped.\n")
                        continue

        except IOError as e:
            raise SystemExit(f"File operation failed: {e}")

        if debug >= 0:
            print(f"Finished output file {self.OutputFilename}.\n")