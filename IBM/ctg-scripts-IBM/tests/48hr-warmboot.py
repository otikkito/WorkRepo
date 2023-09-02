#! /usr/bin/python

__author__="J. Marcom"
__date__ ="$Feb 8, 2010 10:48:56 AM$"

import os
import sys
import time
import filecmp
import commands
import re
import telnetlib
from subprocess import Popen,PIPE
from kickstart_script import status_write, reboot

class Setup():

    def initializeIPMI(s):
        cmd = '/etc/init.d/ipmi start'
        returncode,output = commands.getstatusoutput(cmd)
        if returncode != 0:
            status_write('\nfailed to start ipmi...\nREASON:%s' % output)
        else:
            status_write('\n'+output)
    #end

    def getStartTime(s):
        status_write('\nSTART TIME: %s' % str(time.ctime()))
        open('startTime.txt','w').write(str(time.time()))
    #end

    def calcEndTime(s):
        endTime= time.time()+172800
        status_write('\nEND TIME: %s' % time.ctime(endTime))
        open('endTime.txt','w').write(str(endTime))
    #end

#end

class LogData():

    def getSEL(s):
        info = ''
        cmd = ipmitool+' sel list'
        p = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
        error,output = p.communicate()
        p.wait()
        if p.returncode !=0: status_write('\nfailed to get SEL')
        else:
            for line in str(error+output).split():
                if 'Firmware Progress' not in line:
                    info = info+line
        status_write('*'*100)
        status_write('\n\nSEL LOG\n%s' % str(info))
        status_write('*'*100)
        s.clearLog()
    #end

    def clearLog(s):
        status_write('\nClearing SEL')
        cmd = ipmitool+' sel clear'
        p = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
        error,output = p.communicate()
        p.wait()
        if p.returncode !=0: status_write('\nfailed to clear SEL...')
    #end

    def LEDCheck(s):
        #SENSORS
        LED = {'Fault'            :0x00, \
               'Post OK'          :0x02, 'Info'             :0x03,\
               'CPU Mismatch'     :0x06, 'CPU'              :0x10,\
               'VRM'              :0x11, 'Power Supply'     :0x12,\
               'DASD'             :0x13, 'FAN'              :0x14,\
               'DIMM'             :0x15, 'NMI'              :0x19,\
               'Non Redundant'    :0x1A, 'Over Spec'        :0x1B,\
               'Over Temp'        :0x1C, 'Diagnostic Card'  :0x1D,\
               'Service Processor':0x1E, 'Any PCI'          :0x20,\
               'Activity'         :0x21, 'Non Optimal'      :0x22,\
               'CPU 1'            :0x30, 'CPU 2'            :0x31,\
               'CPU 3'            :0x32, 'CPU 4'            :0x33,\
               'CPU 5'            :0x34, 'CPU 6'            :0x35,\
               'CPU 7'            :0x36, 'CPU 8'            :0x37,\
               'VRM 1'            :0x38, 'VRM 2'            :0x39,\
               'VRM 3'            :0x3A, 'VRM 4'            :0x3B,\
               'VRM 5'            :0x3C, 'VRM 6'            :0x3D,\
               'VRM 7'            :0x3E, 'VRM 8'            :0x3F,\
               'Power Supply 1'   :0x40, 'Power Supply 2'   :0x41,\
               'Power Supply 3'   :0x42, 'Power Supply 4'   :0x43,\
               'DASD 1'           :0x44, 'DASD2'            :0x45,\
               'Fan 1'            :0x50, 'Fan 2'            :0x51,\
               'Fan 3'            :0x52, 'Fan 4'            :0x53,\
               'Fan 5'            :0x54, 'Fan 6'            :0x55,\
               'Fan 7'            :0x56, 'Fan 8'            :0x57,\
               'Fan 9'            :0x58, 'Fan 10'           :0x59,\
               'Fan 11'           :0x5A, 'Fan 12'           :0x5B,\
               'Fan 13'           :0x5C, 'DIMM 1'           :0x60,\
               'DIMM 2'           :0x61, 'DIMM 3'           :0x62,\
               'DIMM 4'           :0x63, 'DIMM 5'           :0x64,\
               'DIMM 6'           :0x65, 'DIMM 7'           :0x66,\
               'DIMM 8'           :0x67, 'DIMM 9'           :0x68,\
               'DIMM 10'          :0x69, 'DIMM 11'          :0x6A,\
               'DIMM 12'          :0x6B, 'DIMM 13'          :0x6C,\
               'DIMM 14'          :0x6D, 'DIMM 15'          :0x6E,\
               'DIMM 16'          :0x6F, 'PCI 1'            :0x70,\
               'PCI 2'            :0x71, 'PCI 3'            :0x72,\
               'PCI 4'            :0x73, 'PCI 5'            :0x74,\
               'PCI 6'            :0x75}
        
        if 'lin' not in sys.platform: tool = ipmitool+' cmd'
        else: tool = ipmitool       
        cmd = tool+' raw 0x3a 0xc0 0x00 '
        #status_write('\nSending %s' % cmd+str(value))
        for key,value in LED.iteritems():
            #returncode,output = commands.getstatusoutput(cmd+str(value))
            p = Popen(cmd+str(value),stderr=PIPE,stdout=PIPE,shell=True)
            error,output = p.communicate()
            if p.returncode !=0:
                if 'Parameter out of range' not in error+output:
                    status_write('\nfailed to retrieve '\
                    +'sensor data for %s\nREASON:%s' % (key,error+output))
            else:
                if '00' in str(error+output).split()[1].lower() or 'ret = 0' \
                in str(error+output):pass
                else:
                    status_write('LED/SENSOR '\
                    +'ERROR:%s\nRAW OUTPUT:%s\nTEST FAILED' % (key,error+output))
                    sys.exit()
    #end

    def getCEL(s):
        import telnetlib
        ip = sys.argv[1].split('-')[0]
        cel = telnetlib.Telnet(ip)
        #cel.set_debuglevel(9)
        cel.read_until('login :')
        cel.write('USERID'+'\r\n')
        cel.read_until('Password:')
        cel.write('PASSW0RD'+'\r\n')

        info = ''
        #START READ LOOP
        while True:
            cellInfo = cel.read_until('system>')
            cel.write('readlog'+'\r\n')
            if cellInfo not in info:
                info = info+cellInfo
            else: break
        cel.read_until('system>')
        cel.write('exit'+'\r\n')
        status_write('#'*100)
        status_write('\nCEL:\n%s' % str(info))
        status_write('#'*100)

    #end

    def clearCEL(s):
        ip = sys.argv[1].split('-')[0]
        cel = telnetlib.Telnet(ip)
        #cel.set_debuglevel(9)
        cel.read_until('login :')
        cel.write('USERID'+'\r\n')
        cel.read_until('Password:')
        cel.write('PASSW0RD'+'\r\n')

        cel.read_until('system>')
        status_write('\nClearing LOG\n')
        cel.write('clearlog'+'\r\n')
        cel.read_until('system>')
        cel.write('exit'+'\r\n')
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

    def getSDRData(s):
        cmdList = ['dimm','drive','cpu']
        if 'linux' in sys.platform:
            cmd = ipmitool+' sdr | grep -i -v readable | grep  -i '
        else:
            cmd = ipmitool+' sdr | find /I /V "readable"'
        for item in cmdList:
            status_write('\nGetting '+item+' status...')
            time.sleep(2)
            output = s.ipmiCmd(cmd+item)
            status_write('\nRetrieved '+item+' status...')
            file = 'sdrData'+item+'.txt'
            if os.path.isfile(file):
                dataDiff = s.dataCheck(file,output,cmd+item)
                os.rename('sdrData'+item+'.txt','previoussdrData'+item+'.txt')
            open('sdrData'+item+'.txt','w').write(str(output))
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

#end

def getTime():
    status_write('\n'+('-'*100))
    status_write('\nGetting Starting Time:\n')
    setup.getStartTime()
    status_write('\nCalculating End Time:\n')
    setup.calcEndTime()
#end

def getDMI():
    status_write('\n'+('-'*100))
    status_write('\nWriting DMI DATA...')
    logData.writeCurrentDMI()
#end


def compareLogData():
    setup.initializeIPMI()
    status_write('\n'+('='*100))
    logData.compareTime()   #CHECK RUN TIME
    logData.loopCounter()   #DISPLAY LOOP NUMBER
    logData.getBootTime()
    try:logData.getCEL()
    except Exception as e: status_write(str(e))
    logData.getSEL()
    status_write('\nGetting DMI DATA...')
    logData.writeCurrentDMI()
    status_write('\nComparing DMI...')
    logData.compareDMI()
    status_write('\nChecking SENSOR/LED status...')
    logData.LEDCheck()
    try: logData.clearCEL()
    except Exception as e: status_write(str(e))
#end



def main():
    #DEFINE CLASSES
    global apc
    global setup
    global logData
    global ipmitool

    #apc     = APC()
    setup   = Setup()
    logData = LogData()

    if 'linux' in sys.platform:
        os.chdir('/root/')
        ipmitool = 'ipmitool'
    else:
        os.chdir('c:\\')
        ipmitool = 'ipmiutil'

    if os.path.isfile('loop.txt'):
        #RUN
        compareLogData()
        status_write('\n'+('-'*100))
        status_write('\nrebooting machine...')
        logData.clearLog() #Clear SEL log
        logData.clearCEL() #Clear CEL log
        if 'linux' in sys.platform:
            rebootCmd = 'reboot'
            try:os.system('umount -a')
            except Exception as e: status_write('\nERROR unmounting:%s' % str(e))
        else: rebootCmd = 'shutdown -r -t 1'
        os.system(rebootCmd)
        
        time.sleep(30)
    else:
        #FIRST RUN
        getTime()
        getDMI()    #DMI
        logData.clearLog()
        logData.loopCounter()
        status_write('\nrebooting machine...')
        reboot()
        #time.sleep(30)

#end

if __name__ == "__main__":
    print main();
