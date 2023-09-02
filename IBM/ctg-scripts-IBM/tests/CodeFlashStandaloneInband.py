import thread
import os.path
#! /usr/bin/python

# adapted from script written by j. marcom

__author__="k. born"
__date__ ="$Apr 7, 2010 2:44:29 PM$"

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


class MPxCnC(threading.Thread):

    def run(s):
        if 'lin' in sys.platform:
            mpxcmd = './RunFramework -script %s' %mpxscript
            if os.path.isdir('/MPx/'): mpxpath = '/MPx/'
            else:
                status_write('\nMPx is not available exiting thread')
                #raise SystemError('Exiting Thread!!!!!')
                thread.exit()
        else:
            mpxcmd = 'RunFramework.bat -script %s' %mpxscript
            if os.path.isdir('c:\\MPx'):
                mpxpath = 'c:\\MPx\\bin\\'
                mpxvar = os.listdir('c:\\MPx')
                if os.path.isdir(mpxpath):
                    ##mpx is installed
                    pass
                else:
                    for item in mpxvar:
                        if 'setupmpx' in item.lower():
                            mpxinstaller = item
                            status_write('\nInstalling MPX')
                            output = os.popen('c:\\mpx\\%s -i silent -D"USER_INSTALL_DIR=c:\\MPx' %mpxinstaller).read()
                            status_write('\nMPx install:\n%s' %output)
            else:
                status_write('\nMPx is not available exiting thread')
                #raise SystemError('Exiting Thread!!!!!')
                thread.exit()

        status_write('\nRunning MPx:\n%s' %mpxcmd)
        os.chdir(mpxpath)
        os.popen(mpxcmd)
#        mpxoutput = os.popen(mpxcmd).read()
#        status_write('\nMPx output:\n%s\n' %mpxoutput)
    #end
#end



class Code():

    def parseCodeDir(s,cmd):
        fileList = os.popen(cmd).read().split()
        if len(fileList) == 0:
            #status_write('\nCould not find %s on server' % codeLevel)
            pass
        else:
            flashCode = fileList[len(fileList)-1]
            status_write('\nFound match: %s\n' % flashCode)
            return flashCode
    #end

    def checkDir4Code(s,flashCode):

        fileList = re.findall('\S*'+codeLevel+'*', str(os.listdir(dir)))
        if len(fileList) > 0:
            fileName = fileList[0]

            status_write('\nCode found in root directory..:\n%s' %fileName)
            return fileName
#        else:
#            status_write('\nCould not find flash file %s in local directory' %codeLevel)
#            status_write('\nChecking %s for code' %dir+'code')
#
#            fileList2 = re.findall('\S*'+codeLevel+'.*',str(os.listdir(dir+'code')))
#            if len(fileList2) > 0:
#                fileName2 = fileList2[0]
#                status_write('\nLooks like we have code: %s' %codeLevel)
#                return fileName2

        time.sleep(5)
    #end

    def grab(s,codeFile):
        #status_write('\ngrabbing %s\n' % codeFile)
        try:
            shutil.copy(mount_code_dir()+codeFile,codeDir)
        except (IOError,OSError) as e:
            status_write('\nFailed to copy '\
            +'%s from server output:\n%s\nTEST FAILED' % (codeFile,str(e)))
            #sys.exit()
        s.checkDir4Code(codeFile)
    #end

    def checkWiki4Code(s):
        pass

    #end
#end


class DMIDATA():

    def writeInfo(s,cmd):
        os.chdir(loopDir)
        dmiOutput = os.popen(cmd).read()
 
        if os.path.isfile('currentDmi.txt'):
            try:os.remove('previousDmi.txt')
            except Exception as e: print e
            os.rename('currentDmi.txt','previousDmi.txt')
            open('currentDmi.txt','w').write(str(dmiOutput))
            #s.compare()
        else:
            open('currentDmi.txt','w').write(str(dmiOutput))
        return dmiOutput
    #end

    def compare(s):
        previous = open('previousDmi.txt').read()
        current  = open('currentDmi.txt').read()
        if current == previous:
            if codeLevel in current.lower():
                status_write('\nhmm..it seems like you '\
                +'tried to flash over the same verson'\
                +'\nPrevious:\n%s\nCurrent:\n%s\n' % (previous,current))
            else:
                status_write('\nCode Level did not change...'\
                +'\nPrevious:\n%s\nCurrent:\n%s\n' % (previous,current))
        else:
            status_write('\ndetected level change..'\
            +'\nPrevious:\n%s\nCurrent:\n%s' % (previous,current))
        #sys.exit()
    #end
#end

class Linux():

    def defSearchCmd(s,path,codeLevel):
        return 'ls ' +path+ ' | grep -i ibm | grep -i '\
        +codeLevel+' | grep -i linux | grep -i bin'
    #end

    def dmiDataSearchString(s,codeLevel):
        
        if 'g0e' in codeLevel.lower() or 'hie' in codeLevel.lower() or 'mle' in codeLevel.lower():
            return 'dmidecode | grep -i version: | grep -'  #uefi
        if 'yuoo' in codeLevel.lower():
            return 'dmidecode | grep -i management | grep -' #imm
        if 'g0u' in codeLevel.lower() or 'hiu' in codeLevel.lower() or 'mlu' in codeLevel.lower():
            return 'dmidecode | grep -i fpga | grep -' #fpga
        if 'dsy' in codeLevel.lower():
             return 'dmidecode | grep -i dsa | grep -' #dsa
        if 'cpu' in codeLevel.lower():
             return 'dmidecode | grep -i cpu' #cpu
    #end

    def runFlash(s,package):
        status_write('\n'+time.ctime())

        if 'yuoo' in package:
            errorlist = flashDir+'immerrorlist.txt'

        if 'g0ud' in package or 'hiud' in package or 'mlud' in package:
            errorlist = flashDir+'fpgaerrorlist.txt'

        if 'g0e' in package or 'hie' in package or 'mle' in package or 'p9e' in package:
            errorlist = flashDir+'uefierrorlist.txt'

        if 'dsyt' in package:
            errorlist = flashDir+'dsaerrorlist.txt'

        cmd = codeDir+package+' -s'

        returnCode,output = commands.getstatusoutput(cmd)
        outReader = str(returnCode)+'\n'+str(output)
        if  'firmware flashed successfully' not in outReader.lower():
            status_write('\nFlash of %s seems to have failed..\n%s\n' %(package, outReader))
            open(flashDir+'flashlog.txt', 'a').write('\nFlash of %s has failed\n\n%s\n' %(package,outReader))
            log.getMoreOsInfo(package)
            log.getFFDCOOB(package)
            if soe == 'yes':
                status_write('\nDetected stop_on_error.... Exiting immediately!!\nTEST FAILED')
        else:
            status_write('\nFlash of %s completed successfully...\n%s\n' %(package,outReader))
            open(flashDir+'flashlog.txt', 'a').write('\nFlash of %s seems to have passed..\n\n%s\n' %(package,outReader))
            state = 'pass'

    #end
#end

class Windows():

    def defSearchCmd(s,path, codeLevel):
        return r'dir /B /O '+path+ '| find "ibm" | find "'\
        +codeLevel+'" | find "windows" | find "exe"'
    #end

    def defSearchCmdPDSA(s,path,codeLevel):
        return r'dir /B /O '+path+' | find "ibm" | find "'\
        +codeLevel+'" | find /V "portable" '\
        +'| find /V "install" | find "windows" | find "exe"'
    #end


    def dmiDataSearchString(s,codeLevel):
        
        if 'g0e' in codeLevel.lower() or 'hie' in codeLevel.lower() or 'mle' in codeLevel.lower():
            return 'c:\\dmidecode | find "Version:" | find "-"' #uefi
        if 'yuoo' in codeLevel.lower():
            return 'c:\\dmidecode | find "Management"' #imm
        if 'g0u' in codeLevel.lower() or 'hiu' in codeLevel.lower() or 'mlu' in codeLevel.lower():
            return 'c:\\dmidecode | find "fpga"' #fpga
        if 'dsy' in codeLevel.lower():
            return 'c:\\dmidecode | find "dsa"' #dsa
        if 'cpu' in codeLevel.lower():
            return 'c:\\dmidecode | find "cpu"' #cpu
    #end

    def uxlogFile(s):
        try:
            return_Code = open('c:\\IBM_Support\\UX.LOG','r').readlines()
            return return_Code[len(return_Code)-2]
        except Exception as e:
            status_write('\nCould not check return '\
            +'code REASON:\n%s\n' % str(e))
    #end

    def clearUxlog(s, package):
        status_write('\nClearing previous logs...')
        if os.path.exists('c:\\UXLOG\\'):
            try:
                shutil.copytree('c:\\UXLOG\\', flashDir+'\\%s' %(str(package.srtrip('.exe'))))
            except Exception as e:
                status_write('\nFailed to copy uxlog to %sloop%s:\n%s\n' %(flashDir,e))
                #os.system('del /F /Q c:\\UXLOG\\') #remove previous uxlog files
        if os.path.exists('c:\\IBM_Support\\'):
            try:
                shutil.copytree('c:\\IBM_Support\\', flashDir+'\\%s' %(str(package.strip('.exe'))))
            except Exception as e:
                status_write('\nFailed to copy ibm_support to %s:\n%s\n' %(flashDir,e))
                #try: os.system('del /F /Q c:\\IBM_Support\\')
                #except Exception as e: status_write(str(e))
    #end


    def runFlash(s,package):
        s.clearUxlog(package)
        status_write('\n%s\n' %time.ctime())
        status_write('\nRunning runFlash for pDSA...\n')

#        if 'yuoo' in package:
#            errorlist = flashDir+'immerrorlist.txt'
#
#        if 'g0ud' in package or 'hiud' in package or 'mlu' in package:
#            errorlist = flashDir+'uefierrorlist.txt'
#
#        if 'g0e' in package or 'hie' in package or 'mle' in package:
#            errorlist = flashDir+'fpgaerrorlist.txt'
#
#        if 'dsyt' in package:
#            errorlist = flashDir+'dsaerrorlist.txt'

        cmd = codeDir+package+' -s'
        flashRun = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
        output, error = flashRun.communicate()
        flashRun.wait()
        outReader = str(output)+'\n'+str(error)
        
        reason = s.uxlogFile()
        if "ReturnCode=0" not in reason or "error flashing firmware" in outReader.lower():
            status_write('\nFlash of %s seems to have failed..\n%s\n' %(package, str(outReader)))
            open(flashDir+'flashlog.txt', 'a').write('\nFlash of %s has failed\n' %package)
            log.getMoreOsInfo(package)
            log.getFFDCOOB(package)
            if soe == 'yes':
                status_write('\nDetected stop_on_error.... Exiting immediately!!\nTEST FAILED')
        else:
            status_write('\nFlash of %s seems to have been successfull..:\n%s\n' %(package, str(outReader)))
            open(flashDir+'flashlog.txt', 'a').write('\nFlash of %s seems to have passed..\n\n%s\n' %(package, str(outReader)))
            state = 'pass'
    #end



    def runIflash(s,package):
        status_write('\n'+time.ctime())
        winDir = '%s\\%s\\' %(codeDir,str(package).strip('.exe'))


        if 'yuoo' in package:
            errorlist = flashDir+'immerrorlist.txt'

        if 'g0ud' in package or 'hiud' in package or 'mlud' in package:
            errorlist = flashDir+'fpgaerrorlist.txt'

        if 'g0e' in package or 'hie' in package or 'mle' in package or 'p9e' in package:
            errorlist = flashDir+'uefierrorlist.txt'

        if 'dsyt' in package:
            errorlist = flashDir+'dsaerrorlist.txt'


        if 'dsyt' in package:
            status_write('\nrunning runflash    found:  %s\n' %package)
            s.runFlash(package)
        else:
            status_write('\nrunning runIFlash    found:    %s\n' %package)

            cmd = codeDir+package+' -x %s' %winDir
            extract = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
            extractError, extractOutput = extract.communicate()
            extract.wait()
            if os.path.isdir(winDir) == True: status_write('\nExtraction to:  %s   was a success..\n'%winDir)

            if '64' in str(sysarch):
                iflash = 'iflash64.exe'
            else: iflash = 'iflash.exe'

            files = os.listdir(winDir)
            for file in files:
                if '.upd' in file:
                    updFile = file

            cmd2 = '%s%s --package %s%s --force' %(str(winDir),str(iflash),str(winDir),str(updFile))
            status_write('\nRunning:    %s\n' %str(cmd2))
            #cmd2 = '%s%s --package *.upd >> outputFile.txt' %(winDir, iflash)
            flashRun = Popen(cmd2,stderr=PIPE,stdout=PIPE,shell=True)
            output, error = flashRun.communicate()
            flashRun.wait()
            outReader = output+'\nRETCODE:    '+error

            #status_write('\n***First attempt for outReader and error:\n%s\n%s\n' %(outReader))
            #status_write('\n###    SECOND  attempt for outReader and error:\n%s\n%s\n' %(outReader))

            #utReader = open(winDir+'outputFile.txt', 'r').read()

            #if "error flashing firmware" in outReader.lower():
            if "firmware flashed successfully" not in outReader.lower():
                status_write('\nFlash of %s seems to have failed..:\n%s\n' %(package, str(outReader)))
                open(flashDir+'flashlog.txt', 'a').write('\nFlash of %s has failed\n%s\n' %(package,outReader))
                #log.getInfo(package)
                log.getMoreOsInfo(package)
                log.getFFDCOOB(package)
                if soe == 'yes':
                    status_write('\nDetected stop_on_error.... Exiting immediately!!\nTEST FAILED')
                state = 'failed'
            else:

                status_write('\nFlash of %s completed successfully...:\n%s\n' %(package, str(outReader)))
                open(flashDir+'flashlog.txt','a').write('\nFlash of %s seems to have passed..\n\n%s\n' %(package, str(outReader)))
                state = 'pass'

        #status_write('\nDir and contents for removal is:\n%s\n%s' %(winDir, str(os.listdir(winDir))))
#        try:
#            status_write('\nattmpting removal of: %s' %winDir)
#            shutil.rmtree(winDir)
#        except Exception as e:
#            status_write('attempted to remove\n%s\nfailed, please remove manaully or disk usage may be at issue..:\n%s\n' %(winDir, e))
    #end


#end

class Log():
    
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
    
    def getMoreOsInfo(s, package):
        status_write('\nRetrieving additional OS data...\n')
        packVar = package.split('_')
        if 'dsa' in packVar:
            codeType = 'OsData-'+packVar[3]
            osdata = flashDir+codeType
        else:
            codeType = 'OsData-'+packVar[3]
            osdata = flashDir+codeType
        status_write('\npackVar is: %s\n' %packVar)

        try:
            os.mkdir(osdata)
            try:
                lcmd1 = 'cp -rvvf /var/log/IBM_Support/ %s' %osdata
                lcmd2 = 'route -n >> %s/route.log' %osdata
                lcmd3 = 'ifconfig >> %s/ifconfig.log' %osdata
                lcmd4 = 'lsusb >> %s/lsusb.log' %(osdata)
                lcmd5 = 'cp -rvvf /etc/sysconfig/network-scripts/ %s' %osdata
                lcmd6 = 'arp -e >> %sarp.log' %osdata
    
                wcmd1 = 'xcopy /E /I c:\\IBM_Support %s\\IBM_Support' %osdata
                wcmd2 = 'route print >> %s\\route.log' %osdata
                wcmd3 = 'ipconfig /all >> %s\\ipconfig.log' %osdata
                wcmd6 = 'arp -a >> %s\\arp.log' %osdata

                cmdlist = []
                if 'lin' in sys.platform:
                    cmdlist = [lcmd1,lcmd2,lcmd3,lcmd4,lcmd5,lcmd6]
                else:
                    cmdlist = [wcmd1,wcmd2,wcmd3,wcmd6]
      
                for cmds in cmdlist:
                    status_write('\nRunning command:  {%s}' %str(cmds))
                    oscmds = Popen(cmds,stderr=PIPE,stdout=PIPE,shell=True)
                    output, error = oscmds.communicate()
                    oscmds.wait()
                    outReader = str(output)+'\n'+str(error)
                    #fstatus_write('\n%s\nRcode:    %s\nOutput:\n%s' %(cmds,error,output))
    #                if rCode == '0':
    #                    status_write('\nThe comand %s was a success:\n%s' %(cmds,output))
    #                else:
    #                    status_write('\nThe comand %s did not succeed!!!:\n%s' %(cmds,output))
    
                for url in urlList:
                    if 'lin' in sys.platform:
                        lping = 'ping -c 3 %s >> %s/ping.log' %(url,osdata)
                        cmdtmp = lping
                    else:
                        wping = 'ping -n 3 %s >> %s/ping.log' %(url,osdata)
                        cmdtmp = wping
                    status_write('\nRunning Command:    {%s}' %str(cmdtmp))
                    osping = Popen(cmdtmp,stderr=PIPE,stdout=PIPE,shell=True)
                    output, error = osping.communicate()
                    osping.wait()
                    outReader = str(output)+'\n'+str(error)
                    #status_write('\n%s\nOutput:\n%s' %(cmdtmp,outReader))
    #                if rCode2 == '0':
    #                    status_write('\nThe comand %s was a success:\n%s' %(cmds,output))
    #                else:
    #                    status_write('\nThe comand %s did not succeed!!!:\n%s' %(cmds,output))
            except Exception as e:
                status_write('\nGenerating additional OS data has failed\n%s' %e)
                
        except Exception as e:
            status_write('\nCreation of OSData folder has failed, therefor all OSData has failed:\n%s' %(e))
        #end


    def newListFixer(s, newList):
        
        ##checking list to make sure that we only have codelevels, this should already
        ##be the case but some have slipped through the cracks....
        status_write('\nRunning listFixer')
        for item in newList:
            if 'imm' not in item[0] and 'uefi' not in item[0] and 'fpga' not in item[0] and 'dsa' not in item[0]:
                status_write('\nFound:    %s    this does not belong, removing' %item[0])
                try:
                    itemremove = newList.index(item)
                    newList.pop(int(itemremove))
                    return 'Pass\n%s' %newList
                except Exception as e:
                    status_write('\nRemoval of:    %s    has failed:\n%s' %(item,e))
                    return 'Fail\n%s' %newList
    #end

    def superGlobal(s):
        global dir
        global flashDir
        global vmvar
        global locallog
        global failData
        global failDir
        global mpxlogs
        global syspath
        global codeDir
        
        if 'lin' in sys.platform:
            dir = '/root/'
            flashDir = '/flashProject/'
            cmd2 = 'cat /etc/issue'
            vmvar = os.popen(cmd2).read()
            locallog = '/root/localflashlog.log'
            failData= '/mnt/LOGS/scriptLogs/%s' %sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'/'
            failDir = sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'/'
            mpxlogs = '/MPx/logs/'
            syspath = '/'
            codeDir = '/root/code/'
            status_write('\nScript Vars:\n%s\n%s' %(flashDir,failData))

        else:
            dir = 'c:\\'
            flashDir = 'c:\\flashProject\\'
            stopDir = 'f:\\%s' %sys.argv[1].replace('.', '-')+'-'+sys.argv[2]+'\\'
            locallog = 'c:\\localflashlog.log'
            failData = 's:\\logs\\flashProjectData\\scriptLogs\\%s' %sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'\\'
            failDir = sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'\\'
            mpxlogs = 'c:\\MPx\logs\\'
            syspath = '\\'
            codeDir = 'c:\\code\\'
            status_write('\nScript Vars:\n%s\n%s' %(flashDir,failData))
            vmvar = 'nothistime'
        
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

    def startIPMI(s):
        x = 0
        while x <3:
            returnCode,output = commands.getstatusoutput('/etc/init.d/ipmi start')
            status_write('\n%s\n' %str(output))
            if returnCode != 0: x+=1
            else: break
        if x == 3:
            status_write('\nCould not start ipmi interface after 3 attempts....\n')
            return 'failed to start'
    #end

    def runIPMICMD(s):
        for url in urlList:
            cmd = 'ipmitool -vvv -H '+url+' -U USERID -P PASSW0RD -l lanplus raw 0x3a 0x49 0x01'
            status_write('\nSending IPMI command to generate FFDC from IMM\n%s' %str(cmd))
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

    def check4system(s, systocheck):
        if systocheck == 'mechaking':
            rd = '0x33'
            cd = '08'
            cd2 = 'notthistime'
            sysList = urlList
        if systocheck == 'multinode':
            rd = '0x34'
            cd = '00'
            cd2 = '8c'
            sysList = urlList
        if systocheck == 'exa':
            ##need to define urlList as syslist for 2node
            sysList = ['169.254.95.118', '169.254.96.118']
            rd = '0x33'
            cd = '08'
            cd2 = 'notthistime'
                       
        desg = '--------------------------------'
        status_write('\n%s\nSending IPMI command to check system state based on systemstate passed to script:\n' %(str(desg)))
        for url in sysList:
            cmd = 'ipmitool -H '+url+' -U USERID -P PASSW0RD -l lanplus raw 0x3a 0x90 0x01 %s 0x01' %rd
            status_write('Connecting to:%s\nRunning cmd:\n%s\n'%(url,cmd))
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
            
            if cd in str(allOut) or cd2 in str(allOut):
                status_write('\nWe found the %s\nHere is IPMI output:\n%s' %(systocheck, allOut))
            else:
                status_write('We did not find the %s\nHere is IPMI output\n%s' %(systocheck, allOut))
        status_write('\nCheck data by url above for issues since url can be in any order\n%s' %desg)



#            for line in allOut2:
#                #status_write('\n%s\n' %line)
#                if 'compl code' in line.lower():
#                    tmplist2.append(line)
#                    #status_write('\n%s\n' %line)
#
#
#            if 'Compl Code : 0x00' not in str(tmplist2):
#                status_write('Looks like the completion code indicates failure:\n%s' %str(line))
#                return('\nFail\n%s\n'%allOut2)
#            else:
#                status_write('Completion code indicates that system state query was a success:\n%s' %str(line))
#                status_write('\nChecking system state for %s:\n' %systocheck)
#
#                if cd in str(allOut) or cd2 in str(allOut):
#                    status_write('\nWe found the %s\n' %systocheck)
#                else:
#                    status_write('\nWe did not find the %s\n' %systocheck)

    #end

    def getFFDCOOB(s,package):

        ffdcfailmsg1 = 'failed to create directory'
        ffdcfailmsg2 = 'failed to copy ffdc'
        ffdcfailmsg3 = 'failed to rename file'
        ffdcfailmsg4 = 'generating ffdc failed'

        if stateis == 'exa' or stateis == 'multinode':
            ffdcurl = sys.argv[1].split('-')[0]
            #status_write('\nHere is ffdcurl:   %s' %str(ffdcurl))
            tmpurl = ffdcurl.split('.')
            #status_write('\nHere is tmpurl:   %s' %str(tmpurl[-1]))
            tmpurl2 = tmpurl[-1]
            tmpurl3 = int(tmpurl2)
            tmpurl3+=1
            #status_write('\nHere is tmpurl3:  {%s}' %(tmpurl3))
            #status_write('\nRunning replace on %s, replacing %s with %s' %(ffdcurl,tmpurl2,tmpurl3))
            ffdcurl2 = str(ffdcurl).replace(str(tmpurl2),str(tmpurl3))
            #status_write('\n%s\n' %str(ffdcurl).replace(str(tmpurl2),str(tmpurl3)))
            status_write('\n2node or EXA detected, generating OOB_FFDC for %s and for %s' %(ffdcurl,ffdcurl2))
            ffdclist = [ffdcurl,ffdcurl2]
            
        else:
            #tmpvar = sys.argv[1].split('-')[0]
            #ffdclist = str(tmpvar)
            ffdcurl3 = sys.argv[1].split('-')[0]
            ffdclist = [ffdcurl3]
        status_write('\nffdclist:   %s' %str(ffdclist))
                
        ffdcurl = 'http://10.10.201.110/jeffMPHP/generateFFDC.php'
        for url in ffdclist:
            status_write('\nRunning command to generate FFDC via OOB on %s, please this can take up to 5 miutes....' %url)
            data = urllib.urlopen(ffdcurl+'?ip='+url).read()
            
            if 'fail' in str(data):
                status_write('\n%s' %str('<HR COLOR="RED" SIZE="10" width="90%" NOSHADE>'))
                status_write('\nOOB FFDC generation has finished, check the following for data:\n%s' %str('https://fvtnotifier.raleigh.ibm.com/logs/ffdc/data/'+url+'/'))
                status_write('\nFFDC should be located by IP of system and then by date/time')
                status_write('\nERROR Detected while generating OOB-FFDC!!\n%s' %str(data))
                status_write('%s\n' %str('<HR COLOR="RED" SIZE="10" width="90%" NOSHADE>'))
                status_write('\nTEST FAILED')
            else:
                status_write('\nOOB FFDC generation has finished, check the following for data:\n%s' %str('https://fvtnotifier.raleigh.ibm.com/logs/ffdc/data/'+url+'/'))
                status_write('\nFFDC should be located by IP of system and then by date/time')
    #end


    def retrievePackage(s, package):
        global destDir
        IMM = sys.argv[1].split('-')[0]
        #urlList = s.check4Multinode()
        for url in urlList:
            link = 'http://'+url+'/ffdc.tgz'
            destDir = flashDir+package.split('.')[0]+url.replace('.','')+'.tgz'
            ffdc_name = package.split('.')[0]+url.replace('.','')+'.tgz'
            status_write('\nDEBUG: Link:  %s\ndestDir:   %s\nffdc_name:  %s\n' %(link,destDir,ffdc_name))
            try:
                file = urllib.urlretrieve(link, destDir)
                if ffdc_name in os.listdir(flashDir):
                    status_write('\nLooks like we have ffcd:    %s\n' %ffdc_name)
                    log.notifierCopy(ffdc_name)
                    return 'pass'
                else:
                    status_write('\nCannot find %s in %s, wait/retry interval is 5 min...' %(ffdc_name,flashDir))
                    for range in (1,5):
                        time.sleep(60)
                        status_write('\nSlept for %s cycles' %range)
                    status_write('\nRetrying.....')
                    file = urllib.urlretrieve(link, destDir)
                    if ffdc_name in os.listdir(flashDir):
                        status_write('\nLooks like we have ffcd:    %s\n' %ffdc_name)
                        return 'pass'
                    else:
                        status_write('\nUnable to pull FFDC from IMM at: %s ' %url)
                        return 'fail'

            except Exception as e:
                if 'No route to host' in e:
                    status_write('\nUnable to pull FFDC after several attempts, this looks like there may be issue with lan over usb:\n%s' %e)
                    return 'fail'
                else:
                    status_write('Failed to pull FFDC....:\n%s' %e)
                    return 'fail'

    #end

    def getInfo(s, package):
        status_write('\nFlash bombed attempting FFDC vian in-band\n')
        #urlList = s.check4Multinode()
        tmpvar2 = s.runIPMICMD()
        if 'Fail' not in str(tmpvar2):
            tmpvar3 = s.retrievePackage(package)
            status_write('\n%s\n' %str(tmpvar3))
            if 'pass' in tmpvar3 :
                pass
            else:
                status_write('\nGenerating FFDC was a Failure, attempting OOB generation:\n%s\n' %tmpvar3)
                log.getFFDCOOB(package)
        else:
            status_write('\nGenerating FFDC was a Failure, attempting OOB generation:\n%s\n' %tmpvar2)
            log.getFFDCOOB(package)
    #end
    
    def rebootCheck(s):

        status_write('\nRunning reboot check')
        if os.path.isfile(flashDir+'removeme.txt'):
            #running for the second time.. flashes have completed
            status_write('\nWe found:%s%s starting vpd' %(flashDir,'removeme.txt'))
#            for url in urlList:
#                vpdrunner = vpdget.getVpd(url)
#                if vpdrunner != 'fail' :
#                    vpdget.processVpd(glCodeList)
#                    vpdget.getWEL(url)
#                    vpdget.clearWEL(url)
#                else:
#                    status_write('\nVPD verification has failed, goodbye.\n')
            log.goodbye()
           
        
        else:
            #running for the first time.. writing file
            #open(flashDir+'removeme.txt', 'w').write('Remove me!!!\n')
            status_write('\nWe did not find %s%s  continuing to flash'%(flashDir,'removeme.txt'))

    #end

    def systemReset(s):

        status_write('\nWriting remove file')
        try: open(flashDir+'removeme.txt', 'w').write('Remove me!!!\n')
        except Exception as e: status_write('\nFailed to write removefile:\n%s' %e)
        reboot()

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


    def notifierCopyTest(s,ffdctocopy):

#        if os.path.isdir(ffdctocopy):
#            try:
#                status_write('\nAttempting copy of %s to %s' %(ffdctocopy, failData+flashDir.replace('c:\\', '')))
#                shutil.copytree(str(ffdctocopy), str(failData+flashDir).replace('c:\\', ''))
#                #status_write('\nPlease see the following for  Flash / Script DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+sys.argv[1].replace('.', '-')+'_'+sys.argv[2])))
#                status_write('\nPlease see the following for  Flash / Script DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
#                status_write('\nOr:\n%s' %(str('http://qtester/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
#                return 'pass'
#            except Exception as e:
#                    status_write('\nCopy of failure data did not happen, you will need to get it manually..:\n%s\n' %e)
#                    return 'fail'
        status_write('\nRunning copy')
        if os.path.isdir(ffdctocopy):
            status_write('\nWe have a dir')
            files = os.listdir(ffdctocopy)
            for filetocopy in files:
                status_write('\nHere is the filetocopy from files')
                if os.path.isfile(filetocopy):
                    status_write('\nHere is filetocopy:    { %s }' %filetocopy)
                    ffdctocopy = filetocopy
                    try:
                        status_write('\nAttempting copy of %s to %s' %(str(flashDir+ffdctocopy), str(failData+ffdctocopy)))
                        shutil.copyfile(str(flashDir+ffdctocopy), str(failData+ffdctocopy))
                        #status_write('\nPlease see the following for FFDC FAIL DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+sys.argv[1].replace('.', '-')+'_'+sys.argv[2])))
                        status_write('\nPlease see the following for FFDC FAIL DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
                        status_write('\nOr:\n%s' %(str('https://qtester/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
                        return 'pass'
                    except Exception as e:
                        status_write('\nCopy of %s to %s has failed\n%s' %(flashDir+ffdctocopy, failData, e))
                    return 'fail'
                
                else:
                    if os.path.isdir(filetocopy):
                        status_write('\nHere is filetocopy:    { %s }' %filetocopy)
                        ffdctocopy = filetocopy
                        try:
                            status_write('\nAttempting copy of %s to %s' %(ffdctocopy, failData+flashDir.replace('c:\\', '')))
                            shutil.copytree(str(ffdctocopy), str(failData+flashDir).replace('c:\\', ''))
                            #status_write('\nPlease see the following for  Flash / Script DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+sys.argv[1].replace('.', '-')+'_'+sys.argv[2])))
                            status_write('\nPlease see the following for  Flash / Script DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
                            status_write('\nOr:\n%s' %(str('https://qtester/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
                            return 'pass'
                        except Exception as e:
                                status_write('\nCopy of failure data did not happen, you will need to get it manually..:\n%s\n' %e)
                                return 'fail'
        elif os.path.isfile(ffdctocopy):

            status_write('\nHere is ffdctocopy:    { %s }' %ffdctocopy)
            try:
                status_write('\nAttempting copy of %s to %s' %(str(flashDir+ffdctocopy), str(failData+ffdctocopy)))
                shutil.copyfile(str(flashDir+ffdctocopy), str(failData+ffdctocopy))
                #status_write('\nPlease see the following for FFDC FAIL DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+sys.argv[1].replace('.', '-')+'_'+sys.argv[2])))
                status_write('\nPlease see the following for FFDC FAIL DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
                status_write('\nOr:\n%s' %(str('http://qtester/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
                return 'pass'
            except Exception as e:
                status_write('\nCopy of %s to %s has failed\n%s' %(flashDir+ffdctocopy, failData, e))
                return 'fail'



        #status_write('\nPlease see the following for FFDC / FAIL / PASS DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
        #status_write('\nOr:\n%s' %(str('http://qtester/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))



    #end

    def goodbye(s):
        #running cleanup for script exit
        #looking in logs to determine pass fail
        passfail = open(flashDir+'flashlog.txt').readlines()
        faillist = []
        passlist = []
        for line in passfail:
            if 'failed' in line.lower():
                faillist.append(line)
            if 'passed' in line.lower():
                passlist.append(line)
     
        if os.path.isdir(mpxlogs):
                try:
                    shutil.copytree(mpxlogs, flashDir+syspath+'mpxlogs'+syspath)
                except Exception as e: status_write('\nCopy of MPx logs failed:\n%s' %e)


        status_write('\nAttempting copy of {%s}' %flashDir)
        output = log.notifierCopy(flashDir)
        status_write('\nOutput from copy:\n%s'  %output)
        if  output == 'pass':
            ##copy to notifier was a success
            try:
                shutil.rmtree(flashDir, ignore_errors=True)
            except Exception as e:
                status_write('\nFailed to remove %s:\n%s\nThis should be interesting....' %(flashDir,e))
        else:
            ##copy to notifier failed..
            status_write('\nCopy of %s to network share has failed see info in log for details\nDumping %s\n%s' %(flashDir,flashDir,output))
            try:
                shutil.rmtree(flashDir, ignore_errors=True)
            except Exception as e:
                status_write('\nFailed to remove %s:\n%s\nThis should be interesting....' %(flashDir,e))
                
        if 'lin' in sys.platform:
            var = os.popen('rm -vvf /root/.bashrc').read()
            status_write('\n%s\n' %var)
        else:
            var = os.popen("del /F /Q c:\\Documents and Settings\\Administrator \\Start Menu\\Programs\\Startup\\start.cmd").read()
            status_write('\n%s\n' %var)


        ##all working dir should now be gone..
        ##checking for pass/fail
        if len(faillist) != 0:
            status_write('\nWe have fails:\n%s\nTEST FAILED' %str(faillist))
        else:
            status_write('\nTEST PASSED')
        sys.exit()
        

    #end

    def mountLogs(s):
        #status_write('\nMounting Logs...\n')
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

    def getMnIp(s): #look for the number of local 169 ips for MN
        if 'linux' in sys.platform:
            ssh_ip = str(re.findall('\S*inet addr.*.', \
            os.popen('ifconfig eth0').read())).split()[1].split(':')[1]
        else:
            ssh_ip = str(re.findall('\d.*',\
            os.popen('ipconfig | find "IPv4 Address"')\
            .readlines()[0])).split(':')[1].strip("]'").lstrip(' ')
        return ssh_ip
    #end



class VpdGetInfo():


    def getWEL(s, url):
        status_write('\nGrabbing WEL at %s' %url)
        try:
            ip = url
            cel = telnetlib.Telnet(ip)
            #cel.set_debuglevel(9)
            status_write('\nSending login')
            cel.read_until('login :',30)
            cel.write('USERID'+'\r\n')
            cel.read_until('Password:',30)
            status_write('\nSending pssword')
            cel.write('PASSW0RD'+'\r\n')
            info = ''
            #START READ LOOP
            status_write('\nCurrent time before READ is:  {%s}' %time.ctime())
            while True:
                cellInfo = cel.read_until('system>')
                cel.write('readlog'+'\r\n')
                if cellInfo not in info:
                    info = info+cellInfo
                else: break
            status_write('\nCurrent time after READ is:  {%s}' %time.ctime())
            cel.read_until('system>',30)
            cel.write('exit'+'\r\n')
            status_write('\n#'*100)
            info.strip('system>readlog')
            status_write('\nCEL:\n%s' % str(info))
            status_write('\n#'*100)
            open(flashDir+'WELData.log', 'w').write(str(info))
            return 'pass'
        except Exception as e:
            return 'fail\n%s' %e


    #end

    def clearWEL(s, url):
        status_write('\nClearing WEL')
        try:
            ip = url
            cel = telnetlib.Telnet(ip)
            #cel.set_debuglevel(9)
            status_write('\nSending login')
            cel.read_until('login :', 30)
            cel.write('USERID'+'\r\n')
            status_write('\nSending pssword')
            cel.read_until('Password:',30)
            cel.write('PASSW0RD'+'\r\n')
            cel.read_until('system>',30)
            status_write('\nSending clear')
            cel.write('clearlog'+'\r\n')
            cel.read_until('system>',60)
            cel.write('exit'+'\r\n')
            return 'pass'
        except Exception as e:
            return 'fail\n%s' %e
    #end

    def getVpd(s, url):
        global vpdDataInfo

        try:
            host = url
            userid = 'USERID'
            passwd = 'PASSW0RD'

            status_write('\nConnecting to: %s' %host)
            tn = telnetlib.Telnet(host)
            #tn.set_debuglevel(9)
            status_write('\nSending login')
            tn.read_until(':',30)
            tn.write(userid+'\n')
            status_write('\nSending pssword')
            tn.read_until(':,30')
            tn.write(passwd+'\n')
            tn.read_until('>', 10)
#            status_write('\nsending command')
#            tn.write('vpd sys\n')
#            var1 = tn.read_until('>',60)
#            if len(var1) > 0:
#                status_write('\n%s\n' %var1)
#            else:
#                status_write('\nUnable to get vpd....\n%s' %var1)
            #print 'getting vpd2'
            tn.write('vpd fw\n')
            vpdDataInfo = tn.read_until('>', 120)
            if len(vpdDataInfo) > 0:
                status_write('\n%s\n' %vpdDataInfo)
                return str(vpdDataInfo)
            else:
                status_write('\nUnable to get vpd\n%s' %vpdDataInfo)
                return 'fail'
            tn.write('exit\n')
            status_write(str(tn.read_all()))
        except Exception as e:
            return 'fail\n%s' %e

    #end

    def processVpd(s, datatoprocess):

        status_write('\nProcessing VPD info\n')
        vpdList = glCodeList
        vpdFile = 'flashlog.txt'

        for vpdcheck in vpdList:
            status_write(str('\n%s\n' %vpdcheck[1]))
            if vpdcheck[1].lower() not in str(datatoprocess).lower():
                status_write('\nLooking for %s, it was not found ERROR!!' %vpdcheck[1])
                open(flashDir+vpdFile, 'a').write('\nVPD check for %s fails' %vpdcheck[1])
            else:
                status_write('\nLooking for %s, it was found Success!!!' %vpdcheck[1])
                open(flashDir+vpdFile, 'a').write('\nVPD check for %s is a pass' %vpdcheck[1])
        #end
    #end


def main():
    global codeLevel
    global lin
    global win
    global log
    global dmi
    global vpdget
    global glCodeList
    global urlList
    global sysarch
    global vmCheck
    global mpxpath
    global mpxscript
    global failDir
    global soe
    global stateis

    dmi = DMIDATA()
    lin   = Linux()
    win   = Windows()
    code  = Code()
    log = Log()
    vpdget = VpdGetInfo()

    sysarch = platform.architecture()
    mount_code_dir()
    status_write('\nJust mounted code dir')
    log.mountLogs()
    codeList = []
    newList = []
    soe = 'no'

    log.superGlobal()
    open(locallog, 'a').write('\nHere is the local flash logfile....:')

    dirList = [flashDir,failData,codeDir]
    for dir in dirList:
        output = log.dirCreator(dir)
        if output == 'pass':
            status_write('\nCreation of %s was a success' %dir)
        elif output == 'exist':
            status_write('\n%s    already exists' %dir)
        elif 'fail' in output:
            status_write('\nCreation of %s has bombed\n%s\n' %(dir,output))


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
                urlList = ['169.254.95.118','169.254.96.118']
                stateis = 'exa'

    for item in newList:
        if 'vmcheck' in item:
            vmRemove = newList.index(item)
            newList.pop(int(vmRemove))

        else:
            vmCheck = 'pass'

    for stress in newList:
        if 'flashstress' in stress:
            stressRemove = newList.index(stress)
            newList.pop(int(stressRemove))
            if 'yes' in stress[1]:
                mpxscript = 'flashstress.mpx'
                status_write('\nMPx script is:\n%s' %mpxscript)
                #MPxCnC().start()
            else:
                mpxscript = stress.split('=')[1]
                status_write('\nMPx script is:\n%s' %mpxscript)
                #MPxCnC().start()

    for stoponerror in newList:
        if 'stoponerror' in stoponerror:
            soeRemove = newList.index(stress)
            newList.pop(int(soeRemove))
            if 'yes' in stoponerror[1]:
                soe = 'yes'
                status_write('\nEnabling stop_on_error')
            else:
                soe = 'no'
                status_write('\nDisabling stop_on_error')

    glCodeList = newList

    log.rebootCheck()

    if 'vmware' in vmvar.lower():
        vmCheck = 'yes'
        status_write('\nSleeping to allow VMWare to "settle"......')
        time.sleep(1*60)
        status_write('\nSlept for 1 minute')
        time.sleep(1*60)
        status_write('\nSlept for 2 minutes')
        time.sleep(1*60)
        status_write('\nSlept for 3 minutes')
        status_write('\nFinished sleeping....')
    else:
        vmCheck = 'pass'


    if stateis == 'dontrun':
        status_write('\nLooks like we have single node\n')
    elif stateis == 'exa':
        #since we have an exa system we need to check for both mechaking and 2node, call function with vars
        status_write('\nChecking multinode portion of EXA')
        log.check4system('multinode')
        ##need to define urlList as syslist for 2node
        status_write('\nChecking mechaking portion of EXA')
        log.check4system('exa')
    else:
        log.check4system(stateis)

    output = log.newListFixer(newList)
    if 'Pass' in str(output):
        pass
    elif 'Fail' in str(output):
        status_write('\nThere seem to be errors in the code levels, will attempt to run, please double cehck\n%s\n' %str(output))

    status_write('\nFlashing the following levels:\n%s\n' %str(newList))

    for item in newList:
        codeLevel = item[1]
        if 'lin' in sys.platform:
            status_write('\nChecking locally in {%s} for codelevel: %s' %((codeDir,codeLevel)))
            flashFile = code.parseCodeDir(lin.defSearchCmd(codeDir, codeLevel))
            if flashFile == None:
                status_write('\nCould not find code on local server looking on netshare\n')
                flashFile = code.parseCodeDir(lin.defSearchCmd('/mnt/server/', codeLevel))
                code.grab(flashFile)
            status_write('\nExecuting flash...')
            flashOut = lin.runFlash(flashFile)
        else:
            status_write('\nChecking locally in {%s} for codelevel: %s' %((codeDir,codeLevel)))
            flashFile = code.parseCodeDir(win.defSearchCmdPDSA(codeDir, codeLevel))
            if flashFile == None:
                status_write('\nCould not find code on local server looking on netshare\n')
                flashFile = code.parseCodeDir(win.defSearchCmdPDSA('l:', codeLevel))
                code.grab(flashFile)
            status_write('\nExecuting flash...')
            flashOut = win.runIflash(flashFile)
    data = 'finished'
    log.systemReset()


if __name__ == "__main__":
    main()