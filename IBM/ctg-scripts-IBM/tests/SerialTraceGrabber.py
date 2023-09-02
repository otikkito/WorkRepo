#! /usr/bin/env python

__author__="J. MARCOM"
__date__ ="$Nov 5, 2009 11:35:25 AM$"

"""
THIS SCRIPT USES ASU TO DETERMINE WHETHER OR NOT THE SPECIFIED MACHINE'S
APR FUNCTIONS FUNCTION AS DESIGNED. USER MUST SPECIFY 1(ALWAYS ON) 2(ALWAYS OFF)
or 3 (RESTORE)
"""
#REMOTE
#IMPORTS
import os
import sys
import telnetlib
import time
import commands
import threading
from subprocess import Popen, PIPE
from remote_start import status_write


class Machine():

    def control(s,value):
        status_write('\npowering %s...\n' % value)
        cmd = 'ipmitool -H '+sys.argv[1].split('-')[0]+' -U USERID -P PASSW0RD'\
                +' chassis power cycle'
        retCode, output  = commands.getstatusoutput(cmd)
        status_write('\noutput: %s\n' % output)
    #end
#end

class SMBridge(threading.Thread):

    def run(s):
        status_write('\nLogging into SMBridge')
        import telnetlib
        ip = sys.argv[1].split('-')[0]
        trace = telnetlib.Telnet('localhost',623)
        #cel.set_debuglevel(9)
        trace.read_until('SMBridge>')
        trace.write('connect -ip '+ip+' -u USERID -p PASSW0RD'+'\r\n')
        trace.read_until('SMBridge>')
        status_write('\nSetting baud rate')
        trace.write('sol config -baud 115200'+'\r\n')
        trace.read_until('SMBridge>')
        status_write('\nLaunching console...')
        trace.write('console'+'\r\n')

        info = ''
        #START READ LOOP
        status_write('\nReading for the next' \
        +' %s minutes' % str(int(timeout)/60))
        traceInfo = trace.read_until('decoy',int(timeout))
        trace.write('exit'+'\r\n')
        
        s.endTest(traceInfo)
    #end

    def endTest(s,serialLog):
        asu.loadDefaults()
        writeInfo(serialLog)
    #end

    def __init__(s):
        threading.Thread.__init__(s)
#end

class ASU:

    def loadDefaults(s):
        status_write('\nLoading defaults...')
        cmd = '/mnt/data/tools/asu/./asu loaddefault UEFI'\
                +'--host %s' % sys.argv[1].split('-')[0]
        retval, output = commands.getstatusoutput(cmd)
        if retval == 0: status_write('\nloaded default values:\n%s' % output)
        else:
            status_write('\nFailed to load default settings'
                         +'..output:\n%s\n' % output)
    #end

    def createBatch(s):
        open('sol.txt','w')\
        .write('set uEFI.SerialCOMPort1 Enable\n'\
            +'set uEFI.SerialCOMPort2 Enable\n'\
            +'set uEFI.RemoteConsoleRedirection Disable\n'\
            +'set uEFI.SerialPortSharing Enable\n'\
            +'set uEFI.SerialPortAccessMode Dedicated\n'\
            +'set uEFI.SPRedirection Disable\n'
            +'set uEFI.Com1BaudRate 115200\n'\
            +'set uEFI.Com1DataBits 8\n'\
            +'set uEFI.Com1Parity None\n'\
            +'set uEFI.Com1StopBits 1\n'\
            +'set uEFI.Com1TextEmul ANSI\n'\
            +'set uEFI.Com1ActiveAfterBoot Enable\n'\
            +'set uEFI.Com1FlowControl Hardware\n')
    #end
    
    def command(s):
        return '/mnt/data/tools/asu/./asu batch sol.txt --host %s'\
            % (sys.argv[1].split('-')[0])
    #end

    def setSOLSettings(s,cmd):
        retCode, output = commands.getstatusoutput(cmd)
        if retCode == 0: 
            status_write('\nSetup SOL settings...output:\n%s\n' % output)
        else: 
            status_write('\nfailed to change sol settings. '\
            +'\nOutput: %s\nhope that sol was already enabled :)'% output)
    #end


def writeInfo(logData):
    status_write('#'*100)
    status_write('\nTRACE INFO:\n%s\n' % logData)
    status_write('#'*100)
    if 'uefi' not in logData.lower():
        status_write('\nfailed to grab trace output\nTEST FAILED')
    else: status_write('\nTEST PASSED')
#end

def getTimeout():
    global timeout
    var = sys.argv[3].split('@')[0]
    try:
        int(var)
        timeout = var
    except Exception as e:
        status_write('\nGoing with default timeout 480 seconds')
        timeout = 480
#end

def main():
    global asu
    global writeInfo
    
    asu = ASU()                           #define classes
    log = SMBridge()
    apr = Machine()

    getTimeout()
    asu.createBatch()
    asu.setSOLSettings(asu.command())   #set values
    apr.control('off')
    status_write('\nSleeping for 30 seconds...')
    time.sleep(30)
    try:log.start()
    except Exception as e: status_write('\nException:%s\nTEST FAILED' % str(e))
    apr.control('on')
#end

if __name__ == "__main__":
    main();
