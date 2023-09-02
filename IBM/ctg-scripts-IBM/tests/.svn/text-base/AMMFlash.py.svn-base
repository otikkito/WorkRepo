'''
Created on Oct 13, 2009

@author: Megan Land
'''
import os, time, sys, platform, telnetlib, subprocess, re, stat, zipfile


OS_TYPE=sys.platform
currentTime = time.ctime()
info = "Current TIME: "+currentTime
architecture=platform.architecture()[0]
userid="USERID"
password="PASSW0RD"

class AMMFlash():
    '''
    Flashes latest AMM code
    '''

    def __init__(self):
        '''
        Constructor
        '''
        pass
    
    def qTesterSetup(self):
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
        else:
            #mount code server and status server
            print "mounting code directory............."
            os.popen(r'net use l: \\10.10.1.1\codes')
            print "mounting status directory............"
            os.popen(r'net use s: \\10.10.201.110\web')
            
            
    def parseInputs(self, inputs):
        global info
        
        options=inputs.split("@")
	print options
        newCodeLevel=""
        for e in options:
	    print e
            if "mm=" in e:
                match=re.search('(?<=mm=)\w+.\w+.\w+.\w+', e)
                mmIP=match.group(0)
            elif "version=" in e:
                match=re.search('(?<=version=)\w+', e)
                newCodeLevel=match.group(0)
	        print newCodeLevel
            else:
                print "invalid inputs"
                status= info + " Invalid Inputs\nTEST FAILED"
                self.writeStatus(status)
        return (mmIP, newCodeLevel)
    def findUXCodeName(self,osName):
        if "win" in osName:
            uxName="uxspi301.exe"
        else:
            os=osName.split("-")[0]
            uxName="uxspi400." +os
        return uxName
            
   
    def findCodeLevel(self,mmIP, uxspFile):
        
        global info
        global OS_TYPE
        global userid
        global password
        
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
            command="./" + uxspFile + " bc -s --mm-address=" + mmIP + " --mm-user=" + userid + " --mm-password=" + password
        else:
            command=uxspFile + " bc -s --mm-address=" + mmIP + " --mm-user=" + userid + " --mm-password=" + password
                
        print command
	try:
            check=os.popen(command)
            outputCheck=check.read()
            '''check=Popen(command, stdout=PIPE)
            outputCheck=check.stdout.read()'''
            
            print outputCheck
            
            match=re.search('(?<=Main Application BuildID : )\w+', outputCheck)
            currentCodeLevel=match.group(0)

        except OSError:
	    print "There was a problem"	
            sys.exit()
	return currentCodeLevel         
    def checkCodeLevel(self, mode, currentCodeLevel, newCodeLevel):
        if mode=="flash":
            if currentCodeLevel==newCodeLevel:
                print "Code levels are the same.  Exiting..."
                status=info + "New Code level is the same as the current code level.\nTEST PASSED"
                self.writeStatus(status)
           
                
        else:
            if currentCodeLevel==newCodeLevel:
                print "Code levels match. AMM flashed successfully."
                status= info + " Flash was successful\nTEST PASSED"
            else:
                print "Flash did not complete successfully"
                status=info + "Flash was not successful\nTEST FAILED"
            self.writeStatus(status) 
       
    def checkAMMFiles(self, codeLevel):
        global info
        print "checking file" 
        
        fileName="ibm_fw_amm_" + codeLevel.lower() + "_anyos_noarch.zip"
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
            codeDir="/root/" + codeLevel
            serverDir="/mnt/server/" + fileName
        else:
            codeDir="c:\\" + codeLevel
            serverDir="l:\\" + fileName
            
        print fileName 
        if os.path.exists(codeDir):
            for file in os.listdir(codeDir):
                if file=="CNETCMUS.PKT":
                    print "file on proxy server"
                    status= info+ " File on proxy server.  Moving on...\n"
                    self.writeStatus(status)
                    flag=0
                else:
                    flag=1
        else:
            flag=1
        if os.path.exists(serverDir)and flag==1:
            print "Code found on server"
            self.copyCode(fileName, codeDir)
        else:
	    print "Code not found"
            status=info + "Code not found.\nTEST FAILED."
            self.writeStatus(status)
            
        return (fileName, codeDir)
    
    def  checkUXFiles(self, uxName):
        global info
        global OS_TYPE
        
        
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
            path="/root/" 
        else:
            path="c:\\" 
            
        if os.path.exists(path+uxName):
            print "UXFile on server"
        else:
            uxFile=self.copyCode(uxName, path)
	    #ux=os.fdopen(uxFile, "r")
	    os.chmod(uxFile, stat.S_IEXEC)
    
    def copyCode(self,fileName, copyDirectory):
        global info
        global OS_TYPE
        
        status=info + " Copying " + fileName
        self.writeStatus(status)
        
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
            serverDir="/mnt/server/"
            copy="cp " + serverDir+fileName + " " + copyDirectory
            
        else:
            serverDir="l:\\"
            copy= "copy " + serverDir+fileName + " " + copyDirectory
        
        if not os.path.exists(copyDirectory):
            command="mkdir " + copyDirectory
            os.popen(command)
        else:
            print "Code directory exists on server"
        print copy 
        output = os.popen(copy).read()
        print output

        #check to make sure file copied successfully
        fileList=os.listdir(copyDirectory)
        if fileName in fileList:
           print "File copied successfully"
           status=info + " File copied to target blade\n"
           self.writeStatus(status)
        #file copy was not successful.  exit test
        else:
            print "File failed to copy to target blade"
            status="File could not be copied to target blade. \nTEST FAILED\n"
            self.writeStatus(status)
	return fileName
       
    def extractCode(self, fileName, codeLevel):
        global info
        global OS_TYPE
        
        status=info +" Unziping code file\n"
        self.writeStatus(status)

        if OS_TYPE=='linux' or OS_TYPE=='linux2':
            directory="/root/" + codeLevel
        else:
            directory="c:\\" + codeLevel

        try:
            os.chdir(directory)
            packet=zipfile.ZipFile(fileName, "r")
            packet.extractall()
            packet.close()
        
        except:
            status=info + " File not could be extracted.\nTEST FAILED."
            self.writeStatus(status)
            
    def updateCode(self, uxspCode, mmIP, codeDir):
        global info
        global userid
        global password
        global OS_TYPE
        
        status=info + " Flashing MM\n"
        self.writeStatus(status)
        
        if OS_TYPE=="linux" or OS_TYPE=="linux2":
            update="./" + uxspCode + " bc -m --mm-address=" + mmIP + " --mm-user=" +userid + " --mm-password=" + password +  " --mm-file=" + codeDir + "/CNETCMUS.pkt"
	    os.chdir("/root/")
        else:
            update=uxspCode + " bc -m --mm-address=" + mmIP + " --mm-user=" +userid + " --mm-password=" + password +  " --mm-file=" + codeDir + "\\CNETCMUS.pkt" 
	    os.chdir("c:\\")
        
        output=""
        try:   
	    print update  
            p=os.popen(update)
	    output=p.read()
	    print output
	    print "Waiting for flash to complete"
            #wait for update and reboot to complete 5m
            status=info + " Waiting 5 minutes for update and reboot to complete.\n"
            self.writeStatus(status)
            time.sleep(5*60)
        
        except:
            print " Flash could not complete"
            status=info + " Flash did not complete.\nTEST FAILED."
            self.writeStatus(status)
        

        
    def writeStatus(self, status):
        '''writes to the status file. Modified by Jeff Marcom's dsa-FlashUp.py'''
        global OS_TYPE
        global logFile
        
        #print status
        
        if OS_TYPE == 'linux' or OS_TYPE == 'linux2':
            #open and write to status file
            statusFile="/root/AMMFlash-" + sys.argv[1] + "-" + sys.argv[2] + ".txt"
            cmdline_Complete = "cp %s /mnt/web/var/www/html/complete/ " % statusFile
            cmdline_Status = "cp %s /mnt/web/var/www/html/status/ " % statusFile
        else:
            statusFile="c:\\AMMFlash-" + sys.argv[1] + "-" + sys.argv[2] + ".txt" 
            cmdline_Complete="copy %s s:\\complete\\ " % statusFile
            cmdline_Status="copy %s s:\\status\\ " % statusFile
            
        open(statusFile,'a').write(status)
        
        #create command line operations 
        
        if status.find("PASSED") >= 0 or status.find("FAILED") >= 0:
            os.popen(cmdline_Complete)
            print "exiting script........"
            os.remove(statusFile)
            self.unmount()
            time.sleep(5)
            sys.exit()
        else:
            os.popen(cmdline_Status)
            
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
    
def main(argv):
        
    osName=argv[1]
    queueNum=argv[0]
    args=argv[2]
    OS_TYPE=sys.platform
    newCodeLevel=""
        
    flash=AMMFlash()
    
    flash.qTesterSetup()
    (mmIP, newCodeLevel)=flash.parseInputs(argv[2])    
    uxName=flash.findUXCodeName(osName)
    flash.checkUXFiles(uxName)
    currentCode=flash.findCodeLevel(mmIP, uxName)
    flash.checkCodeLevel("flash", currentCode, newCodeLevel) 
    (fileName, copyDirectory)=flash.checkAMMFiles(newCodeLevel)
    flash.extractCode(fileName, newCodeLevel)
    flash.updateCode(uxName,mmIP, copyDirectory)
    updatedCodeLevel=flash.findCodeLevel(mmIP, uxName)
    flash.checkCodeLevel("verify", updatedCodeLevel, newCodeLevel)
if __name__=="__main__":
    main(sys.argv[1:])
