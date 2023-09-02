#! /opt/python/bin/python

'''
Integral Functions
Department 38VA
Authors: Lauren Chapman, Jeffry Walsh, Michael Shelton

iftCpuAUtomate.py:: a utility to automate IFT CPU Cache testing,
it also launches an MPx CPU test. See help: iftCpuAutomate.py -h
for cmd line requirements.
'''

import os
import threading
import subprocess
import time
import platform
import socket
import sys
import zipfile
import optparse
import shutil
import logging, logging.config
import re
import qtesterIFT

#--------------------------------###Global Vars###------------------------------------#

#this should be changed to whatever the file name is minus the extension
scriptName = "iftCacheAutomate"
ipImm = sys.argv[1]
osVer = sys.argv[2]

#-------------------------------######optParse######----------------------------------#
'''adding cmd arg stuff here. still needs work.'''

desc="""This application performs an Integral Functions CPU
test using the MPx stress application. Demand Based Switching
will be tested on processors that support this feature."""

#fix for abnormal arg @ deliminator
for i in range(len(sys.argv)):
    fixArg = sys.argv[i].split("@")
    sys.argv[i] = fixArg[0]
    for k in xrange(len(fixArg)):
        if fixArg[k] in sys.argv:
            pass
        else: sys.argv.append(fixArg[k])


parser = optparse.OptionParser(description=desc, version='%prog version 0.02')

parser.add_option('--hours', dest="testHours",
                  action='store',
                  help='sets test run hours')
parser.add_option('--mins',
                  action="store", dest="testMins",
                  help='set test time to run in mins\n')
parser.add_option('--cache',
                  action="store", dest="cpuCache",
                  help='cache size expected\n')
parser.add_option('--logging',
                  action="store", dest="logLevel",
		  help='enable debug:--logging=debug\n')

(opts, args) = parser.parse_args()

#add chk to make test time mandatory
if not opts.testHours and not opts.testMins:
    print "ERROR: You must supply run duration.\n"
    parser.print_help()
    sys.exit(1)

#i will optimize this logic (or lack of) when my head is clear
if opts.testHours and opts.testMins:
    print "ERROR: You may only choose test duration in hours\n or minutes.\n"
    parser.print_help()
    sys.exit(1)

if opts.testHours and str.isdigit(opts.testHours) and int(opts.testHours) > 0:
    print "test will run " + opts.testHours + " hours\n"
elif opts.testHours:
    print "ERROR: invalid duration.\n"
    sys.exit(1)


if opts.testMins and str.isdigit(opts.testMins) and int(opts.testMins) > 0:
    print "test will run " + str(opts.testMins) + " minutes \n"
elif opts.testMins:
    print "ERROR: invalid duration.\n"
    sys.exit(1)

if opts.testHours:
    testDuration = int(opts.testHours) * 60
    testDuration = str(testDuration)
elif opts.testMins:
    testDuration = opts.testMins

#add feature to validate cpuCache against detected cache (default to 1MB)
if opts.cpuCache:
    cpuCache = opts.cpuCache
else:
    cpuCache = 1

#-------------------------------######Logging######----------------------------------#
'''
Global logging interface to create more debug info
'''
loggingLevel = str(opts.logLevel)
loggingLevel = loggingLevel.lower()

if loggingLevel == "debug":

    logging.basicConfig(
        filename="/logs/cacheTest.log",
	format = "%(levelname)s %(asctime)s %(message)s",
	level = logging.DEBUG
    )

else:
    logging.basicConfig(
        filename="/logs/cacheTest.log",
	format = "%(levelname)s %(asctime)s %(message)s",
	level = logging.INFO
    )

logging.info("Application started")



#-------------------------------#####FUNCTIONS#####----------------------------------#


def clearscreen():
    'generic function to clear console screen in windows and *nix'
    if os.name == "posix":
        # *nix
        os.system('clear')
    elif os.name in ("nt", "dos", "ce"):
        # win
        os.system('CLS')

        

def getCores():
    'function to get the number of cpu cores'
    
    if platform.uname() [0]== 'Linux':
        nCores = os.sysconf('SC_NPROCESSORS_ONLN')
    elif platform.uname() [0]== 'Windows':
        #nCores = int(os.environ["NUMBER_OF_PROCESSORS"])
        stdout_handle = os.popen("echo %NUMBER_OF_PROCESSORS%", "r")
        nCores = int(stdout_handle.read())
    else:
        print "ERROR::Operating System not recognized. Unable to query CPU Core info!!!\n"
        print "Function: getCores()\n"
        sys.exit(2)

    return nCores


def splashLogo():
    'function to display ascii logo -- splashscreen'

    clearscreen()
    print "\n"
    print "@@@  @@@@@@@@  @@@@@@@     @@@@@@@   @@@  @@@  @@@       @@@@@@@@   @@@@@@"
    print "@@@  @@@@@@@@  @@@@@@@     @@@@@@@@  @@@  @@@  @@@       @@@@@@@@  @@@@@@@"
    print "@@!  @@!         @@!       @@!  @@@  @@!  @@@  @@!       @@!       !@@"
    print "!@!  !@!         !@!       !@!  @!@  !@!  @!@  !@!       !@!       !@!"
    print "!!@  @!!!:!      @!!       @!@!!@!   @!@  !@!  @!!       @!!!:!    !!@@!!"
    print "!!!  !!!!!:      !!!       !!@!@!    !@!  !!!  !!!       !!!!!:     !!@!!!"
    print "!!:  !!:         !!:       !!: :!!   !!:  !!!  !!:       !!:            !:!"
    print ":!:  :!:         :!:       :!:  !:!  :!:  !:!   :!:      :!:           !:!"
    print " ::   ::          ::       ::   :::  ::::: ::   :: ::::   :: ::::  :::: ::"
    print ":     :           :         :   : :   : :  :   : :: : :  : :: ::   :: : :"
    print "\n"
    time.sleep(1)
    clearscreen()


def appInfo():
    'function to display dept and author info'

    print "Integral Functions Dept. 38V8\n"
    print "CPU Cache Test\n"
    print "Authors:\n \tLauren Chapman leboucha@us.ibm.com\n\tJeffry Walsh jeffryw@us.ibm.com\n\tMike Shelton sheltonm@us.ibm.com\n"
    print "Tools:\tMPx\n"
    time.sleep(5)
    clearscreen()


def sysInfo(nCores):
    'function to display system info near beginning of script'
    

    print "System Configuration:\n" 
    print "Number of CPU cores: " + str(nCores)
    print "Operating System: " + platform.uname()[0]
    print "OS Name: " + platform.uname()[2]
    print "Service Pack: " + platform.uname()[3]
    if platform.uname()[0] == 'Linux':
        print "Linux Distro: " + platform.dist()[0]
        print "Distro Ver: " + platform.dist()[1]
        print "Dist Codename: " + platform.dist()[2]
    elif platform.uname()[0] == 'Windows':
        print "Windows Info: " # doesn't work tuple -> + platform.win32_ver()
        print "Win Distro: " + platform.win32_ver()[0]
        print "Win Build: " + platform.win32_ver()[1]
        print "Win SP: " + platform.win32_ver()[2]
        print "Win Notes: " + platform.win32_ver()[3]
    print "Hostname: " + platform.uname()[1]
    print "Archtecture: " + platform.uname()[4]
    print "CPU Info: " + platform.uname()[5] 
    print "IP Address: " + str(getIp()) 

    time.sleep(5)
    clearscreen()
    

def mpxExists():
    'function to verify mpx is installed in the /mpx directory'


    if platform.uname()[0] == 'Linux':
        if os.path.exists('/mpx'):
            print "MPx folder present."
        else:
            print "ERROR: Please install Mpx into the /mpx folder!\n"
            print "Function: mpxExists()\n"
	    logging.error("MPx not found in /mpx by mpxExists() function")
            sys.exit(3)
    
    elif platform.uname()[0] == 'Windows':
        if os.path.exists('c:\\mpx'):
            print "MPx folder present."
        else:
            print "ERROR: Please install Mpx into the /mpx folder!\n"
            print "Function: mpxExists\n"
	    logging.error("MPx not found in /mpx by mpxExists() function")
            sys.exit(3)
    
    else:
        print "ERROR: Unsupported operating system.\n"
        print "Function: mpxExists()\n"
	logging.error("Unsupported os detected by mpxExists() function")
        sys.exit(4)
    

def activateTest():
    'function to display banner when test is activated'

    print " _____         _      ___       _   _            _           _"       
    print "|_   _|       | |    / _ \     | | (_)          | |         | |"      
    print "  | | ___  ___| |_  / /_\ \ ___| |_ ___   ____ _| |_ ___  __| |"      
    print "  | |/ _ \/ __| __| |  _  |/ __| __| \ \ / / _` | __/ _ \/ _` |"      
    print "  | |  __/\__ \ |_  | | | | (__| |_| |\ V / (_| | ||  __/ (_| |_ _ _" 
    print "  \_/\___||___/\__| \_| |_/\___|\__|_| \_/ \__,_|\__\___|\__,_(_|_|_)\n"
    

def deActivateTest():
    'function to display banner at end of the test'

    print " _____         _                               _      _"         
    print "|_   _|       | |                             | |    | |"        
    print "  | | ___  ___| |_    ___ ___  _ __ ___  _ __ | | ___| |_ ___"   
    print "  | |/ _ \/ __| __|  / __/ _ \\| '_ ` _ \\| '_ \| |/ _ \\ __/ _ \\"
    print "  | |  __/\__ \ |_  | (_| (_) | | | | | | |_) | |  __/ ||  __/_" 
    print "  \_/\___||___/\__|  \___\___/|_| |_| |_| .__/|_|\___|\__\___(_)"
    print "                                        | |"                     
    print "                                        |_|"          
    

def getIp():
    'function to get ip address of system under test'

    hostName = platform.node()
    port = 80
    ip = socket.getaddrinfo(hostName, port)[0][-1][0]
    return ip


def createMpxCache(testDuration,nCores):
    'function to generate the cache test script for mpx'

    #clear old mpx scripts
    try:
        os.remove("/mpx/scripts/" + platform.node() + "cacheTestGen.mpx")
    except:
        pass

    try:
        os.remove("/mpx/scripts/" + platform.node() + "cacheTestScript.mpx")
    except:
        pass

    #get architecture
    if platform.uname()[4] == 'x86_64':
        arch = '64'
    else:
        arch = '32'
    
    #generate script commands for mpx          
    try:
        myCpuScript = open("/mpx/scripts/" + platform.node() + "cacheTestGen.mpx","w")
        myCpuScript.write("tmodule -t MPxVirtualMemoryTestModule --tcmd=\"genscript --test=cache --scriptname=" + platform.node() + "cacheTestScript.mpx --threads=" \
        + str(nCores) + " --memtotest=" + str(cpuCache) + ":MB --loops=0 --logtime=0 --rmins=" + testDuration + \
        " --leveloption=" + arch + " --stoponerror=no --disablesync=no --diskptransfers=0  --diskaptransfers=0\"\n")
            
        myCpuScript.write("\n")
        myCpuScript.write("runscript " + platform.node() + "cacheTestScript.mpx")
        myCpuScript.close()
        logging.info("created MPx script")
    except ValueError:
        print "Cannot create MPx Script\n"
        print "Function: createMpxCache()\n"
        logging.error("Cannot create mpx script in createMpxCache() function")
        sys.exit(5)
            
    
def cleanup (nCores):
    'write a Log file and pull system data'
    
 
    print "Creating log file..."

    if platform.uname()[0] == 'Windows':
        try:
            if os.path.exists('c:\\logs'):
                logFile = open("c:\\logs\\myTestResults.txt","w")
            else:
                os.mkdir("c:\\logs")
                logFile = open("c:\\logs\\myTestResults.txt","w")
        except ValueError:
            print "Unable to create log file!"
	    logging.error("Unable to create log file from cleanup() function")

    elif platform.uname()[0] == 'Linux':
        try:
            if os.path.exists('/logs'):
                logFile = open("/logs/myTestResults.txt","w")
            else:
                os.mkdir("/logs")
                logFile = open("/logs/myTestResults.txt","w")
        except ValueError:
            print "Unable to create log file!"
	    logging.error("Unable to create log file from cleanup() function")


    logFile.write("Integral Functions Dept. 38V8\n\n")
    logFile.write("Central Processing Unit Test\n\n")
    logFile.write("Number of CPU cores: " + str(nCores) + "\n")
    logFile.write("Operating System: " + platform.uname()[0] + "\n")
    logFile.write("OS Name: " +platform.uname()[2] + "\n")
    logFile.write("Service Pack: " + platform.uname()[3] + "\n")
    logFile.write("Hostname: " + platform.uname()[1] + "\n")
    logFile.write("Archtecture: " + platform.uname()[4] + "\n")
    logFile.write("CPU Info: " + platform.uname()[5] + "\n")
    logFile.write("IP Address: " + str(getIp()) + "\n\n")
    logFile.write("Test Results:\n")
    #logFile.write("DBS Result: " + dbsStatus + "\n")
    logFile.close()
    logging.info("System info has been written to log file")
    print "Log opened and written to..."
   
   
    #zip up files
    ##not tested yet
    try:
        print "Attempting ZIP..."

        for jeff in os.listdir('/mpx/logs/'):
            shutil.copy('/mpx/logs/' + jeff, '/logs/')
            os.remove('/mpx/logs/' + jeff)
        i = 0
        try:
            os.remove('/logs/' + ipImm + '-' + osVer + '-' + scriptName + '.zip')
        except:
            print "Meh."
        for f in os.listdir('/logs/'):
            try:
                myZipFile
            except NameError:
                myZipFile = zipfile.ZipFile('/logs/' + ipImm + '-' + osVer + '-' + scriptName + '.zip', 'w')
            #myFile = os.listdir('/logs')[i]
            myZipFile.write('/logs/' + f)
            i = i + 1
        myZipFile.close()
        print "Attempt complete..."
        logging.info("Log files have been created")     

    except ValueError:
        print "Unable to create log archive!"
	logging.error("ERROR creating log archive")

    #The End
    print "Halt process..."
    deActivateTest()


            
#--------------------------------#######Classes#######----------------------------#

#GetWinCpuSpeed class implemented launches a vbs script to pull
#ONLY the first cpu core speed. Went with the vbs script to avoid
#using pywin32. Which I may or may not implement later.
class GetWinCpuSpeed ( threading.Thread ):
    '''
    class to launch vbscript which pulls windows cpu speed
    '''

    def run ( self ):
        if os.path.isfile("c:\\clockspeed.log"):
            os.remove("c:\\clockspeed.log")
        retcall = subprocess.call("cscript c:\\scripts\\ClockSpeed.vbs", shell=True, stdout=subprocess.PIPE)
        
        if retcall == 0:
            logging.debug("ClockSpeed.vbs ran successfully.")
        elif retcall != 0:
            logging.debug("ClockSpeed.vbs raised and error from CLASS: GetWinCPUSpeed")


#glitch on try statement when Runframework not found. try isn't catching it
class MpxStart ( threading.Thread ):
    '''
    class to spawn an mpx session
    '''

    
    def run ( self ):
        print "Mpx launching now...\n"
       
        if platform.uname()[0] == 'Windows':
            try:           
                self.retVal = subprocess.call("c:\\mpx\\bin\\RunFramework.bat -script " + platform.node() + "cacheTestGen.mpx -autoexit", shell=True, stdout=subprocess.PIPE)
                #this maybe should be self.retVal
                #may implement call like this-> retVal = subprocess.call... to process mpx return code more efficiently
            except ValueError:
                print "Unable to start MPx!"
                print "Class: MpxStart, Method: run()\n"
                sys.exit(7)

        elif platform.uname()[0] == 'Linux':
            try:
                self.retVal = subprocess.call("/mpx/RunFramework -script " + platform.node() + "cacheTestGen.mpx -autoexit", shell=True, stdout=subprocess.PIPE)
            except ValueError:
                print "Unable to start MPx!"
                print "Class: MpxStart, Method: run()\n"
                sys.exit(7)

        else:
            print "ERROR: OS not recognized\n"
            print "Class: MpxStart, Method: run()\n"
            sys.exit(8)
            
        if self.retVal == 0:
            logging.info("MPx ran successfully.")
        elif self.retVal != 0:
            logging.info("MPx raised an error from CLASS: MpxStart with return code of: " + self.retVal)
        
        return self.retVal
        

class LogBot:
    'logging class for qtester and normal logging'
    def __init__(self, qTestFlag, logLevel):
        self.qTestFlag = qTestFlag
        self.logLevel = logLevel
        
    
    def info(self, message):
        if self.qTestFlag == True:
            logging.info(message)
            qTestInstance.setStatus(message)
        elif self.qTestFlag == False:
            logging.info(message)
    
    
    def debug(self, message):
        if self.qTestFlag == True:
            logging.debug(message)
            qTestInstance.setStatus(message)
        elif self.qTestFlag == False:
            logging.debug(message)

#--------------------------------#######--Main--########-------------------------------#

def main (*args):
    
    #check if script running via qTester
    #if re.search('10.10', ipImm):
    #    qTestFlag = True
    #else:
    #    qTestFlag = False
    
    #if running from qTester use qTester API
    #if qTestFlag == True:
    qTestInstance = qtesterIFT.Qtester(scriptName, ipImm, osVer)
    qTestInstance.mountShares()
    qTestInstance.setStatus("Test Started")
        #not finished here!!!!!!!!
    #    pass
    
    #activate logging
    #logBot = LogBot()    

    #run splash
    #logging.info("Running splashLogo() function")
    #splashLogo()

    #run title
    logging.info("Running appInfo() function")
    appInfo()
    
    #activate app
    logging.info("Running activateTest() function")
    activateTest()
    qTestInstance.setStatus("Test Activated.")

    #mpx exists?
    logging.info("Running mpxExists() function")
    mpxExists()
    qTestInstance.setStatus("MPx is present.")

    #get core info
    logging.info("Running getCores function")
    nCores = getCores()
    logging.info("Number of cores found: " + str(nCores))
    qTestInstance.setStatus("Number of CPU Cores detected: " + str(nCores) + "\n")

    #display system info
    logging.info("Running sysInfo() function")
    sysInfo(nCores)
    qTestInstance.setStatus("Gathered System Info")

    #create test script
    logging.info("Running createMpxCache function")
    createMpxCache(testDuration,nCores)
    qTestInstance.setStatus("Created MPx Script.")

    #call MpxStart() Class to launch mpx cpu session
    logging.info("Creating Mpx session from MpxStart() Class")
    mpxLaunch = MpxStart()
    mpxLaunch.start()
    qTestInstance.setStatus("MPx test is running.")
    
    
    #wait for Mpx session to end and cleanup
    logging.info("Waiting for MPx to finish")
    qTestInstance.setStatus("Waiting for MPx to finish.")

    #when MPx exits need to cleanup create logs report etc.
    spinning = ['|','/','-','\\'] #OTHER
    spinning2 = ['-','\\','|','/'] #OTHER
    count = -1
    while mpxLaunch.isAlive():
        count += 1
        if count > 3: #change to 9 if using the 'DEFAULT' spinning arrays
            count = 0
        print spinning[count] + "MPX test still running " + spinning2[count] + "\r",
        time.sleep(.05)

    print spinning[count] + " MPx test has finished " + spinning[count]
    logging.info("MPx test has finished")
    qTestInstance.setStatus("MPx has finished.")
    
    
    
    #evaluate test results from mpx and cache/cpu comparisons. ie expect 8 cores, actual 6 = fail
    #or mpx return failure code
    
    
    #call cleanup function
    logging.info("Running cleanup() function")
    cleanup(nCores)
    
    #cleanup qTester Instance
    #if qTestFlag == True:
    qTestInstance.setStatus("Test Complete")
        #need to put pass or fail in here
    qTestInstance.setComplete()
    qTestInstance.qtestLogs()
    qTestInstance.unmountShares()
    #    pass

    logging.info("Application ended...")

if __name__ == "__main__":
    main(testDuration,ipImm,scriptName,osVer)




#---------------------------#######-ToDo-########-----------------------------------#
#ToDo List:
#asutool related stuff
#add feature to create defect report
#add feature to pass in number of expected cores
#add feature to pass in expected cpu speed
#add feature to pass in cache mem size
#implement qtester api
#better status during mpx run



