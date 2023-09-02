#! /usr/bin/python

# To change this template, choose Tools | Templates
# and open the template in the editor.
import thread
import stat
import os.path
from os.path import isfile
import os
import sys
import shutil
import commands
import urllib
import time
import re
import tarfile
import platform
import telnetlib
import threading
from subprocess import Popen,PIPE
from kickstart_script import status_write,reboot,mount_code_dir
#TEST PASSED
#TEST FAILED
# This is a misc comment

class Misc():

    def grabUxlite(s,uxliteversion):
        global uxcopy
        global uxliteFile
        tmpvar = s.mountWikiTools()
        status_write('\nDone mounting the wiki..')
        if osType == 'lin':
            uxlitePath = '/mnt/wikiTools/uxsp'
            var = os.popen('cat /etc/issue').read()
            rhel5 = 'tikanga'
            rhel6 = 'santiago'
            sles11 = 'server 11'
            sles10 = 'server 10'
            vmware = 'esx'
            for lintype in [rhel5,rhel6,sles11,sles10,vmware]:
                status_write('\nComparing %s with %s' %(lintype.lower(),var.lower()))
                if lintype.lower() in var.lower():
                    if lintype == 'tikanga':
                        uxcopy = 'rhel5'
                    if lintype == 'santiago':
                        uxcopy = 'rhel6'
                    if lintype == 'server 10':
                        uxcopy = 'sles10'
                    if lintype == 'server 11':
                        uxcopy = 'sles11'
                    if lintype == 'esx':
                        uxcopy = 'rhel5'
        else:
            uxlitePath = 'f:\\uxsp'
            uxcopy = 'exe'

        for item in os.listdir(uxlitePath):
            status_write('\nUxlitepath==:   _ %s' %item)
            if uxliteversion in item:
                status_write('\nFound uxliteversion!!!')
                upath = os.listdir(uxlitePath+sysPath+item+sysPath)
                for item2 in upath:
                    status_write('\nLooking in:   _ %s' %upath)
                    if uxcopy in item2:
                        status_write("\n Looking for %s   -" %uxcopy)
                        uxliteFile = item2
                        try:
                            status_write('\nAttempting copy of: %s      _:to       _:%s' %(uxlitePath+sysPath+item+sysPath+item2,codeDir))
                            shutil.copy(uxlitePath+sysPath+item+sysPath+item2, codeDir)
                            status_write('\nreturning pass from grabuxlite')
                            return 'pass'
                        except Exception as e:
                            status_write("\nFailed to copy %s" %uxlitePath+sysPath+item+item2)
                            return 'fail'
                    else:
                        status_write('\nDid not find uxcopy:    _:%s' %uxcopy)
    #end

    def timeSync(s):
        status_write('\nRunning TimeSync....')

        ##Check OS type and then sync to local NTP server
        if 'lin' in sys.platform:
            cmd = 'ntpdate 10.10.1.1'
            returnCode,output = commands.getstatusoutput(cmd)
            outReader = str(returnCode)+'\n'+str(output)
            checkstring = 'The ntpdate program is deprecated and should not be used any more.'
            if str(checkstring).lower() in outReader.lower():
                status_write('\nLooks like we might running on SLES, running non-deprecated option:')
                cmd2 = 'sntp -P no -r 10.10.1.1'
                returnCode2,output2 = commands.getstatusoutput(cmd2)
                outReader2 = str(returnCode2)+'\n'+str(output2)
                if returnCode2 != 0:
                    status_write('\nThere was an issue syncing time:\n%s' %str(outReader2))
                else:
                    status_write('\nSyncing of time was a success:\n%s' %str(outReader2))
            else:
                if returnCode != 0:
                    status_write('\nThere was an issue syncing time:\n%s' %str(outReader))
                else:
                    status_write('\nSyncing of time was a success:\n%s' %str(outReader))
        else:
            #add windows code for time sync
            pass
    #end


    def dirCreator(s, dirToCreate):
        if os.path.isdir(dirToCreate):
            #status_write('\n%s exists.\n' %dirToCreate)
            return 'exist'
        else:
            try:
                os.mkdir(dirToCreate)
                #status_write('\nCreated %s' %dirToCreate)
                return 'pass'
            except Exception as e:
                #status_write('creation of failData bombed..:\n%s' %e)
                return 'fail\n%s' %e
    #end

    def notifierCopy(s,ffdctocopy):
        if os.path.isdir(ffdctocopy):
            try:
                status_write('\nAttempting copy of %s to %s' %(ffdctocopy, failData+flashDir.replace('c:\\', '')))
                shutil.copytree(str(ffdctocopy), str(failData+flashDir).replace('c:\\', ''))
                #status_write('\nPlease see the following for  Flash / Script DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+sys.argv[1].replace('.', '-')+'_'+sys.argv[2])))
                status_write('\nPlease see the following for  Flash / Script DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
                return 'pass'
            except Exception as e:
                    status_write('\nCopy of failure data did not happen, you will need to get it manually..:\n%s\n' %e)
                    return 'fail'
        if os.path.isfile(flashDir+ffdctocopy):
            try:
                status_write('\nAttempting copy of %s to %s' %(str(flashDir+ffdctocopy), str(failData+ffdctocopy)))
                shutil.copyfile(str(flashDir+ffdctocopy), str(failData+ffdctocopy))
                #status_write('\nPlease see the following for FFDC FAIL DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+sys.argv[1].replace('.', '-')+'_'+sys.argv[2])))
                status_write('\nPlease see the following for FFDC FAIL DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
                return 'pass'
            except Exception as e:
                status_write('\ncopy of %s to %s has failed\n%s' %(flashDir+ffdctocopy, failData, e))
                return 'fail'
    #end

    def getMoreOsInfo(s, package):
        status_write('\nRetrieving additional OS data...\n')
        packVar = package.split('_')
        if 'dsa' in packVar:
            codeType = 'OsData-'+packVar[4]
            osdata = flashDir+codeType
        else:
            codeType = 'OsData-'+packVar[3]
            osdata = flashDir+codeType
        status_write('\npackVar is: %s\n' %packVar)

        try:
            os.mkdir(osdata)
        except Exception as e:
            status_write('\nFailed to create:  %s\n%s' %(osdata,e))

        try:
            lcmd1 = 'cp -rvvf /var/log/IBM_Support/ %s' %osdata
            lcmd2 = 'route -n >> %s/route.log' %osdata
            lcmd3 = 'ifconfig >> %s/ifconfig.log' %osdata
            #lcmd4 = 'ping -c 3 %s > %s' %(loopDir+codeType)
            lcmd5 = 'cp -rvvf /etc/sysconfig/network-scripts/ %s' %osdata
            lcmd6 = 'arp -e >> %sarp.log' %osdata
            lping = 'ping -c 3 %s >> %s/ping.log' %(url,osdata)

            wcmd1 = 'GET WIN PATH'
            wcmd2 = 'route print >> %s\\route.log' %osdata
            wcmd3 = 'ipconfig /all >> %s\\ipconfig.log' %osdata
            wcmd6 = 'arp -a >> %s\\arp.log' %osdata
            wping = 'ping -n 3 %s >> %s/ping.log' %(url,osdata)
            cmdList = []
            if 'lin' in sys.platform:
                cmdlist = [lcmd1,lcmd2,lcmd3,lcmd5,lcmd6]
            else:
                cmdlist = [wcmd1,wcmd2,wcmd3,wcmd6]


            for cmds in cmdList:
                oscmds = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
                output, error = oscmds.communicate()
                oscmds.wait()
                outReader = str(output)+'\n'+str(error)
                status_write('\n%s\nRcode:    %s\nOutput:\n%s' %(cmds,error,output))
#                if rCode == '0':
#                    status_write('\nThe comand %s was a success:\n%s' %(cmds,output))
#                else:
#                    status_write('\nThe comand %s did not succeed!!!:\n%s' %(cmds,output))

            for url in urlList:
                if 'lin' in sys.platform:
                    cmd4 = lping
                else:
                    cmd4 = wping

                osping = Popen(cmd4,stderr=PIPE,stdout=PIPE,shell=True)
                output, error = osping.communicate()
                osping.wait()
                outReader = str(output)+'\n'+str(error)
                status_write('\n%s\nOutput:\n%s' %(cmd4,outReader))
#                if rCode2 == '0':
#                    status_write('\nThe comand %s was a success:\n%s' %(cmds,output))
#                else:
#                    status_write('\nThe comand %s did not succeed!!!:\n%s' %(cmds,output))

        except Exception as e:
            status_write('\nRetrieving additional OS data has failed:\n%s' %(e))
        #end

    def check4system(s, systocheck):
        status_write('\nRunning check4system and systocheck is:    %s' %systocheck)
        if systocheck == 'mechaking':
            rd = '0x33'
            cd = '08'
            cd2 = 'notthistime'
            cmdlist = rd
        if systocheck == 'multinode':
            rd = '0x34'
            cd = '00'
            cd2 = '8c'
            cmdlist = rd
        if systocheck == 'exa':
            #MK
            rd = '0x33'
            cd = '08'
            #MN
            rd2 = '0x34'
            cd = '00'
            cd2 = '8c'
            #cmdlist
            status_write('\nWe found EXA as state var')
            cmdlist = [rd,rd2]
            status_write('\nHere is the cmd list:    %s' %str(cmdlist))


        desg = '--------------------------------'
        status_write('\nsystocheck:  %s\ncmdlist:    \n%s' %(systocheck,str(cmdlist)))
        status_write('\n%s\nSending IPMI command to check system state based on system passed to script:\n' %(str(desg)))
        for url in urlList:
            for checker in cmdlist:

                cmd = 'ipmitool -H '+url+' -U USERID '\
                +'-P PASSW0RD -l lanplus raw 0x3a 0x90 0x01 %s 0x01' %checker
                status_write('Connecting to:%s\n'%url)
                if 'lin' in sys.platform:
                    cmd2 = 'cat /etc/issue'
                    var = os.popen(cmd2).read()
                    if 'vmware' in var.lower():
                        status_write('\nWe have vmware attempting to run ipmi command anyway\n')
                    else:
                        debug.startIPMI()

                ipmiRun = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
                output, error = ipmiRun.communicate()
                ipmiRun.wait()
                allOut = output+error
                allOut2 = allOut.split('\n')
                tmplist2 = []

                if cd in str(allOut) or cd2 in str(allOut):
                    status_write('\nWe found the %s\n%s' %(systocheck, allOut))
                else:
                    status_write('\nWe did not find the %s\n%s' %(systocheck, allOut))
        status_write('\nCheck data by url above for issues since url can be in any order\n%s' %desg)
    #end

    def cmdRunner(s, cmdToRun):

        cmdOutput = Popen(cmdToRun,stderr=PIPE,stdout=PIPE,shell=True)
        output, error = cmdOutput.communicate()
        cmdOutput.wait()
        outReader = str(output)+'\n'+str(error)
        return outReader
    #end

    def superGlobal(s):
        global dir
        global flashDir
        global locallog
        global failData
        global failDir
        global sysPath
        global codeDir
        global osType
   
        if 'lin' in sys.platform:
            dir = '/root/'
            flashDir = '/flashOutput/'
            cmd2 = 'cat /etc/issue'
            locallog = '/root/localflashlog.log'
            failData= '/mnt/LOGS/scriptLogs/%s' %sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'/'
            failDir = sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'/'
            sysPath = '/'
            codeDir = '/root/code'
            osType = 'lin'

            status_write('\nScript Vars:\n%s\n%s' %(flashDir,failData))

        else:
            dir = 'c:\\'
            flashDir = 'c:\\flashOutput\\'
            stopDir = 'f:\\%s' %sys.argv[1].replace('.', '-')+'-'+sys.argv[2]+'\\'
            locallog = 'c:\\localflashlog.log'
            failData = 's:\\logs\\flashProjectData\\scriptLogs\\%s' %sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'\\'
            failDir = sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'\\'
            sysPath = '\\'
            codeDir = 'c:\\code\\'
            osType = 'win'
            status_write('\nScript Vars:\n%s\n%s' %(flashDir,failData))
            vmvar = 'nothistime'

    #end

    def mountLogs(s):
        status_write('\nMounting Logs...\n')
        if 'linux' in sys.platform:
            if os.path.isdir('/mnt/LOGS/'): pass
            else: os.mkdir('/mnt/LOGS')
            if os.path.ismount('/mnt/LOGS/'): pass
            else:
                os.popen('mount -rw 10.10.201.110:/var/www/html/logs/flashProjectData/ /mnt/LOGS/')
        else:
            if os.path.isdir('l:\\'): pass
            else:
                x = 0
                while x < 3:
                    try:
                        os.system('net use l: \\\\10.10.201.110\\web\\logs\\flashProjectData')
                        status_write('\nnet use command was a success..\n')
                        break
                    except Exception as e:
                        status_write('\nattempt to mount log share failed: %s\nerror:\n' %(str(x),e))
                        x +=1
                        time.sleep(15)
                        status_write('\nsleeping\n')
                    if x ==3:
                        status_write('\nTired to mount log share 3x with fails..unable to continue..\nTEST FAILED')
                        break
    #end


    def mountWikiTools(s):
        status_write('\nMounting wikiTools...\n')
        if 'linux' in sys.platform:
            if os.path.isdir('/mnt/wikiTools/'): pass
            else: os.mkdir('/mnt/wikiTools')
            if os.path.ismount('/mnt/wikiTools/'): pass
            else:
                try:
                    os.popen('mount -rw 10.10.201.136:/mnt/backup/tools /mnt/wikiTools/')
                    return 'pass'
                except Exception as e:
                    return 'failed to mount wiki\n%s' %e
                    status_write('\nFailed to mount share for UXLite...\n%s\nTEST FAILED' %e)

        else:
            if os.path.isdir('f:\\'): pass
            else:
                x = 0
                while x < 3:
                    try:
                        os.system('net use f: \\\\10.10.201.136\\tools')
                        return 'pass'
                        break
                    except Exception as e:
                        status_write('\nAttempt to mount wiki share failed, retrying: %s\nerror:\n' %(str(x),e))
                        x +=1
                        time.sleep(15)
                        status_write('\nSleeping\n')
                    if x ==3:
                        return 'failed to mount wiki'
                        break
    #end

    def codeGrabber(s, codeLevel):
        #this will grab code from notifier share
        #linux is mounted from kickstart_script to
        # /mnt/server
        #windows is mounted to
        # l:\\
        global flashFile
        tmplist = []
        if osType == 'lin':
            tmpcmd = 'ls'
            destCodeDir = '/mnt/server'
        else:
            tmpcmd = 'dir'
            destCodeDir = 'l:\\'
        status_write('\nRunning:\n%s'%str(tmpcmd+' '+destCodeDir))

        #codeList = s.cmdRunner(tmpcmd+' '+destCodeDir)
        codeList = os.listdir(destCodeDir)
        if osType =='lin':
            for item in codeList:
                if 'linux' in item.lower():
                    if codeLevel.lower() in item.lower():
                        tmplist.append(item)
        else:
            for item in codeList:
                if 'win' in item.lower():
                    if codeLevel.lower() in item.lower():
                        tmplist.append(item)

        for item in tmplist:
            if osType == 'lin':
                if '.bin' in item:
                    flashFile = item
            else:
                if '.exe' in item:
                    flashFile = item

        status_write('\nThe flashfile is:  %s\n' %flashFile)


        #now that we have a list with the code we need, copy

        for codeToCopy in tmplist:
            copyFile = destCodeDir+sysPath+codeToCopy
            status_write('\nAttempting copy %s        To:  %s' %(copyFile,codeDir))
            try:
                shutil.copy(copyFile, codeDir)
            except Exception as e:
                status_write('\nCopying of code files has failed for:\n%s\nFor reason:\n%s' %(copyFile,e))
    #end

class Debug():

    def retrievePackage(s, package):
        global destDir
        x = 0
        IMM = sys.argv[1].split('-')[0]
        #urlList = s.check4Multinode()
        for url in urlList:
            link = 'http://'+url+'/ffdc.tgz'
            destDir = flashDir+package.split('.')[0]+url.replace('.','')+'.tgz'
            ffdc_name = package.split('.')[0]+url.replace('.','')+'.tgz'
            while x < 3:
                try:
                    file = urllib.urlretrieve(link, destDir)
                    status_write('\nLooks like we have ffcd:    %s\n' %destDir)
                    misc.notifierCopy(ffdc_name)
                    break
                except Exception as e:
                    status_write('\ncould not retrieve '\
                    +'fail package...\nError:%s\nsleep for 2 minutes' %(str(e)))
                    time.sleep(2*60)
                    if 'No route to host' in e: s.runIPMICMD()
                    x+=1
            if x == 3:
                status_write('\nFailed to rerieve flash log 3 times'\
                +'\nplease see available data captured from '\
                +'flash package\n')
    #end


    def runIPMICMD(s):
        for url in urlList:
            cmd = 'ipmitool -vvv -H '+url+' -U USERID '\
            +'-P PASSW0RD -l lanplus raw 0x3a 0x49 0x01'
            status_write('\nSending IPMI command to generate info from IMM\n%s' %str(cmd))
            if 'lin' in sys.platform:
                cmd2 = 'cat /etc/issue'
                var = os.popen(cmd2).read()
                if 'vmware' in var.lower():
                    status_write('\nWe have vmware attempting to run ipmi command anyway\n')
                else:
                    s.startIPMI()

            ipmiRun = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
            output, error = ipmiRun.communicate()
            ipmiRun.wait()
            allOut = output+error
            allOut2 = allOut.split('\n')
            tmplist2 = []

            for line in allOut2:
                #status_write('\n%s\n' %line)
                if 'compl code' in line.lower():
                    tmplist2.append(line)
                    #status_write('\n%s\n' %line)

            if 'Compl Code : 0x00' not in str(tmplist2):
                status_write('\nCompletion code indicates command was unsuccessful:\n%s' %(str(allOut)))
                return('\nFail\n%s\n'%allOut2)
            else:
                status_write('\nCompletion code indicates that ffdc generation was a success:\n%s' %str(line))
                status_write('\nsleeping for 4min.......\n')
                time.sleep(1*60)
                status_write('\nSlept for 1 minute')
                time.sleep(1*60)
                status_write('\nSlept for 2 minutes')
                time.sleep(1*60)
                status_write('\nSlept for 3 minutes')
                time.sleep(1*60)
                status_write('\nSlept for 4 minutes')
    #end

    def getInfo(s, package):
        status_write('\nFlash bombed...'\
        +'trying to get more info..please wait\n')
        #urlList = s.check4Multinode()
        tmpvar2 = s.runIPMICMD()
        if 'Fail' not in str(tmpvar2):
            s.retrievePackage(package)
        else:
            #status_write('\nGenerating FFDC was a Failure, moving on:\n%s\n' %tmpvar2)
            #log.getOOBFFDC()
            pass
        #s.copyToArchive(urlList)
        #s.openFMTar(urlList)
    #end


    def startIPMI(s):
        x = 0
        while x <3:
            returnCode,output = commands.\
            getstatusoutput('/etc/init.d/ipmi start')
            status_write('\n%s\n' %str(output))
            if returnCode != 0: x+=1
            else: break

        if x == 3:
            status_write('\nCould not start ipmi interface '\
            +'after 3 attempts please check what little output '\
            +'was provided from flash package\n')
            return 'failed to start'
    #end

    def genFFDC(s):
        for url in urlList:
            cmd = 'ipmitool -vvv -H '+url+' -U USERID '\
            +'-P PASSW0RD -l lanplus raw 0x3a 0x49 0x01'
            status_write('\nSending IPMI command to generate info from IMM\n%s' %str(cmd))
            if 'lin' in sys.platform:
                cmd2 = 'cat /etc/issue'
                var = os.popen(cmd2).read()
                if 'vmware' in var.lower():
                    status_write('\nWe have vmware attempting to run ipmi command anyway\n')
                else:
                    s.startIPMI()

            ipmiRun = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
            output, error = ipmiRun.communicate()
            ipmiRun.wait()
            allOut = output+error
            allOut2 = allOut.split('\n')
            tmplist2 = []

            for line in allOut2:
                #status_write('\n%s\n' %line)
                if 'compl code' in line.lower():
                    tmplist2.append(line)
                    #status_write('\n%s\n' %line)

            if 'Compl Code : 0x00' not in str(tmplist2):
                status_write('\nCompletion code indicates command was unsuccessful:\n%s' %(str(allOut)))
                return('\nFail\n%s\n'%allOut2)
            else:
                status_write('\nCompletion code indicates that ffdc generation was a success:\n%s' %str(line))
                status_write('\nsleeping for 4min.......\n')
                time.sleep(1*60)
                status_write('\nSlept for 1 minute')
                time.sleep(1*60)
                status_write('\nSlept for 2 minutes')
                time.sleep(1*60)
                status_write('\nSlept for 3 minutes')
                time.sleep(1*60)
                status_write('\nSlept for 4 minutes')
    #end

#end

class Flash():

    def stdFlash(s, package):
        #start with lin-flash
        status_write('\nRunning STD flash')
        if osType == 'lin':
            cmd = codeDir+flashFile+' -s'
        else:
            cmd = codeDir+flashFile+' -s'
            
        status_write('\n%s\nRunning Command:     %s' %(time.ctime(),cmd))

        cmdOutput = misc.cmdRunner(cmd)
        if 'error flashing firmware' in cmdOutput.lower():
            status_write('\nFlash of %s seems to have failed..\nFail: %s\n' %(package, cmdOutput))
            open(flashDir+'flashlog.txt', 'a').write('\nFlash of %s has failed\n\n%s\n' %(package,cmdOutput))
            misc.getMoreOsInfo(package)
            debug.getInfo(package)
            return 'fail'
            if soe == 'yes':
                status_write('\nDetected stop_on_error.... Exiting immediately!!\nTEST FAILED')
        else:
            status_write('\nFlash of %s completed successfully...\nRETURN-CODE:\n%s\n' %(package,cmdOutput))
            open(flashDir+'flashlog.txt', 'a').write('\nFlash of %s seems to have passed..\n\n%s\n' %(package,cmdOutput))
            return  'pass'
    #end

    def xmlFlash(s, package):
        status_write('\nRunning XML flash')
        status_write('\npackage:   %s' %package)
        ##need to grab the uxlite version specified
        if misc.grabUxlite(uxliteversion) == 'pass':
            status_write('\nFinished grabbing uxlite.................')
            for item in os.listdir(codeDir):
                if '.xml' in item and package in item:
                    codeFile = item
                    status_write('\ncodeFile is:  _:%s' %codeFile)
            #status_write('\nRunning:\n%s' %str(codeDir+sysPath+uxliteFile+' up -l  %s' %codeFile))
            if osType == 'lin':
                try:
                    os.chmod(codeDir+sysPath+codeFile,stat.S_IRWXO)
                except Exception as e:
                    status_write('Fail to modify permissions on %s, there may be issues... :\n%s' %(codeDir+sysPath+codeFile,e))
            status_write('\nRunning the following:   '+codeDir+sysPath+uxliteFile+' up -l '+codeDir+sysPath+'%s -s all -u' %codeFile)
            cmdOutput = misc.cmdRunner(codeDir+sysPath+uxliteFile+' up -l '+codeDir+sysPath+'%s -s all -u' %codeFile)
            if 'error flashing firmware' in cmdOutput.lower():
                status_write('\nFlash of %s seems to have failed..\nFail: %s\n' %(package, cmdOutput))
                open(flashDir+'flashlog.txt', 'a').write('\nFlash of %s has failed\n\n%s\n' %(package,cmdOutput))
                misc.getMoreOsInfo(package)
                debug.getInfo(package)
                return 'fail'
                if soe == 'yes':
                    status_write('\nDetected stop_on_error.... Exiting immediately!!\nTEST FAILED')
            else:
                status_write('\nFlash of %s completed successfully...\nRETURN-CODE:\n%s\n' %(package,cmdOutput))
                open(flashDir+'flashlog.txt', 'a').write('\nFlash of %s seems to have passed..\n\n%s\n' %(package,cmdOutput))
                return 'pass'
    #end

    def xFlash(s, package):
        status_write('\nRunning XFlash flash')
        if osType == 'lin':
            cmd = '%s -x %s' %(codeDir+sysPath+flashFile,codeDir)
        else:
            cmd = '%s -x %s' %(codeDir+sysPath+flashFile,codeDir)
        status_write('\nRunning command:   %s' %cmd)
        var = misc.cmdRunner(cmd)
        for item in os.listdir(codeDir):
            #status_write('\nitem.lower():  %s' %item.lower())
            if ('.upd' in item.lower()):
                updFile = item
                #status_write('\nFound the upd file:  %s' %updFile)
            else:
                #status_write('\nWe did not find the upd file, here are the contents of %s' %codeDir)
                for level in os.listdir(codeDir):
                    status_write('\n%s' %level)
        if '.upd' not in updFile:
            status_write('\nSince extract was a fail, goodbye.......\nTEST FAILED')
        status_write('\nDone extracting, starting flash\n%s' %time.ctime())
        os.chdir(codeDir)
        cmdOutput =  misc.cmdRunner(codeDir+sysPath+'iflash64 --package '+codeDir+sysPath+'%s --force' %updFile)
        if 'error flashing firmware' in cmdOutput.lower():
            status_write('\nFlash of %s seems to have failed..\nFail: %s\n' %(package, cmdOutput))
            open(flashDir+'flashlog.txt', 'a').write('\nFlash of %s has failed\n\n%s\n' %(package,cmdOutput))
            misc.getMoreOsInfo(package)
            debug.getInfo(package)
            return 'fail'
            if soe == 'yes':
                status_write('\nDetected stop_on_error.... Exiting immediately!!\nTEST FAILED')
        else:
            status_write('\nFlash of %s completed successfully...\nRETURN-CODE:\n%s\n' %(package,cmdOutput))
            open(flashDir+'flashlog.txt', 'a').write('\nFlash of %s seems to have passed..\n\n%s\n' %(package,cmdOutput))
            return 'pass'
    #end
#end
def ffdcTest():

    ffdcurl = 'http://10.10.201.110/jeffMPHP/generateFFDC.php'
    ffdcip = sys.argv[1].split('-')[0]
    status_write('\nRunning command to generate FFDC via OOB, please this can take up to 5 miutes....')
    data = urllib.urlopen(ffdcurl+'?ip='+ffdcip).read()
    ##data.split('\n')
    status_write('\nOutput standard return:\n%s\n' %data)

    status_write('\n--------------------Removed Split------------------------------------')
    if '10.10.201.110/' in str(data):
        status_write('\nreplacing path in data...')
        data.replace('http://10.10.201.110/', 'https://fvtnotifier.raleigh.ibm.com/')
        status_write('\ndone replacing line:\n%s' %data)
    else:
        status_write('\nDid not find replace values......_:')
    status_write('\n--------------------------------------------------------')
    status_write('\n--------------------------------------------------------')
    status_write('\n--------------------NEW DATA AFTER REPLACE---------STRING TYPE---------------------------')
    status_write('\n%s\n' %str(data))
    status_write('\n--------------------------------------------------------')
    status_write('\n--------------------------------------------------------')
    status_write('\n--------------------NEW DATA AFTER REPLACE---------OUTPUT TYPE---------------------------')
    status_write('\n%s\n' %data)
    status_write('\n--------------------------------------------------------')
    status_write('\n--------------------------------------------------------')
    status_write('\n---------------------Re-Split line as normal---------------------------')
    data.split()
    for line in data:
        status_write(line)
    status_write('\n--------------------------------------------------------')
    status_write('\n--------------------------------------------------------')
    status_write('\n---------------------Re-Split line as string type---------------------------')
    status_write('\n--------------------------------------------------------')
    status_write('\n--------------------------------------------------------')
    for line in data:
        status_write(str(line))


#end

def main():
    global flash
    global debug
    global misc
    global uxliteversion
    global urlList
    
    flash = Flash()
    misc = Misc()
    debug = Debug()
    
    mount_code_dir()
    status_write('\nJust mounted code dir')
    misc.mountLogs()

    misc.superGlobal()
    open(locallog, 'a').write('\nHere is the local flash logfile....:')

    dirList = [flashDir,failData,codeDir]
    for dir in dirList:
        output = misc.dirCreator(dir)
        if output == 'pass':
            status_write('\nCreation of %s was a success' %dir)
        elif output == 'exist':
            status_write('\n%s    already exists' %dir)
        elif 'fail' in output:
            status_write('\nCreation of %s has bombed\n%s\n' %(dir,output))

    newList = []
    newArgs = sys.argv[3].replace('@', ' ').split(' ')
    for item in newArgs: newList.append(item.split('='))

    if 'uefi' in newList:
        var = newList.index('uefi')
        var2 = newList[var+1].split(' ')[0]
        codeList.append(var2)
    else:
        uefiLevel = 'DontRun'

    if 'imm' in newList:
        var = newList.index('imm')
        var2 = newList[var+1].split(' ')[0]
        codeList.append(var2)
    else:
        immLevel = 'DontRun'

    if 'dsa' in newList:
        var = newList.index('dsa')
        var2 = newList[var+1].split(' ')[0]
        codeList.append(var2)
    else:
        dsaLevel = 'DontRun'

    if 'fpga' in newList:
        var = newList.index('fpga')
        var2 = newList[var+1].split(' ')[0]
        codeList.append(var2)
    else:
        fpgaLevel = 'DontRun'


    for item in newList:
        if 'systemstate' in item:
            removeME = newList.index(item)
            newList.pop(int(removeME))
            if 'multinode' in item[1]:
                urlList = ['169.254.95.118', '169.254.96.118']
                stateis = 'multinode'

            if 'singlenode' in item[1]:
                urlList = ['169.254.95.118']
                stateis = 'dontrun'

            if 'mechaking' in item[1]:
                urlList = ['169.254.95.118']
                stateis = 'mechaking'

            if 'exa' in item[1]:
                urlList = ['169.254.95.118', '169.254.96.118']
                stateis = 'exa'

    for item in newList:
        if 'uxspversion' in item:
            removeME = newList.index(item)
            newList.pop(int(removeME))
            uxliteversion = item[1]
            status_write('\nUXLite version is:   %s' %uxliteversion)

    for item in newList:
        if 'flashtype' in item:
            removeME = newList.index(item)
            newList.pop(int(removeME))
            ft = item[1]

    glCodeList = newList


    if stateis == 'dontrun':
        status_write('\nLooks like we have single node\n')
    else:
        status_write('\nThe STATEIS is:    %s' %stateis)
        misc.check4system(stateis)


    ####running time sync
    misc.timeSync()
    ####ending time sync


    ############################
    ############################
    #ffdcTest()
    status_write('\nWe are here')
    #############################
    #############################



    status_write('\nFlashing the following levels:\n%s\n' %str(newList))

    for item in newList:
        codeLevel = item[1]
        status_write('\nCodeLevel is:  %s  FT is:  %s' %(codeLevel,ft))
        status_write('\nRunning codeGrabber')
        misc.codeGrabber(codeLevel)
        if ft == 'xml':
            status_write('\nRunning XML flash')
            xmlvar = flash.xmlFlash(codeLevel)
            if xmlvar  =='pass':
                status_write('\nTEST PASSED')
            else: status_write('\nFail from main()\n%s\nTEST FAILED' %xmlvar)

        if ft == 'std':
            status_write('\nRunning STD flash')
            if flash.stdFlash(codeLevel) == 'pass':
                status_write('\nTEST PASSED')
            else: status_write('\nTEST FAILED')

        if ft == 'xflash':
            status_write('\nRunning XFlash flash')
            if flash.xFlash(codeLevel) == 'pass':
                status_write('\nTEST PASSED')
            else: status_write('\nTEST FAILED')

        if ft == 'all':
            pflist = []
            status_write('\nRunning ALL flash methods')
            if flash.stdFlash(codeLevel) == 'pass':
                pflist.append('pass')
            else: pflist.append('fail')
            if flash.xFlash(codeLevel) == 'pass':
                pflist.append('pass')
            else: pflist.append('pass')
            if flash.xmlFlash(codeLevel)  == 'pass':
                pflist.append('pass')
            else:
                pflist.append('fail')

            if 'fail' in pflist:
                status_write('TEST FAILED')
            else: status_write('TEST PASSED')

main()

__author__="k. born"
__date__ ="$Feb 8, 2011 1:30:49 PM$"


