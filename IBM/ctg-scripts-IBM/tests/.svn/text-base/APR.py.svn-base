#! /usr/bin/env python

__author__="J. MARCOM"
__date__ ="$Nov 5, 2009 11:35:25 AM$"

"""
THIS SCRIPT USES ASU TO DETERMINE WHETHER OR NOT THE SPECIFIED MACHINE'S
APR FUNCTIONS FUNCTION AS DESIGNED. USER MUST SPECIFY 1(ALWAYS ON) 2(ALWAYS OFF)
or 3 (RESTORE)
"""
#REMOTE
#SSH
#IMPORTS
import os
import re
import sys
import telnetlib
import time
import commands
import paramiko
from paramiko import AutoAddPolicy
import socket

from subprocess import Popen, PIPE
from remote_start import status_write


class APR():
    def getPowerState(s):
        status_write('\ngetting current power state...\n')
        cmd = 'ipmitool -H '+sys.argv[1].split('-')[0]+' -U USERID -P PASSW0RD'\
                +' chassis status | grep System'
        retCode, output  = commands.getstatusoutput(cmd)
        status_write('\nPower state: %s\n' % output)
        return output
    #end

    def getMachineState(s):
        cmd = 'ipmitool -H '+sys.argv[1].split('-')[0]+' -U USERID -P PASSW0RD'\
                +' raw 0x3a 0xc3 0x00 0x00'
        retCode, output = commands.getstatusoutput(cmd)
        status_write('\nMachineState: %s\n' % output)
    #end

    def detPassOrFail(s,power):
        if 'on' in power and sys.argv[3] == '1':
            status_write('\nMachine has powered itself on\n') 
            return 'pass'
        elif 'off' in power and sys.argv[3] == '2':
            status_write('\nMachine is still in off state\n') 
            return 'pass'
        elif 'on' in power and sys.argv[3] == '3': return 'pass'
        else: return 'failed'
    #end

#end

class APC():
    def getApcInfo(s):
        """
        Runs the cmd in the subprocess line to grab needed APC link data for
        connected machine. The output is thrown to variable mysql_info.
        The IP of the server to be cycled as well as its connected port are
        returned.
        """
        imm = sys.argv[1].split('-')[0]
        cmd = 'mysql -h 10.10.201.110 -u root -E automated -e '
        args = '"SELECT * FROM info WHERE ip = '+"'"+imm+"'"+' LIMIT 1"'

        p = Popen(cmd+args, stdout=PIPE, stderr=PIPE, shell=True)
        p.wait()
        mysql_info = p.stdout.read()
        if mysql_info =='':
            status_write('\nFailed to grab mysql info..\
                            \ncmd sent was %s%s\nTEST FAILED' % (cmd ,args))
        else:
            ip = str(re.findall('\S*apc_ip.*', \
                                    str(mysql_info))).split()[1][:-2]
            port = str(re.findall('\S*apc_port.*', \
                                    str(mysql_info))).split()[1][:-2]
            if ip == '' or port == '': status_write('\nfailed to grab apc info'\
                                    +' please be sure that the machine is in '\
                                    +'qtester database\nTEST FAILED')
            status_write('\nFound connected APC...\nIP for APC %s\
                            \nPort number for machine: %s' % (ip, port))
        return ip, port

    #end

    def login(s,ip):
        """
        Logs into the connected APC strip determined by get_apc_info function
        with the -c option. Waits for APC> prompt before continuing
        """
        global apc
        status_write('\nLogging into APC...\n')
        apc = telnetlib.Telnet(ip)
        output = apc.set_debuglevel(9)
        apc.read_until("User Name")
        apc.write("apc"+"\r\n")
        apc.read_until("Password")
       	apc.write("apc -c"+"\r\n")
        time.sleep(5)
    #end

    def cntrl(s,port, cmd):
        status_write('\nKilling power to machine...')
        time.sleep(5)
        apc.write(cmd+" "+port+"\r\n")
    #end

#end

class ASU:

    def loadDefaults(s):
        cmd = '/mnt/data/tools/asu/./asu loaddefault '\
                +'IMM.PowerRestorePolicy --host %s'\
                % sys.argv[1].split('-')[0]
        retval, output = commands.getstatusoutput(cmd)
        if retval == 0: status_write('\nloaded default value:\n%s' % output)
        else:
            status_write('\nFailed to load default setting'
                         +'..output:\n%s\n' % output)
    def command(s):
        return '/mnt/data/tools/asu/./asu set IMM.PowerRestorePolicy "%s" --host %s'\
            % (s.value,sys.argv[1].split('-')[0])
    #end

    def setPowerRestoreValue(s,cmd):
        retCode, output = commands.getstatusoutput(cmd)
        if retCode == 0: 
            status_write('\nSet power restore setting...output:\n%s\n' % output)
        else: 
            status_write('failed to change asu value. '\
                          +'Output: %s\nTEST FAILED' % output)
            sys.exit()
    #end

    def __init__(s,value):
        s.value=value
    #end

class SSH():
    def sendShutdownCmd(s):
        ssh.exec_command(s.detShutdownCmd())
    #end

    def detShutdownCmd(s):
        if 'win' in sys.argv[2]: return 'shutdown /s /t 1'
        else: return 'shutdown -h now'
    #end

    def detUserNamePassword(s):
        if 'win' in sys.argv[2]: return 'Administrator', 'Passw0rd'
        else: return 'root', 'passw0rd'
    #end

    def remoteConnect(s,userName,Password,ip):
        global ssh
        x = 0
        status_write('Logging in as user: %s, password: %s at %s\n' \
                    % (userName,Password,ip))
        ssh=paramiko.SSHClient()
        ssh.set_missing_host_key_policy(AutoAddPolicy())
        while x < 4:
            try: 
                ssh.connect(ip, username=userName,password=Password)
                break
            except (paramiko.SSHException,socket.error) as e:
                status_write('\nfailed to ssh into remote server...caught'\
                        +' Exception: %s, trying again' % str(e))
                x+=1
                time.sleep(60)
        if x >= 4: status_write('\nfailed to ssh into server...\nTEST FAILED')
    #end


#end

class Test:

    def check2ndStatus(s,state):
        if 'failed' in state: status_write('\nTEST PASSED')
        else: status_write('\nAPR restore from power off '\
        +'state failed\nTEST FAILED')
    #end

    def checkStatus(s):
        status_write('\nChecking status....\n')
        if 'failed' in s.stat: status_write('\nTEST FAILED')
        elif s.test == 'always on' or s.test == 'always off':
            status_write('\nTEST PASSED')
            sys.exit()
        else:
            status_write('Restore from power on state passed\n'\
            +'running Restore test again. This time however,\n'
            +'test will start with machine in shutdown state\n')
    #end

    def __init__(s, testStatus,test):
        s.test = test
        s.stat = testStatus
    #end


def main():
    sys.argv[3], sshIP = sys.argv[3].split('@')[0], \
    sys.argv[3].split('@')[1].strip('sshIP=')

    status_write('\nOS_IP = %s\n'% sshIP)
    test_type = {'1': 'always on',
                 '2': 'always off',
                 '3': 'restore'}
    if int(sys.argv[3]) > 3  or int(sys.argv[3]) < 0:
        status_write('\nArgument %s is not a supported selection' % sys.argv[3]\
                    +'\nTEST FAILED')
    test = test_type.get(sys.argv[3])
    status_write('\nUser selected test: [%s]' % test)


    asu = ASU(test)                           #define classes
    apc = APC()
    apr = APR()
    
    """RUN FIRST CYCLE"""
    status_write('\nRunning %s test...\nTEST STARTED' % test)
    apr.getPowerState()                       #get machine state(powered on/of
    apr.getMachineState()
    asu.setPowerRestoreValue(asu.command())   #set value
    ipAddress, portNum = apc.getApcInfo()     #retrieve ip and port number of APC
    apc.login(ipAddress)                      #log into apc device
    apc.cntrl(portNum, cmd='reboot')          #remove and restore power to port
    status_write('\nSleeping for 10 minutes')
    time.sleep(10*60)
    apr.getMachineState()
    power = apr.getPowerState()               #get machine state again
    testStatus = apr.detPassOrFail(power)
    check = Test(testStatus, test)
    if test == '1' or test == '2': asu.loadDefaults()
    check.checkStatus()

    """RUN SECOND CYCLE NOTE: TESTING RESTORE FROM OFF POSITION"""
    transmit = SSH()
    name, password = transmit.detUserNamePassword()
    status_write('\nWaiting for os to try and establish ssh session...\n')
    transmit.remoteConnect(name, password,sshIP)
    transmit.sendShutdownCmd()
    status_write('\nWaiting for machine to shutdown...\n')
    time.sleep(60)
    if 'off' in apr.getPowerState(): 
        status_write('\nShutdown was successful..moving on')
    else: 
        status_write('\nFailed to shut the machine down\nTEST FAILED')
        sys.exit()
    apc.login(ipAddress)
    apc.cntrl(portNum, cmd='reboot')
    status_write('\nsleeping for 10 minutes....\n')
    time.sleep(10*60)
    power = apr.getPowerState()
    state = apr.detPassOrFail(power)
    asu.loadDefaults()
    check.check2ndStatus(state)               #check status on second test

#end
if __name__ == "__main__":
    main();
