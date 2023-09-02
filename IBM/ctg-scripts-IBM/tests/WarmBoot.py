#! /usr/bin/python

__author__     = "J. Marcom"
__date__       = "$Feb 8, 2010 10:48:56 AM$"
__version__    = "$Revision: 595 $"
__ID__         = "$Id: WarmBoot.py 595 2011-04-04 18:04:14Z svn $"
__maintainer__ = "K Joseph"

#PREREQ=testobject.py
import commands
import filecmp
import os
import sys
import telnetlib
import re
import time
import platform
import shutil
import socket
from subprocess import PIPE,Popen,call

from kickstart_script import reboot,status_write

class Setup():

    def getStartTime(s):
        status_write('\nSTART TIME: %s' % str(time.ctime()))
        open('startTime.txt','w').write(str(time.time()))
    #end

    def calcEndTime(s,duration):
        endTime= time.time()+((duration)*60*60)
        status_write('\nEND TIME: %s' % time.ctime(endTime))
        open('endTime.txt','w').write(str(endTime))
    #end

#end

class LogData():

    def checkUsbOverLan(s):
        usbOverLanIP = check4Multinode()

        if 'linux' in sys.platform:
            isLinux = True
        else:
            isLinux = False

        if len(usbOverLanIP) == 2:
            #then we are a multinode
            if isLinux:
                #run linux commands
                status_write("\n Pinging %s and %s USB over Lan for 2 node..." %(usbOverLanIP[0],usbOverLanIP[1]))
                rc1 = call(["ping","-c 1",usbOverLanIP[0]])
                rc2 = call(["ping","-c 1",usbOverLanIP[1]])
                if rc1 or rc2 :
                    #error
                    status_write("Failed \n")
                    if rc1 : status_write("The primary node IMM usb interface is not pingable\n")
                    if rc2 : status_write("The secondary node IMM usb interface is not pingable\n")
                    status_write("\nTEST FAILED")
                else :
                    status_write("Done\n")
            else:
                #run windows commands
                status_write("\n Pinging %s and %s USB over Lan for 2 node..." %(usbOverLanIP[0],usbOverLanIP[1]))
                rc1 = call(["ping","-n","1",usbOverLanIP[0]])
                rc2 = call(["ping","-n","1",usbOverLanIP[1]])
                if rc1 or rc2 :
                    #error
                    status_write("Failed \n")
                    if rc1 : status_write("The primary node IMM usb interface is not pingable\n")
                    if rc2 : status_write("The secondary node IMM usb interface is not pingable\n")
                    status_write("\nTEST FAILED")
                else :
                    status_write("Done\n")
        else:
            #singal node
            if isLinux:
                status_write("\n Pinging %s USB over Lan for single node..." %(usbOverLanIP[0]))
                rc1 = call(["ping","-c 1",usbOverLanIP[0]])
                if rc1 :
                    status_write("Failed \n")
                    status_write("The IMM usb interface is not pingable\n")
                    status_write("\nTEST FAILED")
                else :
                    status_write("Done\n")
            else:
                #windows
                status_write("\n Pinging %s USB over Lan for single node..." %(usbOverLanIP[0]))
                rc1 = call(["ping","-n","1",usbOverLanIP[0]])
                if rc1 :
                    status_write("Failed \n")
                    status_write("The IMM usb interface is not pingable\n")
                    status_write("\nTEST FAILED")
                else :
                    status_write("Done\n")
    #end

    def ipmiCmd(s,cmd):
        x =3
        while x > 0:
            ipmiCommand = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
            cmdOut, cmdError = ipmiCommand.communicate()
            ipmiCommand.wait()
            cmdReturn = ipmiCommand.returncode
            if cmdReturn == 0 and 'Not Readable' not in cmdOut and cmdOut!='':
                return cmdOut
            else:
                time.sleep(10)
                status_write('IPMI command failed, will '\
                +'retry %s more times. ' % str(x)\
                +'\nOutput: %s' % cmdError\
                +'Return Code Value:%s' % str(cmdReturn))
                try:os.system('/etc/init.d/ipmi restart')
                except Exception as e: status_write(str(e))
            x-=1
        status_write('Failed to get ipmi Data 3 times. \nTEST FAILED')
    #end

    def dataCheck(s,sdrFile,ipmiOutput,cmd):
        x = 3
        while x > 0:
            if open(sdrFile).read() != ipmiOutput:
                status_write('\nWarning!: IPMI Data change '\
                +'detected from previous boot. '\
                +'Trying again to see if the data matches: '\
                +'IPMI output this loop:%s' % str(ipmiOutput))
                x -=1
                s.ipmiCmd(cmd)
            else: return 'success'
        if x <= 0: status_write('\nIPMI data obviously changed '\
        +'from one boot to the next...Error')

    #end

    
    def loopCounter(s):
        if os.path.isfile('loop.txt'):
            loop = int(open('loop.txt').read()) + 1
            status_write('\nLoop Count: %s' % str(loop))
            open('loop.txt','w').write(str(loop))
        else:
            open('loop.txt','w').write(str(0))
    #end

    def writeCurrentDMI(s):
        if os.path.isfile('currentDMI.txt'):
            try:os.remove('previousDMI.txt')
            except Exception as e: print e
            os.rename('currentDMI.txt','previousDMI.txt')
        if 'linux' in sys.platform:
            cmd = 'dmidecode | grep -v -i table| '\
            +'grep -v -i wake-up'
        else:
            cmd = 'dmidecode.exe | find /V /I "table" | '\
            +'find /V /I "wake-up"'
        x=0
        while x < 5:
            dmiInfo = os.popen(cmd).read()
            if 'No SMBIOS nor DMI entry point' in dmiInfo:
                status_write('\nproblem occured...')
                x+=1
                time.sleep(5)
            else: break
        if x >= 5:
            status_write('\nFailed to retrieve dmi info\nTEST FAILED')
            sys.exit()
        open('currentDMI.txt','w').write(str(dmiInfo))
    #end

    def compareTime(s):
        currentTime = time.time()
        currentTime = str(currentTime).split('.')[0]
        endTime = open('endTime.txt').read().split('.')[0]
        status_write('\nCurrent Time:%s' % str(time.ctime()))
        if int(currentTime) < int(endTime): pass
        else:
            status_write('\nwarmboot Completed...\nTEST PASSED')
    #end

    def getBootTime(s):
        timeFile = 'previousBootTime.txt'
        if os.path.isfile(timeFile):
            previousTime = open(timeFile).read().split('.')[0]
            bootTime = (int(str(time.time()).split('.')[0]) \
            - int(previousTime)) / 60
            status_write('\nTime between boots: %s minutes' % str(bootTime))
            if bootTime >= 30:
                status_write('\nTime between boots '\
                +'exceeded 30 minutes\nTEST FAILED')
            else:
                newTime = time.time()
                open(timeFile,'w').write(str(newTime))
        else:open(timeFile,'w').write(str(time.time()))
    #end

    def compareSDR(s):
        cmdList = ['dimm','drive','cpu']
        for item in cmdList:
            file1,file2 = 'previoussdrData'+item+'.txt','sdrData'+item+'.txt'
            if filecmp.cmp(file1,file2):
                pass
            else:
                diff = os.popen('diff '+file1+' '+file2).read()
                status_write('SDR DATA CHANGE:\n%s\nTEST FAILED' % diff)
    #end

    def compareDMI(s):
        if filecmp.cmp('previousDMI.txt','currentDMI.txt'): pass
        else:
            diff = os.popen('diff previousDMI.txt currentDMI.txt').read()
            status_write('\nfailed with DMI DATA CHANGE:'\
            +'\n%s\nTEST FAILED' % str(diff))
            sys.exit()
    #end

    
    def checkImmAcess(s):
        """Checks to see if the port of a givin ip address is open
        param: immip -> Imm ip address  to be checked
        """
        localImmIp="169.254.95.118"
        status_write("\nChecking web and telnet access to Imm...")
        http_local   = wbto.checkPort(localImmIp,"80")
        telnet_local = wbto.checkPort(localImmIp,"23")
        http_remote   = wbto.checkPort(wbto.imm_ip,"80")
        telnet_remote = wbto.checkPort(wbto.imm_ip,"23")
        if http_local and telnet_local and http_remote and telnet_remote:
            status_write("Done\n")
        else:
           if not http_local   : status_write("\nError--Unable to access HTTP via local IMM address\n")
           if not telnet_local : status_write("\nError--Unable to access Telnet via local IMM address\n")
           if not http_remote  : status_write("\nError--Unable to access HTTP via remote IMM address\n")
           if not telnet_remote: status_write("\nError--Unable to access Telnet via remote IMM address\n")
           status_write("\n TEST FAILED")
#end

def getTime(duration):
    status_write('\n'+('-'*100))
    status_write('\nGetting Starting Time:\n')
    setup.getStartTime()
    status_write('\nCalculating End Time:\n')
    setup.calcEndTime(duration)
#end

def getDMI():
    status_write('\n'+('-'*100))
    status_write('\nWriting DMI DATA...')
    logData.writeCurrentDMI()
#end


def compareLogData():
    status_write('\n'+('='*100))
    logData.getBootTime()
    logData.compareTime()   #CHECK RUN TIME
    logData.loopCounter()   #DISPLAY LOOP NUMBER
    wbto.checkABR()
    wbto.checkCEL(wbto.getCEL())
    wbto.checkSEL(wbto.getSEL())
    status_write('\nGetting DMI DATA...')
    logData.writeCurrentDMI()
    status_write('\nComparing DMI...')
    logData.compareDMI()
    wbto.checkLED()
    status_write('\nChecking IMM usb interfaces \n')
    """will not check usb over lan if its windows 2003
    usb over lan not enable with current os install"""
    if  not wbto.isWindows2003 : logData.checkUsbOverLan()
    #check if Imm ports are open
    if  not wbto.isWindows2003 : logData.checkImmAcess()
#end

def check4Multinode():
        if 'lin' in sys.platform:
            cmd = 'dmidecode'
        else: cmd = 'dmidecode | find /I "cpu"'
        if len(re.findall('\S*CPU.*',os.popen(cmd).read()))-1 > 4:
            status_write('\nDetected Multinode...')
            return ['169.254.95.118','169.254.96.118']
        else: return ['169.254.95.118']
#end

#copies over ipmitools for Windows 2003

def enableUSBOverLan():
    status_write("\nEnableing usb over lan...")
    cmd1 = "wget http://10.10.201.110/cdc_interface.sh"
    rc1 = wbto.runCMD(cmd1, rcOnly=True)
    cmd2 = "sh cdc_interface.sh"
    rc2 = wbto.runCMD(cmd2,rcOnly=True)
    if (rc1 != 0) or (rc2 != 0):
        status_write("\n Unable to set up USB over LAN\n TEST FAILED")
    else:
        status_write("Done")

def grabDeps():
    #copy over dependencies quick fix till implemented in kickstart
    if "lin" in sys.platform:
        root = '/root/'
        testDir = '/mnt/status/tests/'
    else:
        root = 'c:\\'
        testDir = 's:\\tests\\'
    script = 'testobject.py'
    status_write("\nCopying over testobject.py\n")
    shutil.copy(testDir+script, root)
    if os.path.isfile('testobject.py') : status_write("Its there\n")
    
#end

def main():
    #global variables
    global apc
    global setup
    global logData
    global wbto
       
    setup   = Setup()
    logData = LogData()
    grabDeps() #Hack to copy over Dependicies before import testobject
    from testobject import TestObject
    #create warmboot test object and pass imm ip address
    wbto = TestObject(sys.argv[1].split('-')[0])
    #print debug info
    wbto.dumpDebugInfo()
    
    duration = int(sys.argv[3].split('=')[1])
        
    if wbto.isLinux: enableUSBOverLan()
      
    if os.path.isfile('loop.txt'):
        #RUN
        compareLogData()
        status_write('\n'+('-'*100))
        status_write('\nrebooting machine...')
        time.sleep(30)
        wbto.clearSEL() #Clear SEL log
        wbto.clearCEL() #Clear CEL log
        reboot()
    else:
        #FIRST RUN
        #copy over ipmitools and dlls if windows 2003
        getTime(duration)
        getDMI()    #DMI
        wbto.clearSEL() #Clear SEL log
        wbto.clearCEL() #Clear CEL log
        logData.loopCounter()
        status_write('\nrebooting machine...')
        reboot()
        

#end

if __name__ == "__main__":
    main();
