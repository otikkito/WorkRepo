#!python
'''
Created on Oct 23, 2009
Version: 0.9.2
@author: Rich Cottle 
'''

import sys, io, os, time, string, platform
from kickstart_script import status_write


#global variables
text=0
html=0
noXML=0
dsaOptions=""
version=""
OS_TYPE=sys.platform
currentTime = time.ctime()
info = "Current TIME: "+currentTime
architecture=platform.architecture()[0]
logFile=""
ifile = ""
ofile = ""
target = ""
kword = ""
flines = ""
tfname = ""
MT = ""
#

class analizeDSA():
    ''' classdocs '''
    global status_write
    def __init__(self):
        ''' Constructor '''         
        global lfname
    #end
    
    def prepareDSAlog(self):
        ''' '''
        status_write(" in prepareDSALog.........\n")
        global OS_TYPE
        #mounting server
        if OS_TYPE == 'linux' or OS_TYPE == 'linux2':
         # check for previous status directory 
            if os.path.exists('/mnt/web/'):
                status ="Current TIME: "+time.ctime()+  " web status dir exists!........\n"
            else:
                os.mkdir('/mnt/web/')
                status = "Current TIME: "+time.ctime()+ " creating web status dir .....\n"
            print status
            #self.writeStatus(status)
            status_write(status) 
            '''Mounting web status server'''
            try:
                os.popen('mount 10.10.201.110:/ /mnt/web/')
            except:
                status="Current TIME: "+time.ctime()+ " TEST FAILED: (LNX) Server Mount. Analysis not possible. Exiting..."
                print status
                self.cleanupFiles()                
                #self.writeStatus(status)
                status_write(status)
            #end
            
        else: #Windows
            #mount status server
            status = "Current TIME: "+time.ctime()+ " mounting status directory............\n"
            print status
            #self.writeStatus(status)
            status_write(status) 
            try:
                os.popen(r'net use s: \\10.10.201.110\web')
            except:
                status ="Current TIME: "+time.ctime()+  " TEST FAILED: (WIN) Status directory mount.  Analysis not possible. Exiting..."
                print status
                self.cleanupfiles()                
                #self.writeStatus(status)
                status_write(status)
            #end         
        status = "Current TIME: "+time.ctime()+ " Status Server Mounted\n"
        print status
        #self.writeStatus(status)
        status_write(status)
    #end

    def checkPath(self):
        status_write(" in checkPath..............\n")
        global OS_TYPE
        global tfname 
        status="Current TIME: "+time.ctime()+ " Confirming DSA Support and Diag directories ....\n"
        print status
        #self.writeStatus(status)
        status_write(status)
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
            if os.path.exists("/var/log/IBM_Support/"):
                status="Current TIME: "+time.ctime()+ "   DSA IBMSupport dir exists \n"
                print status
                #self.writeStatus(status)
                status_write(status)                  
            else:
                status="Current TIME: "+time.ctime()+ " TEST FAILED: DSA IBMSupport dir missing. Cannot continue.  Exiting...\n"
                print status      
                #self.writeStatus(status)
                status_write(status)              
                self.cleanupFiles()
            #end
            #check for DSAdiagpath
            if os.path.exists("/var/log/DSAdiag/"):
                status="Current TIME: "+time.ctime()+ " DSAdiag dir exists \n"
            else:
                status = "Current TIME: "+time.ctime()+ " DSAdiag dir missing. Creating...\n"    
                os.mkdir('/var/log/DSAdiag/')
            #self.writeStatus(status)
            status_write(status)
        else: #windows
            if os.path.exists("c:\\IBM_Support\\"):
                status="Current TIME: "+time.ctime()+ "   DSA IBMSupport dir exists \n"
                #self.writeStatus(status)
                status_write(status)                  
            else:
                status="Current TIME: "+time.ctime()+ " TEST FAILED: DSA IBMSupport dir missing. Cannot continue.  Exiting...\n"
                #self.writeStatus(status)
                status_write(status)
                self.cleanupFiles()
            #check for DSAdiag path
            if os.path.exists("c:\\DSAdiag\\"):
                status="Current TIME: "+time.ctime()+ " DSA diag exists \n"
            else:
                status="Current TIME: "+time.ctime()+ " DSA diag dir missing. Creating...\n"
                os.mkdir('c:\\DSAdiag\\')                
            print status
            #self.writeStatus(status)
            status_write(status)
        #end
        ''' Verify .txt file exists '''
        if  OS_TYPE=="linux" or OS_TYPE=="linux2":       
            supportPath="/var/log/IBM_Support/"
        else:  #windows  
            supportPath="c:\\IBM_Support\\"            

        if os.path.exists(supportPath):   
            for i in os.listdir(supportPath):
                #print os.listdir(supportPath)
                if i.endswith(".txt"):
                    #print i
                    tfname = i
                    #print tfname
                    continue
                else: #text file not found 
                    #print " no .txt file yet", i                                       
                    pass
            #end
        if tfname == "":
            status="Current TIME: "+time.ctime()+ " TEST FAILED: DSA Collection probably run without '-text' option "\
            "for text file output.\n Analysis not possible.... Exiting\n"
            print status
            #self.writeStatus(status)
            status_write(status)
            self.cleanupFiles()
        #end       
    #end
 
    #end
    def findKeyword(self, tfname, kword):
        global OS_TYPE
        #print 'kword ', kword
        status = " in findKeyword: "+kword+".............\n"
        #self.writeStatus(status)
        status_write(status)
        '''
        Searches for defined keywords in the DSA Output Text file.
        The defined keywords as of now are:
        "Light Path" (for the LightPath status chart)
        "IPMI Event" (for the IPMI log) and
        '''
        x = 0
        foundStart1 = 0
        foundStart2 = 0
        foundEnd   = 0
        if OS_TYPE == 'linux' or OS_TYPE == 'linux2':
            #open and read DSA Text file
            ''' Linux stuff here '''
            tfn ="/var/log/IBM_Support/"+tfname 
            log_Folder = "/var/log/DSAdiag/"
            search_Name = "DSAsearch.txt"
            searchFile = log_Folder+search_Name
        else: #Windows 
            ''' Windows stuff here '''
            tfn ="c:\\IBM_Support\\"+tfname 
            log_Folder = "c:\\DSAdiag\\"
            search_Name = "DSAsearch.txt"
            searchFile = log_Folder+search_Name

        #write DSA search data to DSAsearch data file
        oF = open(searchFile, 'a')
        iF = open(tfn)  
        for line in iF:
            if (not foundStart1 and not foundStart2 ):
                if line.find(kword,  0,  15) >= 0:
                    foundStart1 = 1
                    oF.write(line.replace("  "," ",70))
                    #self.writeStatus("   found start target "+kword+"\n")
                else:    
                    continue
            elif foundStart1 and not foundStart2:
                if line.find("===========", 0) >= 0:                        
                    foundStart2 = 1
                    oF.write(line.replace("==","=",70))
                else: 
                    continue
            elif foundStart1 and foundStart2:
                if line.find("==========", 0) >= 0:
                    foundEnd = 1
                    break
                else:
                    oF.write(line.replace("                       |"," |"))
                #end
            else:
                continue
            #end
            continue
        #end
        oF.write("End of "+kword+" capture\n")
        iF.close()
        oF.close()
        foundStart1 = 0
        foundStart2 = 0
        foundEnd   = 0
    #end
    
    def analyzeResults(self, tfname, kword ):
        global MT
        status = " in analyze Results............."+kword+"\n"
        #self.writeStatus(status)
        status_write(status)
        """
            this method will analyze the contents of the search file to
            produce the final results of the DSA run.
        """
        # open files
        global OS_TYPE
        x = 0
        lines = ""
        foundStart1 = 0
        stat = ""
        MT = tfname[0:4] # get machtype
        if OS_TYPE == 'linux' or OS_TYPE == 'linux2':
            #open and read DSA Text file
            ''' Linux stuff here '''
            log_Folder = "/var/log/DSAdiag/"          
        else:
            ''' Windows stuff here'''
            log_Folder = "c:\\DSAdiag\\"
                   
        #read DSA search data for results file
        search_Name = "DSAsearch.txt"
        searchFile = log_Folder+search_Name
        iF = open(searchFile)
        results_Name = "DSAresults.txt"
        resultsFile = log_Folder+results_Name
        #write DSA results to results data file
        oF = open(resultsFile, 'a')            
        if (MT == "") or (MT == " "):
            status="Current TIME: "+time.ctime()+ " TEST FAILED: Machine Type missing or Ivalid. Analysis cannot continue.  Exiting...\n"
            print status
            #self.writeStatus(status)
            status_write(status)
            self.cleanupFiles()
        #end
        elif MT == "7141": # ATHENA not implemented yet
            status="Current TIME: "+time.ctime()+ " TEST FAILED: Machine Type "+MT+" not implemented yet. Analysis cannot continue.  Exiting...\n"
            print status
            self.cleanupFiles()
            #self.writeStatus(status)
            status_write(status)  
        #end    
        elif MT == "7144": # ATHENA not implemented yet
            status="Current TIME: "+time.ctime()+ " TEST FAILED: Machine Type "+MT+" not implemented yet. Analysis cannot continue.  Exiting...\n"
            print satus
            self.cleanupFiles()
            #self.writeStatus(status)
            status_write(status)
        #end               
        elif MT == "7145": # GHIDORAH not implemented yet
            status="Current TIME: "+time.ctime()+ " TEST FAILED: Machine Type "+MT+" not implemented yet. Analysis cannot continue.  Exiting...\n"
            print status
            self.cleanupFiles()
            #self.writeStatus(status)
            status_write(status)  
        #end                            
        elif MT == "7163": # RIDGEBACK not implemented yet
            status="Current TIME: "+time.ctime()+ " TEST FAILED: Machine Type "+MT+" not implemented yet. Analysis cannot continue.  Exiting...\n"
            print status
            self.cleanupFiles()
            #self.writeStatus(status)
            status_write(status)  
        #end                    
        elif MT == "7233": # ATHENA not implemented yet
            status="Current TIME: "+time.ctime()+ " TEST FAILED: Machine Type "+MT+" not implemented yet. Analysis cannot continue.  Exiting...\n"
            print status
            self.cleanupFiles()
            #self.writeStatus(status)
            status_write(status)  
        #end        
        elif MT == "7234": # ATHENA not implemented yet
            status="Current TIME: "+time.ctime()+ " TEST FAILED: Machine Type "+MT+" not implemented yet. Analysis cannot continue.  Exiting...\n"
            print status
            self.cleanupFiles()
            #self.writeStatus(status)
            status_write(status)            
        #end    
        elif MT == "7870": # PIRANAH
            if kword == "Light Path":
                ''' Light Path is first in searcfile output '''
                oF.write(info+" Analysis of DSA Collection for Machtype: "+MT+"\n "+kword+"\n")
                oF.write("  \nThe following lights should be ON or BLINKING:\n")                    
                line = iF.readlines()
                for x in [5, 31]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write("  \nThe following lights may normally be ON or OFF:\n")                                    
                for x in [26, 32, 33]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write("  \nThe following light(s) if ON, MMEL must be examined for error(s):\n")                    
                for x in [27]:
                    oF.write(line[x].replace("          |"," |")) 
                oF.write(" \nThe following light(s) if ON indicate an error condition:\n")                    
                for x in [4,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,28,29,30,34]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write(kword+" complete \n\n")
            elif kword == "IPMI Event":
                ''' IPMI Event is second in searcfile output '''
                oF.write(info+" Analysis of DSA Collection for Machtype: "+MT+" "+kword+"\n")
                oF.write(" \nNOTE: Clear IPMI log before running DSA Collection to minimize log size\n\n")
                line = iF.readlines()                    
                for x in line:
                    if (foundStart1 == 0) and (x.find(kword, 0, 15) == -1) :
                        line = list(line.pop(0))
                    else:
                        foundStart1= 1
                        oF.write(x.replace("          |"," |"))
                    #end
                #end
            #end   
            '''
            oF.close()
            oF = open(resultsFile, 'r')
            stat = oF.readlines()
            status_write(stat)     
            '''
        #end
        elif MT == "7872": # HAMMERHEAD sngle wide
            if kword == "Light Path":
                ''' Light Path is first in searcfile output '''
                oF.write(info+" Analysis of DSA Collection for Machtype: "+MT+"\n "+kword+"\n")
                oF.write("  \nThe following lights should be ON or BLINKING:\n")                    
                line = iF.readlines()
                for x in [8, 35]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write("  \nThe following lights may normally be ON or OFF:\n")                                    
                for x in [30, 37, 38]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write("  \nThe following light(s) if ON, MMEL must be examined for error(s):\n")                    
                for x in [31]:
                    oF.write(line[x].replace("          |"," |")) 
                oF.write(" \nThe following light(s) if ON indicate an error condition:\n")                    
                for x in [7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26, 27, 28,29,32,33,34,36,39]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write(kword+" complete \n\n")
            elif kword == "IPMI Event":
                ''' IPMI Event is second in searcfile output '''
                oF.write(info+" Analysis of DSA Collection for Machtype: "+MT+" "+kword+"\n")
                oF.write(" \nNOTE: Clear IPMI log before running DSA Collection to minimize log size\n\n")
                line = iF.readlines()                    
                for x in line:
                    if (foundStart1 == 0) and (x.find(kword, 0, 15) == -1) :
                        line = list(line.pop(0))
                    else:
                        foundStart1= 1
                        oF.write(x.replace("          |"," |"))
                    #end
                #end
            #end
            '''
            oF.close()
            oF = open(resultsFile, 'r')
            stat = oF.readlines()
            status_write(stat)
            '''
        #end    
        elif (MT == "7901") or (MT == "7902"): # LUCAS 7901 - single wide / 7902 - double wide
            if kword == "Light Path":
                ''' Light Path is first in searcfile output '''
                oF.write(info+" Analysis of DSA Collection for Machtype: "+MT+"\n "+kword+"\n")
                oF.write("  \nThe following lights may normally be ON or OFF:\n")                    
                line = iF.readlines()                
                for x in [4, 10, 11]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write("  \nThe following light(s) if ON must be examined for error(s):\n")                    
                for x in [23]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write("\nThe following light(s) if ON indicate an error condition:\n")                    
                for x in [5, 6, 7, 8, 9, 12,13,14,15,16,17,18,19,20, 21, 22, 24]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write(kword+" complete \n\n")
            elif kword == "IPMI Event":
                ''' IPMI Event is second in searcfile output '''
                oF.write(info+" Analysis of DSA Collection for Machtype: "+MT+" "+kword+"\n")
                oF.write(" \nNOTE: Clear IPMI log before running DSA Collection to minimize log size\n\n")
                line = iF.readlines()                    
                for x in line:
                    if (foundStart1 == 0) and (x.find(kword, 0, 15) == -1) :
                        line = list(line.pop(0))
                    else:
                        foundStart1= 1
                        oF.write(x.replace("          |"," |"))
                    #end
                #end                
            #end   
        #end    
        elif MT == "7971":  # LEWIS single wide 
            if kword == "Light Path":
                ''' Light Path is first in searcfile output '''
                oF.write(info+" Analysis of DSA Collection for Machtype: "+MT+"\n "+kword+"\n")
                oF.write("  \nThe following lights may normally be ON or OFF:\n")                    
                line = iF.readlines()                
                for x in [7, 13, 14]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write("  \nThe following light(s) if ON must be examined for error(s):\n")                    
                for x in [26]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write("\nThe following light(s) if ON indicate an error condition:\n")                    
                for x in [8, 9, 10, 11,  12,15,16,17,18,19,20, 21, 22, 23, 24, 25, 27]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write(kword+" complete \n\n")
            elif kword == "IPMI Event":
                ''' IPMI Event is second in searcfile output '''
                oF.write(info+" Analysis of DSA Collection for Machtype: "+MT+" "+kword+"\n")
                oF.write(" \nNOTE: Clear IPMI log before running DSA Collection to minimize log size\n\n")
                line = iF.readlines()                    
                for x in line:
                    if (foundStart1 == 0) and (x.find(kword, 0, 15) == -1) :
                        line = list(line.pop(0))
                    else:
                        foundStart1= 1
                        oF.write(x.replace("          |"," |"))
                    #end        
                #end
            #end
        #end    
        elif MT == "7972": # LEWIS double wide not implemented yet
            status="Current TIME: "+time.ctime()+ " TEST FAILED: Machine Type "+MT+" not implemented yet. Analysis cannot continue.  Exiting...\n"
            print status
            self.cleanupFiles()
            status_write(status)  
        #end       
        elif MT == "7978": # DEFIANT not implemented yet
            status="Current TIME: "+time.ctime()+ " TEST FAILED: Machine Type "+MT+" not implemented yet. Analysis cannot continue.  Exiting...\n"
            print status
            self.cleanupFiles()
            status_write(status)  
        #end                    
        elif MT == "7979": # VALIANT not implemented yet
            status="Current TIME: "+time.ctime()+ " TEST FAILED: Machine Type "+MT+" not implemented yet. Analysis cannot continue.  Exiting...\n"
            print status
            self.cleanupFiles()
            status_write(status)  
        #end                                
        elif MT == "7984": # PIZARRO not implemented yet
            status="Current TIME: "+time.ctime()+ " TEST FAILED: Machine Type "+MT+" not implemented yet. Analysis cannot continue.  Exiting...\n"
            print status
            self.cleanupFiles()
            status_write(status)  
        #end                                            
        elif MT == "7985": # THUNDER not implemented yet
            status="Current TIME: "+time.ctime()+ " TEST FAILED: Machine Type "+MT+" not implemented yet. Analysis cannot continue.  Exiting...\n"
            print status
            self.cleanupFiles()
            status_write(status)  
        #end                                                        
        elif MT == "7995": # MONGOOSE
            if kword == "Light Path":
                ''' Light Path is first in searcfile output '''
                oF.write(info+" Analysis of DSA Collection for Machtype: "+MT+"\n "+kword+"\n")
                oF.write("  \nThe following lights may normally be ON or OFF:\n")                    
                line = iF.readlines()                
                for x in [8, 9, 18]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write("  \nThe following light(s) if ON must be examined for error(s):\n")                    
                for x in [24]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write("\nThe following light(s) if ON indicate an error condition:\n")                    
                for x in [4, 5, 6, 7,10,11,12,13,14,15,16,17,19,20, 21, 22, 23, 25]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write(kword+" complete \n\n")
            elif kword == "IPMI Event":
                ''' IPMI Event is second in searcfile output '''
                oF.write(info+" Analysis of DSA Collection for Machtype: "+MT+" "+kword+"\n")
                oF.write(" \nNOTE: Clear IPMI log before running DSA Collection to minimize log size\n\n")
                line = iF.readlines()                    
                for x in line:
                    if (foundStart1 == 0) and (x.find(kword, 0, 15) == -1) :
                        line = list(line.pop(0))
                    else:
                        foundStart1= 1
                        oF.write(x.replace("          |"," |"))
                    #end
                #end
            '''
            oF.close()
            oF = open(resultsFile, 'r')
            stat = oF.readlines()
            status_write(stat)
            '''
            #end    
        #end                            
        elif MT == "8853": # CHRICTON
            if kword == "Light Path":
                ''' Light Path is first in searcfile output '''
                line = iF.readlines()
                oF.write(info+" Analysis of DSA Collection for Machtype: "+MT+"\n "+kword+"\n")
                oF.write("  \nThe following lights may normally be ON or OFF:\n")                    
                for x in [4, 10, 11]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write("  \nThe following light(s) if ON must be examined for error(s):\n")                    
                for x in [25]:
                    oF.write(line[x].replace("          |"," |"))
                    oF.write("\nThe following light(s) if ON indicate an error condition:\n")                    
                for x in [5, 6, 7, 8, 9, 12,13,14,15,16,17,18,19,23,24,26]:
                    oF.write(line[x].replace("          |"," |"))
                oF.write(kword+" complete \n\n")
            elif kword == "IPMI Event":
                ''' IPMI Event is second in searcfile output '''
                oF.write(info+" Analysis of DSA Collection for Machtype: "+MT+" "+kword+"\n")
                oF.write(" \nNOTE: Clear IPMI log before running DSA Collection to minimize log size\n\n")
                line = iF.readlines()                    
                for x in line:
                    if (foundStart1 == 0) and (x.find(kword, 0) == -1) :
                        line = list(line.pop(0))
                    else:
                        foundStart1= 1
                        oF.write(x.replace("          |"," |"))                                                            
                    #end
                #end
            #end
        '''
        oF.close()
        oF = open(resultsFile, 'r')
        stat = oF.readlines()
        status_write(stat)
        '''
        #end        
        oF.close()
        oF = open(resultsFile, 'r')
        stat = oF.readlines()
        status_write(stat)
        oF.close()
        oF = open(resultsFile, 'w')
        oF.close()
        status = "   Analysis Complete for: "+MT+" "+kword+" .............\n"
        status_write(status)
    #end        
    
    def cleanupFiles(self):
        status_write(" in cleanupFiles.............\n")
        '''Clear the DSAdiag log directory to make testing easier'''
        global OS_TYPE
        status="Current TIME: "+time.ctime()+ " Clearing DSAdiag directory....\n"
        #self.writeStatus(status)
        status_write(status)
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
            diagLog="/var/log/DSAdiag"
            if os.path.exists(diagLog):
                try:
                    os.popen("rm -rf "  + diagLog)
                except:
                    status="Current TIME: "+time.ctime()+ " WARNING:  DSAdiag log directory could not be cleared. \n Test results may not be accurate."
                    print status
                    #self.writeStatus(status)
                    status_write(status)
            else:
                print "DSAdiag log directory does not exist.  Moving on..."
        else: #windows
            diagLog="c:\\DSAdiag\\"
            if os.path.exists(diagLog):
                try:
                    os.popen("rmdir /S /Q " + diagLog)
                except:
                    status="Current TIME: "+time.ctime()+ " WARNING:  DSAdiag log directory could not be cleared. \n Test results may not be accurate."
                    #self.writeStatus(status)
                    status_write(status)
            else:
                print "DSAdiag log directory does not exist.  Moving on..."
    #end
    
    def unmount(self):
        print " in unmount..................\n"
        '''Unmounts web status directory'''
        global OS_TYPE
        #Checks for linux and unmounts
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
            print "Unmounting web server.."
            os.popen("umount /mnt/web")
        #Unmounts windows    
        else:
            print "Unmounting web server"
            os.popen("net use s: \\delete")
        sys.exit()
    #end

def main():
    global ifile, ofile, tfname, target, flines
    getDSA=analizeDSA()
    getDSA.cleanupFiles()    
    getDSA.prepareDSAlog()
    getDSA.checkPath()
    status_write("Beginning Analysis preperation\n")
    getDSA.findKeyword(tfname, "Light Path")
    getDSA.findKeyword(tfname, "IPMI Event")
    status_write("Beginning Analysis\n")
    getDSA.analyzeResults(tfname, "Light Path")
    getDSA.analyzeResults(tfname, "IPMI Event")
    status_write(" TEST PASSED: Analysis Complete "+MT+"\n")
    getDSA.unmount()
#end

if  __name__  == "__main__":
    main()
