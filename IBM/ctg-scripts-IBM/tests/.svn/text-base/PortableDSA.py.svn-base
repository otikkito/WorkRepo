#!/usr/bin/env Python
'''
Created on Aug 3, 2009
@author: Megan Land (mland@us.ibm.com)

@version 1.0
'''
import os, subprocess, re, sys, platform, time, commands, stat, threading


class RunDSA(threading.Thread):
    ''' Thread to run DSA with timer'''
    def __init__(self, command, threadName, logFile):
        threading.Thread.__init__(self,name=threadName)
        self.command=command
        self.logFile=logFile
    def run(self):
        
        try:
            output=self.command
            p=subprocess.Popen(self.command, stdout=subprocess.PIPE, stdin=subprocess.PIPE, shell="true")

            while output!='':
                output=p.stdout.readline()
                print output
                open(self.logFile, "a").write(output)
                p.stdin.write("y\r\n")
                
                #print os.getcwd()
                    
                 
        
        except OSError:
            print "DSA experienced a problem"
            status="DSA had a problem. \n TEST FAILED"
            PortableDSA.writeStatus(status)
        except IOError:
            pass
            
        
class TimeDSA(threading.Thread):
    '''Timer thread for DSA'''
    def __init__(self, threadName):
        threading.Thread.__init__(self, name=ThreadName)
    def run(self):
        time.sleep(1800)  #sleep 30 minutes


#global variables
text=0
html=0
noXML=0
ux=0
dsaOptions=""
version=""
OS_TYPE=sys.platform
currentTime = time.ctime()
info = "Current TIME: "+currentTime
architecture=platform.architecture()[0]
logFile=""
logFolder = sys.argv[2]+'-'+sys.argv[1]

class PortableDSA():
    '''
    Runs portable DSA through Qtester
    '''

    
    def __init__(self, osName, options):
        '''
        Constructor
        '''
        self.osName=osName
        self.options=options
        
    
    def remoteServerConnect(self):
        '''Code was dervived from Jeff Marcom\'s DSA-FlashUp file'''
        global OS_TYPE
            #manually mounting server instead of using urlretrieve or ftp because of environment
        if OS_TYPE == 'linux' or OS_TYPE == 'linux2':
            #check for previous code directory
            if os.path.exists('/mnt/server/'):
                print "code server exists!................."
            else:
                os.mkdir('/mnt/server')
            if os.path.exists('/mnt/web/'):
                print "status server exists!........"
            else:
                os.mkdir('/mnt/web/')
            #mount server so that we can cp code levels from it later
            print "mounting code server.........."
            os.popen('mount 10.10.201.110:/data/codes /mnt/server')  #mount code server
            print "mounting status server....."
            os.popen('mount 10.10.201.110:/ /mnt/web/')
            log="Mounted servers"
            self.writeLog(log)
            
        else:
            #mount code server and status server
            print "mounting code directory............."
            os.popen(r'net use l: \\10.10.1.1\codes')
            print "mounting status directory............"
            os.popen(r'net use s: \\10.10.201.110\web')
            log="Mounted servers"
            self.writeLog(log)
    
    def parseInputs(self, inputString):
        '''Splits the program inputs and uses them to build the file name and set appropriate flags.'''              
	#global variables
    	global version
        global text
        global html
        global noXML
        global info
    	global dsaOptions
        global ux
    	dsaOptions="-b "
    	#split up inputs
        #read inputs and perform appropriate action
        for element in inputString.split('@-'):
            #parse version number
            if "version=" in element:
                versionList=element.split('=')
                version=versionList[1]
                #check to make sure version is in the correct format
                
            #check for html option        
            elif element=='v':
                html=1
                dsaOptions+="-v "
            #check for noXML option    
            elif element=='x':
                noXML=1
                dsaOptions+="-x "
            #check for text option
            elif element=="text":
                text=1
                dsaOptions+="-text "
            #check for diags option    
            elif element=="diags":
                diags=1
                dsaOptions+="-diags "
            #check for update
            elif element=="-update":
                dsaOptions+="--update "
            elif element=="ux":
                dsaOptions+="-ux "
                ux=1
            elif element=="-chkupdate":
                dsaOptions+="--chkupdate "
            elif element=="-uppdate":
                dsaOptions+="--uppdate"
            
            #check for DSA Log Level option
            elif "DSA_LOGLEVEL=" in element:
                logList=element.split('=')
                logLevel=logList[1]
                dsaOptions+="DSA_LOGLEVEL=" + logLevel
            #Anything else is invalid    
            else:
                print "Invalid input"
                status=info+"Invalid input.\nSee script help file for correct inputs.\nTEST FAILED.\n"
                self.writeStatus(status)
             
	
	return dsaOptions #return dsaOptions to be available later
    
    def clearDir(self):
        '''Clear the IBM_Support directory to make testing easier'''
        global OS_TYPE
        print "Clearing IBM_Support directory"
        status=info + " Clearing IBM_Support directory....\n"
        self.writeStatus(status)
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
            supportPath="/var/log/IBM_Support"
            if os.path.exists(supportPath):
                try:
                    os.popen("rm -rf "  + supportPath)
                except:
                    print "WARNING:  IBM_Support directory could not be cleared."
                    status=info + " WARNING:  IBM_Support directory could not be cleared. \n Test results may not be accurate."
                    self.writeStatus(status)
            else:
                print "IBM_Support directory does not exist.  Moving on..."
        else:
            supportPath="c:\\IBM_Support\\"
            if os.path.exists(supportPath):
                try:
                    os.popen("rmdir /S /Q " + supportPath)
                except:
                    print "WARNING:  IBM_Support directory could not be cleared."
                    status=info + " WARNING:  IBM_Support directory could not be cleared. \n Test results may not be accurate."
                    self.writeStatus(status)
            else:
                print "IBM_Support directory does not exist.  Moving on..."
     
    #end
    
    def checkFile(self,fileName, version):
        '''Check to see that the file exists and copy it to the system in test'''
        path1=""
        path2=""
        global OS_TYPE
        status=info+" Checking for DSA file...\n"
        self.writeStatus(status)
        #check for Linux and create path to file
        if OS_TYPE == 'linux' or OS_TYPE == 'linux2':
            path1=os.path.join("/root/", fileName)
            path2=os.path.join("/mnt/server/", fileName)
            print os.path.isfile(path1) #print for testing
            #if file is not already on system desktop, copy it there
            if not os.path.isfile(path1):
                if os.path.isfile(path2):  #this will always return true, but shouldn't. isfile() always returns false
                    print "DSA file exists on Server"
                    status="DSA file exists on remote server.\nCoyping file...\n"
                    self.writeStatus(status)
                    self.copyFile(path2)
                #return status and exit for file not found
                else:
                    print "DSA file not found"
                    status=info+" DSA file not found.\n TEST FAILED\n"  
                    self.writeStatus(status)
                    time.sleep(3)
 #file already on system
            else:
               print "DSA file is already on target blade"
       #windows        
        else:
            #create path to file
            path1=os.path.join("c:\\",fileName)
            path2=os.path.join("l:\\", fileName)
            
            status=path1 + "\n"
            self.writeStatus(status)
            #check for file on system
        
            if not os.path.isfile(path1):
                if os.path.isfile(path2):  #will always return true, need alternative.  isfile() always returns false
                    print "DSA file exists on Server"
                    status=info +" DSA file exists on remote server.  Coyping file..."
                    self.writeStatus(status)
		    #copy file
            	    self.copyFile(path2)
                #return status and exit since file not found
                else:
                    print "DSA file not found"
                    status=info + " DSA file not found.\nTEST FAILED\n"  
                    self.writeStatus(status)
    
	    #file already on server
            else:
                print "DSA file is already on target blade"
            #end
    
    def copyFile(self, filePath):
        '''Copies file to server'''
        global OS_TYPE
        output=None
        #check for linux and copy file
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
            directory="/root/"
            copy="cp " + str(filePath) + " " + directory
        #copy file on Windows    
        else:
            directory="c:\\"
            copy="copy " + str(filePath) + " " + directory
        print copy
        
        #output=subprocess.Popen(copy, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        output = os.popen(copy).read()
        self.writeLog(output)
            
        fileName=os.path.split(filePath)[1]
        #check to make sure file copied successfully
        fileList=os.listdir(directory)
        if fileName in fileList:
           print "File copied successfully"
           status=info + " File copied to target blade\n"
           self.writeStatus(status)
        #file copy was not successful.  exit test
        else:
            print "File failed to copy to target blade"
            status="File could not be copied to target blade. \nTEST FAILED\n"
            self.writeStatus(status)

     #end
        
    
    def runFile(self,fileName, dsaOptions):
        '''Runs DSA program'''
        global OS_TYPE
        global info
        global logFile
        logText=""
        status=info+" Running DSA\n"
        #change directory where file is
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
            os.chdir("/root/")
            self.writeStatus(status)
            os.chmod(fileName, stat.S_IEXEC)
            #create command
            command="./"+fileName+ " " + dsaOptions
            logDir="/var/log/IBM_Support"
            print command  #print command
            self.writeStatus(command + "\n")
        else:
            os.chdir("c:\\")
            self.writeStatus(status)
            #create command
            command=fileName + " " + dsaOptions
            logDir="c:\\IBM_Support"
            print command
            self.writeStatus(command+ "\n")
            
        #run file.
        try:
            #log=open("PortableDSA.log", "a+")
            DSA=RunDSA(command,"PortableDSA", logFile)
            DSA.start()
            DSA.join(1800)
            
            #check to see if DSA timed out
            if DSA.isAlive():
                print "DSA did not complete"
                status=info + " DSA did not complete. \n TEST FAILED."
            else:    
                #check for completeness
                logText=open(logFile, "r").read() 
                if "compatible mode" in logText:
                    status=info + " NOTE: DSA ran in compatibility mode\n"
                    self.writeStatus(status)
                if "capture completed" not in logText:
                    print "DSA failed to complete"
                    status="DSA failed to complete. \n TEST FAILED."
                            
        except RuntimeError: 
           print "DSA had a problem"
           status="DSA experienced a problem. \nSee logs for more details.\nTEST FAILED.\n"
           os.chdir(logDir)
           dsaLogFile=os.listdir(os.getcwd())
           output=open(os.path.join(logDir, dsaLogFile[0]), "r").read()
           logText=''.join(output)
        finally:
           self.writeLog(logText)
           self.writeStatus(status) 
           
    def checkOutputs(self):
        '''Checks the output files created by DSA in IBM_Suppport'''
        global text
        global html
        global noXML
        global ux
        global logFile
        global OS_TYPE
        global info
        filename=""
        extension=""
        
        status=info+"Checking DSA output files...\n"
        self.writeStatus(status)
        #check output directory
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
            os.chdir("/var/log/IBM_Support/")
        else:
            os.chdir("c:\\IBM_Support\\")
        #make a list of files in IBM_Support directory
        outputList=os.listdir(os.getcwd())
        if outputList==None and noXML==0:
            status=info+" No Outputs Found.\n TEST FAILED"
            self.writeStatus(status)
        else:
            
            #Dictionary of file extensions and their check methods        
            extDir={".txt":self.checkText, ".gz":self.checkXML, ".html":self.checkHTML}
    
            #loop through files
            for file in outputList:
                #checks for html since it's in a directory
                if os.path.isdir(file):  
                    f=extDir[".html"]
                    filename=file
                    extension="html"
                    self.copyOutput(filename, extension)
                #check for .txt and .xml
                else:
                    (filepath, filename)= os.path.split(file)
                    (shortname, extension)= os.path.splitext(filename)               
                    #create function reference
                    if extension not in extDir.keys():
                        print "Found output files not relevant to test."
                        status="Extraneous files found.  Files will not be copied.\n"
                        self.writeStatus(status)
                    else:
                        f=extDir[extension]
                        self.copyOutput(filename, extension)
                #call function        
                f()
                
            #end for
            status="Outputs OK \nTEST PASSED.\n"
            self.writeStatus(status)
    #end    
    
    
    def checkText(self):
        '''Checks text flag if text file is found'''
        if text==1:
            print "Found Text File"
        else:
            print "Text file found but not requested"
            status="Text file found with no -text input. \nTEST FAILED\n"
            self.writeStatus(status)
    #end
    
    def  checkHTML(self):
        '''Checks html flag if directory found.'''
        if html==1:
            print "Found HTML folder"
        else:
            print "HTML found but not requested"
            status="HTML folder found with no -v input. \nTEST FAILED\n"
            self.writeStatus(status)
    #end
    
    def checkXML(self):
        '''Checks noXML flag if xml is found'''
        if noXML==1:
            print "XML file found when not requested"
            status="XML file found with -x input. \nTEST FAILED\n"
            self.writeStatus(status)
        else:
            print "XML file found."
            
    #end
    def copyOutput(self, outputFile, extension):
        '''Copies DSA output files to log folder on Qtester Server'''
        global info
        global logFolder
        global OS_TYPE
        
        print "Copying %s File" % extension
        status=info + " Copying " + extension + " File\n"
        self.writeStatus(status)
        #check for linux
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
            command="cp -r /var/log/IBM_Support/" + outputFile + " /mnt/web/var/www/html/logs/"+logFolder
            print command
        #windows
        else:
            command='copy c:\\IBM_Support\\' + outputFile + ' s:\\logs\\'+logFolder+'\\'
            print command
        #copy file    
        try:
            output=os.popen(command).read()
            self.writeLog(output)
        except OSError:
            print "File Could not be copied"
            status=info + " " + extension + "file could not be copied\n"
            self.writeStatus(status)
    
    def unmount(self):
        '''Unmounts server and web directories'''
        global OS_TYPE
        #Checks for linux and unmounts
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
	    print "Unmounting code server..."
            os.popen("umount /mnt/server")
	    print "Unmounting web server.."
            os.popen("umount /mnt/web")
        #Unmounts windows    
        else:
	    print "Unmounting code server"
            os.popen("net use l: \\delete")
	    print "Unmounting web server"
            os.popen("net use s: \\delete")
        
    #end
    
    def writeStatus(self, status):
        '''writes to the status file. Modified by Jeff Marcom's dsa-FlashUp.py'''
        global OS_TYPE
        global logFile
        if OS_TYPE == 'linux' or OS_TYPE == 'linux2':
            #open and write to status file
            statusFile="/root/PortableDSA-" + sys.argv[1] + "-" + sys.argv[2] + ".txt"
            cmdline_Complete = "cp %s /mnt/web/var/www/html/complete/ " % statusFile
            cmdline_Status = "cp %s /mnt/web/var/www/html/status/ " % statusFile
        else:
            statusFile="c:\\PortableDSA-" + sys.argv[1] + "-" + sys.argv[2] + ".txt" 
            cmdline_Complete="copy %s s:\\complete\\ " % statusFile
            cmdline_Status="copy %s s:\\status\\ " % statusFile
            
        open(statusFile,'a').write(status)
        
        #create command line operations 
        
        if status.find("PASSED") >= 0 or status.find("FAILED") >= 0:
            os.popen(cmdline_Complete)
            print "exiting script........"
            os.remove(statusFile)
	    log=open(logFile, 'r')
	    logRead=log.read()
	    print logRead
	    log.close()
            os.remove(logFile)

            self.unmount()
            time.sleep(5)
            sys.exit()
        else:
            os.popen(cmdline_Status)
            
                        
    def writeLog(self, log):
        '''Based on Jeff Marcom's dsa-FlashUp.py'''
        global logFile
        global logFolder
        #print "Write Log"
        #declare log folder name
        
        #write to log file
        if OS_TYPE == 'linux' or OS_TYPE == 'linux2':
            logFile="/root/PortableDSA.log"
            open(logFile, "a").write(log)
            #check for previous log path if path does not exist we will create it
            if os.path.exists('/mnt/web/var/www/html/logs/'+logFolder):
                print "log path exists!................."
            else:
                #make log directory
                os.mkdir('/mnt/web/var/www/html/logs/'+logFolder)
            #copy log to folder
            os.popen('cp ' + logFile +' /mnt/web/var/www/html/logs/'+logFolder+'/')
        else:
            logFile="c:\\PortableDSA.log"
            open(logFile, "a").write(log)
            #check for previous log path if path does not exist we will create it
            if os.path.exists('s:\\logs\\'+logFolder):
                print "log folder exists!..............."
            else:
                os.mkdir('s:\\logs\\'+logFolder+'\\')
            #copy log to folder
            os.popen('copy ' + logFile + ' s:\\logs\\'+logFolder+'\\')
    #end
    
    def buildVersion(self):
        '''Builds the full DSA file name for the given version'''
        dist=""
        instSize=""
        versionList=version.split(".")
        if "_" in versionList[1]:
            nameBreak="_"
        else:
            nameBreak="-"
    
        #checks for windows
        print self.osName
        if "win" in self.osName:
            dist="windows"
            #check for 3.0 and above
            if versionList[0]>=3:
                instSize="32-64"
            else:
                instSize="noarch"  #name listed in file name
        #checks for vmware since it's not supported.
        elif "vmware" in self.osName:
            print "VMWare is not a supported OS."
            status="VMWare is not a supported OS.\nPlease select a compatable OS.\nTEST FAILED."
            self.writeStatus(status)

        #checks for linux
        else:
            osList=self.osName.split('-')
            dist=osList[0]
            #checks for sles 11 because there are no updates--yet
            if dist=="sles11":
                instSize=osList[1]
            #all other linux distros with updates    
            else:
                instSize=osList[2]
	    #creates filename for windows
        if dist=="windows":
            fileName="ibm_utl_dsa_" + str(version) + nameBreak + "portable" + '_' + str(dist) + "_" + str(instSize) + ".exe"
            return fileName
        #checks for concurrent instruction sizes and creates file name for linux
        else:
            if instSize!=architecture:
                print "You are trying to run a different version of DSA then that of your OS."
                status=info + "Your DSA version does not match your OS version. Exiting Test."
                self.writeStatus(status)
                sys.exit()
            #instruction sizes match.  renaming for filename convention
            else:
                if "32" in instSize:
                    instSize="i386"
                else: 
                    if versionList[0]>=3:
                        instSize="x86-64"
                    else:
                        instSize="x86_64"
                fileName="ibm_utl_dsa_" + str(version) + nameBreak + "portable" + '_' + str(dist) + "_" +instSize
                return fileName   
    #end
    
    def checkVersion(self, version):
        '''checks to make sure supplied version number is vaild.  Valid version is (digit)(digit)a'''
        versionOk=re.search("[0-9|0-9]a", version) #checks to make sure version is only two digits with the a.
        return versionOk
        
    #end
    
def main(argv):
    '''Runs program'''    
    osName=sys.argv[2]
    inputs=sys.argv[3]
        
    #new instance of class to run program    
    newDSA=PortableDSA(osName, inputs)
    
    newDSA.remoteServerConnect()
    dsaOptions=newDSA.parseInputs(inputs)
    dsaFile=newDSA.buildVersion()
    dsaFilePath=newDSA.checkFile(dsaFile,version)
    newDSA.clearDir()
    newDSA.runFile(dsaFile,dsaOptions)
    newDSA.checkOutputs()
    newDSA.unmount()
        
if __name__=="__main__":
    main(sys.argv[1:])     
