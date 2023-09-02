#! /usr/bin/python

# To change this template, choose Tools | Templates
# and open the template in the editor.

__author__="Ken Born"
__date__ ="$Jun 11, 2003 7:38:34 PM$"

import os
import sys
import shutil
import platform
import commands
import time
from subprocess import PIPE,Popen
from kickstart_script import status_write
global wrking_dir
passed = 'TEST PASSED'
failed = 'TEST FAILED'



class Asu_run():

    def asuRunner(s, cmd):
        status_write('\nrunning command\n%s' %cmd)

        p = Popen(cmd,stdin=PIPE,stdout=PIPE,stderr=PIPE,shell=True)

        error = p.stderr.read()
        output = p.stdout.read()
        p.wait()   
        if error != '':
            status_write('\ncommand failed\n%s' %error)
        else: status_write('\nSUCCESS!!!\n')
    #end

    def setBackRsa(s, cmd):

        status_write("\nRunning setback RSA\n")
        #rsa host ip address
        rsa_hostip = (' set RSA_HostIPAddress1 %s' %rsaIp)
        #rsa default gateway
        rsa_gatewy = (' set RSA_GatewayIPAddress1 10.10.1.1')
        #rsa host ip subnetmask
        rsa_hostsb = (' set RSA_HostIPSubnet1 255.255.0.0')

        s.asuRunner(cmd+'resetrsa')
        time.sleep(30)
        s.asuRunner(cmd+rsa_hostip)
        s.asuRunner(cmd+rsa_gatewy)
        s.asuRunner(cmd+rsa_hostsb)
        s.asuRunner(cmd+' rebootrsa')
    #end

    def setBackBmc(s, cmd):

        status_write('\nRunning setback BMC\n')
        #bmc network ip source
        bmc_netipsrc = ('set BMC_NetworkIPAddrSource "Static Address"')
        #bmc network ip
        bmc_netip = ('set BMC_NetworkIPAddress %s' %bmcIp)
        #bmc network ip subnetmask
        bmc_ipsubnet = ('set BMC_NetworkIPSubnetMask 255.255.0.0')
        #bmc default gateway
        bmc_ipdefgtwy = ('set BMC_NetworkIPDefaultGateway 10.10.1.1')

        s.asuRunner(cmd+bmc_netipsrc)
        s.asuRunner(cmd+bmc_netip)
        s.asuRunner(cmd+bmc_ipsubnet)
        s.asuRunner(cmd+bmc_ipdefgtwy)
        s.asuRunner(cmd+' rebootbmc')
    #end

class asuTest():

    def cmdRunner(s, cmd):
        global cmdOut
        global cmdError
        global cmdOutput
        cmdOut = ''
        returnCmd = ''
        status_write('\n\nrunning command\n%s\n' %cmd)

        p = Popen(cmd,stdout=PIPE,stderr=PIPE,shell=True)
        cmdOutput, cmdError = p.communicate()
        returnCmd = p.returncode
        p.wait()
        if returnCmd == 0:
            cmdOut = 'Pass'
        else:
            cmdOut = 'Fail'
    #end

    def rebootrsa(s, cmd):
        s.cmdRunner(cmd+' rebootrsa')
        if cmdOut == 'Pass':
            status_write('SUCCESS!!!')
            logger('\n\nASU REBOOT RSA\n'+cmdOutput)
        else:
            logger('\n\nASU REBOOT RSA\n'+cmdOutput)
            status_write('\n%s rebootrsa was a failure')
    #end

    def resetrsa(s, cmd):
        s.cmdRunner(cmd+' resetrsa')
        if cmdOut == 'Pass':
            status_write('SUCCESS!!!')
            logger('\n\nASU RESET RSA\n'+cmdOutput)
            runner.setBackRsa(cmd)
        else:
            logger('\n\nASU RESET RSA\n'+cmdOutput)
            runner.setBackRsa(cmd)
            status_write('\n%s rebootrsa was a failure')
    #end

    def rebootbmc(s, cmd):
        s.cmdRunner(cmd+' rebootbmc')
        if cmdOut == 'Pass':
            status_write('SUCCESS!!!')
            logger('\n\nASU REBOOT BMC\n'+cmdOutput)
        else:
            logger('\n\nASU REBOOT BMC\n'+cmdOutput)
            status_write('\n%s rebootbmc was a failure')
    #end

    def asuManualSet(s, cmd):
        os.chdir('/root/linux/asu/68g/')
        optionalCmd = ' batch Example_BatchSet.txt'
        s.cmdRunner(cmd+' batch Example_BatchShow.txt')
        if cmdOut == 'Pass':
            status_write('SUCCESS!!!')
            logger('\n\nASU MANUAL SET\n'+cmdOutput)
        else:
            logger('\n\nASU MANUAL SET\n'+cmdOutput)
            status_write('\n%s asuManualSet was a failure')
    #end

    def asuManualShow(s, cmd):
        os.chdir('/root/linux/asu/68g/')
        optionalCmd = ' batch Example_BatchShow.txt'
        s.cmdRunner(cmd+' batch Example_BatchShow.txt')
        if cmdOut == 'Pass':
            status_write('SUCCESS!!!')
            logger('\n\nASU MANUAL SHOW\n'+cmdOutput)
        else:
            logger('\n\nASU MANUAL SHOW\n'+cmdOutput)
            status_write('\n%s asu Manual Show was a failure')
    #end


    def asuAutoSP(s, cmd):
        cmdAuto = 'asutestsp'
        runner.setBackRsa(cmd)
        s.cmdRunner(cmdAuto)
        if cmdOut == 'Pass':
            status_write(str(open('asutestsp.out').read()))
            logger('\n\nASU TEST SP AUTOMATED\n'+cmdOutput)
            runner.setBackRsa(cmd)
        else:
            status_write(str(open('asutestsp.out').read()))
            logger('\n\nASU TEST SP AUTOMATED\n'+cmdOutput)
            status_write('\n%s asu automated SP was a failure')
            runner.setBackRsa(cmd)

    #end


    def asuAutoBMC(s, cmd):
        cmdAuto = 'asutestbmc'
        s.cmdRunner(cmdAuto)
        if cmdOut == 'Pass':
            status_write(str(open('asutestbmc.out').read()))
            logger('\n\nASU TEST BMC AUTOMATED\n'+cmdOutput)
            runner.setBackBmc(cmd)
        else:
            status_write(str(open('asutestbmc.out').read()))
            logger('\n\nASU TEST BMC AUTOMATED\n'+cmdOutput)
            runner.setBackBmc(cmd)
            status_write('\nautomated BMC was a failure')
    #end

#end


def logger(logInfo):

    global logFile
    logFile = open('logFile.log', 'a')
    logFile.write(logInfo)
    logFile.close()

#end

def main():
    global sysArch
    global sysType
    global rsaIp
    global bmcIp
    global runner
    global asurun
    runner = Asu_run()
    asurun = asuTest()
    commandList = []

    rsa = sys.argv[3].split('@')
    if 'rsaip' in rsa[0]:
        rsaIp=rsa[0].split('=')[1]
    else:
        rsaIp=rsa[1].split('=')[1]

    bmc = sys.argv[3].split('@')
    if 'bmcip' in bmc[0]:
        bmcIp=bmc[0].split('=')[1]
    else:
        bmcIp=bmc[1].split('=')[1]

    if 'linux' in sys.platform:
        sysType = 'Linux'
    else: sysType = 'Win'
    if '32' in platform.architecture()[0]:
       sysArch = 'i686'
    else:
        sysArch = 'x86-64'

    if sysType == 'Linux':
        if sysArch == 'i686':
            cmd = 'asu '
        else: cmd = 'asu64 '
    else:
        if sysArch == 'i686':
            cmd = 'asu.exe'
        else: cmd = 'asu64.exe'

    runner.setBackRsa(cmd)
    ##run asu actual tc's
    asurun.asuManualSet(cmd)
    asurun.asuManualShow(cmd)
    asurun.rebootrsa(cmd)
    asurun.rebootbmc(cmd)
    asurun.resetrsa(cmd)
    asurun.asuAutoBMC(cmd)
    asurun.asuAutoSP(cmd)

    status_write(str(open('logFile.log').read()).lower())
    status_write('TEST PASSED')



if __name__ == "__main__":
    main();