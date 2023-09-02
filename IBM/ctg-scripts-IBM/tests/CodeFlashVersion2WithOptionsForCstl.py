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
from subprocess import Popen,PIPE
from kickstart_script import status_write,reboot,mount_code_dir
#TEST PASSED
#TEST FAILED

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
            shutil.copy(mount_code_dir()+codeFile,dir)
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
        
        if 'g0e' in codeLevel.lower():
            return 'dmidecode | grep -i version: | grep -'  #uefi
        if 'yuoo' in codeLevel.lower():
            return 'dmidecode | grep -i management | grep -' #imm
        if 'g0u' in codeLevel.lower():
            return 'dmidecode | grep -i fpga | grep -' #fpga
        if 'dsy' in codeLevel.lower():
             return 'dmidecode | grep -i dsa | grep -' #dsa
        if 'cpu' in codeLevel.lower():
             return 'dmidecode | grep -i cpu' #cpu
    #end

    def runFlash(s,package):
        #log.stopCheck('stop.now')
        status_write('\n'+time.ctime())

        if 'yuoo' in package:
            errorlist = flashDir+'immerrorlist.txt'

        if 'g0ud' in package or 'hiud' in package or 'mlud' in package:
            errorlist = flashDir+'fpgaerrorlist.txt'

        if 'g0e' in package or 'hie' in package or 'mle' in package or 'p9e' in package:
            errorlist = flashDir+'uefierrorlist.txt'

        if 'dsyt' in package:
            errorlist = flashDir+'dsaerrorlist.txt'




        cmd = dir+package+' -s'

        returnCode,output = commands.getstatusoutput(cmd)
        outReader = str(returnCode)+'\n'+str(output)
        if returnCode != 0 or 'error flashing firmware' in output.lower():
            status_write('\nFlash of %s seems to have failed..\nRETURN-CODE: %s\n' %(package, outReader))
            open(loopDir+'failloop%s.txt' %loop, 'a').write('\nFlash of %s seems to have failed..\n\n%s\n' %(package,outReader))
            open(flashDir+'masterErrorList.txt', 'a').write('\n##ERROR##\n%s'%outReader)
            open(errorlist, 'a').write('\n##ERROR##\n%s' %str(outReader))
            log.loopChecker('Flash of %s failed\n' %package)

            if vmCheck == 'yes':
                log.getVmwareInfo(package)
            log.getInfo(package)
            return 'failed'


        else:
            status_write('\nFlash of %s completed successfully...\nRETURN-CODE:\n%s\n' %(package,outReader))
            open(loopDir+'passloop%s.txt' %loop, 'a').write('\nFlash of %s seems to have passed..\n\n%s\n' %(package,outReader))
            log.loopChecker('Flash of %s passed\n' %package)
            return 'pass'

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
        
        if 'g0e' in codeLevel.lower():
            return 'c:\\dmidecode | find "Version:" | find "-"' #uefi
        if 'yuoo' in codeLevel.lower():
            return 'c:\\dmidecode | find "Management"' #imm
        if 'g0u' in codeLevel.lower():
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
                shutil.copytree('c:\\UXLOG\\', flashDir+'loop%s\\%s' %(loop, str(package.srtrip('.exe'))))
            except Exception as e:
                status_write('\nfailed to copy uxlog to %sloop%s:\n%s\n' %(flashDir, loop, e))
                #os.system('del /F /Q c:\\UXLOG\\') #remove previous uxlog files
        if os.path.exists('c:\\IBM_Support\\'):
            try:
                shutil.copytree('c:\\IBM_Support\\', flashDir+'loop%s\\%s' %(loop, str(package.strip('.exe'))))
            except Exception as e:
                status_write('\nfailed to copy ibm_support to %sloop%s:\n%s\n' %(flashDir, loop, e))
                #try: os.system('del /F /Q c:\\IBM_Support\\')
                #except Exception as e: status_write(str(e))
    #end


    def runFlash(s,package):
        #log.stopCheck('stop.now')
        s.clearUxlog(package)
        status_write('\n%s\n' %time.ctime())
        status_write('\nrunning runFlash...\n')

        if 'yuoo' in package:
            errorlist = flashDir+'immerrorlist.txt'

        if 'g0ud' in package:
            errorlist = flashDir+'uefierrorlist.txt'

        if 'g0e' in package:
            errorlist = flashDir+'fpgaerrorlist.txt'

        if 'dsyt' in package:
            errorlist = flashDir+'dsaerrorlist.txt'



        cmd = dir+package+' -s'
        flashRun = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
        output, error = flashRun.communicate()
        flashRun.wait()
        outReader = str(output)+'\n'+str(error)
        
        reason = s.uxlogFile()
        if "ReturnCode=0" not in reason or "error flashing firmware" in outReader.lower():
            status_write('\nFlash of %s seems to have failed..RETURN-CODE:\n######here is output######:\n%s\n' %(package, str(outReader)))
            open(loopDir+'failloop%s.txt' %loop, 'a').write('\nFlash of %s seems to have failed..\n\n%s\n' %(package, str(outReader)))
            open(flashDir+'masterErrorList.txt', 'a').write('\n##ERROR##\n%s'%outReader)
            open(errorlist, 'a').write('\n##ERROR##\n%s' %str(outReader))
            log.loopChecker('Flash of %s failed\n' %package)
            log.getInfo(package)
            return 'failed'
        else:
            status_write('\nFlash of %s seems to have been successfull..RETURN-CODE:\n######here is output######:\n%s\n' %(package, str(outReader)))
            open(loopDir+'passloop%s.txt' %loop, 'a').write('\nFlash of %s seems to have passed..\n\n%s\n' %(package, str(outReader)))
            log.loopChecker('Flash of %s passed\n' %package)
            return 'pass'
    #end



    def runIflash(s,package):
        #log.stopCheck('stop.now')
        status_write('\n'+time.ctime())
        winDir = '%sloop%s\\%s\\' %(flashDir,str(loop), str(package).strip('.exe'))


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

            cmd = dir+package+' -x %s' %winDir
            extract = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
            extractError, extractOutput = extract.communicate()
            extract.wait()
            if os.path.isdir(winDir) == True: status_write('\nExtraction to:  %s   was a success..\n'%winDir)

            if '64' in str(sysarch):
                iflash = 'iflash64.exe'
            else: iflash = 'iflash.exe'

            files = os.listdir(winDir)
            for file in files:
                if 'upd' in file:
                    updFile = file

            cmd2 = '%s%s --package %s%s --force' %(str(winDir),str(iflash),str(winDir),str(updFile))
            #status_write('\nRunning:    %s\n' %str(cmd2))
            #cmd2 = '%s%s --package *.upd >> outputFile.txt' %(winDir, iflash)
            flashRun = Popen(cmd2,stderr=PIPE,stdout=PIPE,shell=True)
            output, error = flashRun.communicate()
            flashRun.wait()
            outReader = output+'\nRETCODE:    '+error

            #status_write('\n***First attempt for outReader and error:\n%s\n%s\n' %(outReader))
            #status_write('\n###    SECOND  attempt for outReader and error:\n%s\n%s\n' %(outReader))

            #utReader = open(winDir+'outputFile.txt', 'r').read()

            if "error flashing firmware" in outReader.lower():
                status_write('\nFlash of %s seems to have failed..RETURN-CODE:\n######here is outReader######:\n%s\n' %(package, str(outReader)))
                open(loopDir+'failloop%s.txt' %loop, 'a').write('\nFlash of %s seems to have failed..\n\n%s\n' %(package,str(outReader)))
                open(flashDir+'masterErrorList.txt', 'a').write('\n##ERROR##\n%s'% str(outReader))
                open(errorlist, 'a').write('\n##ERROR##\n%s' %str(outReader))
                log.loopChecker('Flash of %s failed\n' %package)
                log.getInfo(package)
                return 'failed'
            else:

                status_write('\nFlash of %s completed successfully...RETURN-CODE:\n######here is outReader######:\n%s\n' %(package, str(outReader)))
                open(loopDir+'passloop%s.txt' %loop, 'a').write('\nFlash of %s seems to have passed..\n\n%s\n' %(package, str(outReader)))
                log.loopChecker('Flash of %s passed\n' %package)
                return 'pass'
        try:
            status_write('\nattmpting removal of: %s' %winDir)
            shutil.rmtree(winDir)
        except Exception as e:
            status_write('attempted to remove\n%s\nfailed, please remove manaully or disk usage may be at issue..:\n%s\n' %(winDir, e))
    #end


#end

class Log():

    def startIPMI(s):
        x = 0
        while x <3:
            returnCode,output = commands.\
            getstatusoutput('/etc/init.d/ipmi start')

            status_write(str(output))
            if returnCode != 0: x+=1
            else: break

        if x == 3:
            status_write('\nCould not start ipmi interface '\
            +'after 3 attempts please check what little output '\
            +'was provided from flash package\n')
            return 'failed to start'
    #end

    def runIPMICMD(s):
        for url in urlList:
            cmd = 'ipmitool -v -H '+url+' -U USERID '\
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
            status_write('\nHere is the output from ipmitool:\n%s\nsleeping for 4min.......\n' %str(allOut))
            time.sleep(4*60)
    #end

    def check4Multinode(s):
        if 'lin' in sys.platform:
            cmd = 'dmidecode'
        else: cmd = 'dmidecode | find /I "cpu"'
        if len(re.findall('\S*CPU.*',os.popen(cmd).read()))-1 > 4:
            status_write('\nDetected Multinode...')
            return ['169.254.95.118','169.254.96.118']
        else: return ['169.254.95.118']
    #end

    def DisplayFMLog(s,path):
        try:
            fmOutput = open(path+'fm.log').read()
            return fmOutput
        except Exception as e: status_write('\n%s\nFMLog failed\n' % str(e))
    #end

    def openFMTar(s,urlList):
        inc = 1
        for url in urlList:
            url = url.replace('.','')
            if 'linux' in sys.platform:
                if os.path.isdir('/var/'):os.system('rm -rf /var/')
                cmd = 'tar -zxvf fmpackage'+url+'.tgz'
                returnCode, output = commands.getstatusoutput(cmd)
                if returnCode != 0:
                    status_write('\nFailed to extract '\
                    +'package. Output:\n%s' % output)
                path = os.getcwd()+'/var/imm_dump/tmp/'
            else:
                try:
                    if os.path.isdir('c:\\ffdc\\')==False:os.mkdir('c:\\ffdc\\')
                    else: os.system('del /F /Q c:\\ffdc\\')
                    shutil.copy('c:\\fmpackage'+url+'.tgz','c:\\ffdc\\')
                    os.popen('c:\\7zip\\7z.exe x -oc:\\ffdc\\ c:\\ffdc\\fmpackage'+url+'.tgz')
                    os.popen('c:\\7zip\\7z.exe x -oc:\\ffdc\\ c:\\ffdc\\fmpackage'+url+'.tar')
                except Exception as e:
                    status_write('\nFailed to extract '\
                    +'package. Output:%s\n' % str(e))
                path = 'c:\\ffdc\\var\\imm_dump\\tmp\\'
            s.writeContents(s.DisplayFMLog(path),inc)
            inc +=1
    #end


    def writeContents(s,data, inc):
        status_write('\nOutput from flash manager:\n%s\n' % str(data))
    #end

    def retrievePackage(s, package):
        x = 0
        IMM = sys.argv[1].split('-')[0]
        #urlList = s.check4Multinode()
        for url in urlList:
            link = 'http://'+url+'/ffdc.tgz'
            destDir = loopDir+package.split('.')[0]+url.replace('.','')+'.tgz'
            while x < 3:
                try:
                    file = urllib.urlretrieve(link, destDir)
                    status_write('\nLooks like we have ffcd:    %s\n' %destDir)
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

    def copyToArchive(s,urlList):
        if 'lin' in sys.platform:
            path = '/mnt/status/flashPackageArchive/'
            dir1 = loopDir
        else:
            path = 's:\\flashPackageArchive\\'
            dir1 = '%s\\ffdc\\' %loopDir

        try:
            newName = sys.argv[1].split('-')[0]+'-'\
            +sys.argv[2]+'-'+time.ctime()+'fmpackage.tgz'
            os.rename(dir1+'fmpackage.tgz',dir+newName)
            shutil.copy(dir1+newName,path)
            os.rename(dir+newName,dir1+'fmpackage.tgz')
        except Exception as e: status_write('\n%sfmpackage copy failed' %str(e))
    #end

    def getInfo(s, package):
        status_write('\nflash bombed...'\
        +'trying to get more info..please wait\n')
        #urlList = s.check4Multinode()
        s.runIPMICMD()
        s.retrievePackage(package)
        #s.copyToArchive(urlList)
        #s.openFMTar(urlList)
    #end


    def loopChecker(s,data):
        if data == 'finished':
            s.loopWrite(loopDir+'loopcounter.txt')
        else:
            open(loopDir+'loopcounter.txt', 'a').write(data)
            open(flashDir+'loopcounter.txt', 'a').write(data)

    #end

    def loopWrite(s, data):
        tempList1 = []
        tempList2 = []
        if os.path. isfile(data):
            errorNum = open(data).readlines()
            errorType = []
            passType = []
            for line in errorNum:
                #status_write('\n\nhere is line\n%s\n' %line)
                line = line.strip('\n')
                if 'fail' in line:
                    try:
                        errorType.append(line.split(' ')[2])
                        #status_write('\nappending:      %s    to errorType' %(line.split(' ')[2]))
                    except Exception as e:
                        status_write('#'*100)
                        status_write('\nappend to errorType failed:\n%s\n' %e)
                if 'pass' in line:
                    try:
                        passType.append(line.split(' ')[2])
                        #status_write('\nappending:      %s    to passType' %(line.split(' ')[2]))
                    except Exception as e:
                        status_write('#'*100)
                        status_write('\nappend to passType failed:\n%s\n' %e)


            #status_write('\nerrorType:\n%s\npassType:\n%s\n' %(str(errorType), str(passType)))

        status_write('\n-----------------------------------------------')
        status_write('\nResults for loop %s:\n' %loop)
        status_write('\n-----------------------------------------------')
        
        if len(errorType) == 0:
            status_write('\n####  Loop was a SUCCESS!!!!:')
            open(flashDir+'loopTally.txt', 'a').write('\nLoop %s passed\n' %loop)

            status_write('\n\nThe following packages flashed succesfuly:')
            for item in passType:
                status_write('\n%s\n' %item)
        
        if len(errorType) !=0:
            status_write('\n####  Loop has BOMBED:')
            open(flashDir+'loopTally.txt', 'a').write('\nLoop %s failed\n' %loop)
            status_write('\n\nThe following packages failed to flash:')
            for item in errorType:
                status_write('\n%s\n' %item)

            #write out pass data as well even though loop failed we want data for any passes
            if len(passType) !=0:
                status_write('\n\nThe following packages flashed succesfuly:')
                for item in passType:
                    status_write('\n%s\n' %item)
            else: status_write('\nDoesnt seem to be any pass data...\n')

    #end

    def rebootCheck(s):
        global loop
        global loopDir
        looper = 'numofloops.txt'

        open(flashDir+looper, 'a').write('loop\n')
        loopy = open(flashDir+looper).readlines()
        loopList = []
        for item in loopy:
            if 'loop' in item:
                loopList.append(item)
        #loop = len(open(flashDir+looper).readlines())
        loop = len(loopList)
        status_write('#'*100)
        status_write('\n')
        status_write('  This is loop:    %s' %loop)
        status_write('\n')
        status_write('#'*100)
        if os.path.isdir(flashDir+'loop%s' %loop):
            status_write(flashDir+'loop%s     appears to exist' %loop)
        else:
            try:
                os.mkdir(flashDir+'loop%s' %loop)
            except Exception as e: status_write('creation of %s has botched..\n\nTEST FAILED' %e)

        if 'lin' in sys.platform:
            loopDir = flashDir+'loop%s/' %loop
        else:
            loopDir = flashDir+'loop%s\\' %loop
            
        open(loopDir+'passloop%s.txt' %loop, 'w').write('Passes for Loop: %s' %loop)
        open(loopDir+'failloop%s.txt' %loop, 'w').write('Fails for Loop: %s' %loop)

    #end

    def stopCheck(s, yesNo):

        status_write('\nchecking for stop/loop data..\n')
        if 'stop.now' in yesNo:

            stopcheck = os.listdir(stopDir)
            #status_write('\nrunning stopCheck\n')
            if 'stop.now' not in stopcheck:
                status_write('\nstop.now has not been found, continuing..\n')
            else:
                ##need to stop script and send loop totals
                status_write('\n##########\n##########\nSTOP.NOW HAS BEEN FOUND EXITING\n##########\n##########\n')
                log.loopChecker('finished')
                log.loopTotals(flashDir+'loopcounter.txt')

                log.enderLog()
                status_write('\ngoodbye...\n\nTEST PASSED')
        elif 'exit' in yesNo:
            status_write('\nlooks like we reached the end loop..\n')
            log.loopChecker('finished')
            log.loopTotals(flashDir+'loopcounter.txt')
            log.enderLog()
            status_write('goobye....\n\nTEST PASSED')

    #end

    def systemReset(s):

#        log.manageStartup()
#        if 'linux' in sys.platform:
#            status_write('\n####REBOOT####\n')
#            os.popen('reboot')
#        else:
#            status_write('\n####REBOOT####\n')
#            os.popen('shutdown -r -t 1')
        status_write('\n####REBOOT####\n')
        reboot()
    #end

    def loopTotals(s, data):

        designator = '\n============================================================'
        designator2 = '\n-----------------------------------------------------------'
        status_write(designator)
        status_write('\nAttempting to gather flash totals for all completed loops...')
        status_write(designator)
        tempList1 = []
        tempList2 = []
        if os.path.isfile(data):
            errorNum = open(data).readlines()
            errorType = []
            passType = []
            errorCount = len(errorType)
            passCount = len(passType)
            for line in errorNum:
                #status_write('\n\nhere is line\n%s\n' %line)
                line = line.strip('\n')
                if 'fail' in line:
                    try:
                        errorType.append(line.split(' ')[2])
                        #status_write('\nappending:      %s' %(line.split(' ')[2]))
                    except Exception as e:
                        #status_write('#'*100)
                        status_write('\nappend to errorType failed:\n%s\n' %e)
                else: pass
                if 'pass' in line:
                    try:
                        passType.append(line.split(' ')[2])
                        #status_write('\nappending:      %s' %(line.split(' ')[2]))
                    except Exception as e:
                        #status_write('#'*100)
                        status_write('\nappend to errorType failed:\n%s\n' %e)

#            for error in errorType:
#                if errorType.count(error) >= 1:
#                    if error not in tempList1:
#                        tempList1.append(error)
#
#            for pass1 in passType:
#                if errorType.count(pass1) >= 1:
#                    if pass1 not in tempList2:
#                        tempList2.append(pass1)


        loopPassCount =  []
        loopFailCount = []

        for line in open(flashDir+'loopTally.txt', 'r').readlines():
            if 'pass' in line:
                #status_write('\nappending pass:\n%s' %line)
                loopPassCount.append(line)
            if 'fail' in line:
                #status_write('\nappending fail:\n%s' %line)
                loopFailCount.append(line)

        status_write('\nOut of a total of %s loops:\n%s have passed with a %s pass ratio\n%s have failed with a %s fail ratio' %(loop,len(loopPassCount),(float((len(loopPassCount))/float(loop))*100), len(loopFailCount),(float(len(loopFailCount))/float(loop)*100)))


#        if len(tempList2) !=0:
#            status_write('\n\nPass data for all completed loops:')
#            for item in glCodeList:
#                codeLevel = item[1]
#                status_write('\n%s:    %s' %(item[0], str(passType).count(codeLevel)))
#
#        if len(tempList1) !=0:
#            status_write('\n\nFail data for all completed loops')
#            for item in glCodeList:
#                codeLevel = item[1]
#                status_write('\n%s:    %s' %(item[0], str(errorType).count(codeLevel)))

        for item in glCodeList:
            codeLevel = item[1]
            #status_write('\n%s\n' %codeLevel)
            #status_write('\n%s\n\n%s\n' %(str(errorType), str(passType)))
            #status_write('\nPass/Fail data:\n%s:     %s/%s\n' %(item[0],str(passType).count(codeLevel), str(errorType).count(codeLevel)))
            status_write('\nPass/Total data:\n%s:     %s/%s\n' %(item[0],str(passType).count(codeLevel), str(errorNum).count(codeLevel)))
        
#        if os.path.isfile(flashDir+'masterErrorList.txt'):
#
#            status_write('\nCount of failures by type:\n')
#
#            var = open(flashDir+'masterErrorList.txt').read().split('##ERROR##')
#
#            if os.path.isfile(flashDir+'immerrorlist.txt'):
#                file = open(flashDir+'immerrorlist.txt', 'r').read().replace('\n', ' ')
#                immerr = len(file.split('##ERROR##'))
#
#                if immerr !=0:
#                    status_write('\n%s\nThere were %s IMM FLASH Failures%s' %(designator,immerr,designator))
#                    for item in open(flashDir+'immerrorlist.txt', 'r').read().split('##ERROR##'):
#                        status_write('%s\nThe following error occoured %s times:\n%s\n' %(designator2,str(var.count(item)), str(item)))
#            else:
#                status_write('%s\nLooks like there were no IMM fails!!!\n' %str(designator))
#
#
#
#            if os.path.isfile(flashDir+'uefierrorlist.txt'):
#                file2 = open(flashDir+'uefierrorlist.txt', 'r').read().replace('\n', ' ')
#                uefierr = len(file2.split('##ERROR##'))
#
#                if uefierr !=0:
#                    status_write('\n%s\nThere were %s uEFI FLASH Failures%s' %(designator,uefierr,designator))
#                    for item in open(flashDir+'uefierrorlist.txt', 'r').read().split('##ERROR##'):
#                        status_write('%s\nThe following error occoured %s times:\n%s\n' %(designator2,str(var.count(item)), str(item)))
#            else:
#                status_write('%s\nLooks like there were no uEFI fails!!!\n' %str(designator))
#
#
#            if os.path.isfile(flashDir+'fpgaerrorlist.txt'):
#                file3 = open(flashDir+'fpgaerrorlist.txt', 'r').read().replace('\n', ' ')
#                fpgaerr = len(file3.split('##ERROR##'))
#
#                if fpgaerr !=0:
#                    status_write('\n%s\nThere were %s FPGA FLASH Failures%s' %(designator,fpgaerr,designator))
#                    for item in open(flashDir+'fpgaerrorlist.txt', 'r').read().split('##ERROR##'):
#                        status_write('%s\nThe following error occoured %s times:\n%s\n' %(designator2,str(var.count(item)), str(item)))
#            else:
#                status_write('%s\nLooks like there were no FPGA fails!!!\n' %str(designator))
#
#
#            if os.path.isfile(flashDir+'dsaerrorlist.txt'):
#                file4 = open(flashDir+'dsaerrorlist.txt', 'r').read().replace('\n', ' ')
#                dsaerr = len(file4.split('##ERROR##'))
#
#                if dsaerr !=0:
#                    status_write('\n%s\nThere were %s DSA FLASH Failures%s' %(designator,dsaerr,designator))
#                    for item in open(flashDir+'dsaerrorlist.txt', 'r').read().split('##ERROR##'):
#                        status_write('%s\nThe following error occoured %s times:\n%s\n' %(designator2,str(var.count(item)), str(item)))
#            else:
#                status_write('%s\nLooks like there were no DSA fails!!!\n' %str(designator))

        status_write('\nFinished gathering all flash stats....\n')
    #end

    def mountWFvtwiki(s):
        status_write('\nmounting stop share\n')
        if 'linux' in sys.platform:
            if os.path.isdir('/mnt/STOP/'): pass
            else: os.mkdir('/mnt/STOP')
            if os.path.ismount('/mnt/STOP/'): pass
            else:
                os.popen('mount -rw 10.10.201.136:/mnt/backup/fvtscripts/flashProject/ /mnt/STOP/')

        else:
            if os.path.isdir('f:\\'): pass
            else:
                x = 0
                while x < 3:
                    try:
                        os.system('net use f: \\\\10.10.201.136\\flashProject')
                        status_write('\nnet use command was a success..\n')
                        break
                    except Exception as e:
                        status_write('\nattempt to mount flash/stop share failed: %s\nerror:\n' %(str(x),e))
                        x +=1
                        time.sleep(15)
                        status_write('\nsleeping\n')

                    if x ==3:
                        status_write('\nTired to mount flash/stop 3x with fails..unable to continue..\nTEST FAILED')
                        break
    #end

    def check4LoopStopper(s, stopLoop):

        if os.path.isfile(flashDir+('loopStopper.txt')):
            for item in open(flashDir+'loopStopper.txt', 'r').readlines():
                #status_write('\ncheck4loopstopper:    %s' %item)
                if 'end' in item:
                    #status_write('\n%s\n' %item)
                    endLoop = item.split(':')[1]
                    status_write('\nloop:    %s    endloop:    %s\n' %(loop,endLoop))
                    if int(loop) >= int(endLoop):
                        status_write('\nreached the end...running exit\n')
                        try:
                            os.remove(flashDir+'loopStopper.txt')
                        except Exception as e:
                            status_write('\nfailed to remove file:\n%s' %e)
                            try:
                                os.renames(flashDir+'loopStopper.txt', flashDir+'loopStopperRENAMED.old')
                            except Exception as e:
                                status_write('\nattempted to rename, also failed..giving up..:\n%s' %e)
                        log.stopCheck('exit')

        else:
            open(flashDir+'loopStopper.txt', 'w').write('\nloop: %s\nend: %s' %(loop, int(loop)+int(stopLoop)))
            status_write('\nWriting stoploop:\nloop: %s\nend: %s' %(loop, int(loop)+int(stopLoop)))
            
    #end

    def sanitariumError(s, flashdata):
        
        #error list for error check
        errorList = ['0:Good - normal',
                        '1:problem with a cmd line parm',
                        '3:Failed to connect to the IMM',
                        '4:Failed to transfer a file',
                        '5:Failed in an updating step',
                        '10:problem with a software interface used by the program',
                        '15:problem with a hardware resource',
                        '20:problem with data',
                        '25:program internal error',
                        '171:Failed version check',
                        '200:User input indicated that they wished to abort the operation']
        
        errorData = ['Error flashing firmware']
    #end

    def startFromScratch(s):

        try:
            shutil.copytree(flashDir, stopDir+'flashData--BACKUP-FROM-PREVIOUS')
            status_write('\nCopy of \n%s\nto\n%s was a success, please see:\n%s\n' %(flashDir,stopDir+'flashData--BACKUP-FROM-PREVIOUS',str('http://fvtwiki/flashProject/'+sys.argv[1].replace('.', '-')+'-'+sys.argv[2])))


            try:
                shutil.rmtree(flashDir)
            except Exception as e:
                status_write('\nRmtree of %s has failed\n' %flashDir)
                try:
                    os.renames(flashDir, flashDir+'BACKUP')
                except Exception as e:
                    status_write('\nRename os %s has failed, numbers will most likely be screwed up check manaully..\n' %flashDir)

        except Exception as e:
            status_write('\nmove of loop data to server failed:\n%s' %e)
            status_write('\nTEST FAILED')

        if os.path.isdir(flashDir):
            status_write('\nflashDir exists.\n')
            open(flashDir+'dontrunfromscratch.txt', 'w').write('\ndont run\n')
        else:
            try:
                os.mkdir(flashDir)
                open(flashDir+'dontrunfromscratch.txt', 'w').write('\ndont run\n')
            except Exception as e:
                status_write('creation of flashDir bombed..:\n%s' %e)
#end


    def enderLog(s):

        try:
            shutil.copytree(flashDir, stopDir+'flashData')
            status_write('\nCopy of \n%s\nto\n%s was a success, please see:\n%s\n' %(flashDir,stopDir+'flashData',str('http://fvtwiki/flashProject/'+sys.argv[1].replace('.', '-')+'-'+sys.argv[2])))

            try:
                shutil.rmtree(flashDir)
            except Exception as e:
                status_write('\nRmtree of %s has failed\n' %flashDir)
                try:
                    os.renames(flashDir, flashDir+'BACKUP')
                except Exception as e:
                    status_write('\nRename os %s has failed, numbers will most likely be screwed up check manaully..\n' %flashDir)

        except Exception as e:
            status_write('\nmove of loop data to server failed:\n%s' %e)
    #end

    def getVmwareInfo(s, package):
        status_write('\nRetrieving additional OS data...\n')
        packVar = package.split('_')
        if 'dsa' in packVar:
            codeType = 'OsData-'+packVar[4]
            osdata = loopDir+codeType
        else:
            codeType = 'OsData-'+packVar[3]
            osdata = loopDir+codeType
        status_write('\npackVar is: %s\n' %packVar)

        try:
            os.mkdir(osdata)

            cmd1 = 'cp -rvvf /var/log/IBM_Support/ %s' %osdata
            cmd2 = 'route -n >> %s/route.log' %osdata
            cmd3 = 'ifconfig >> %s/ifconfig.log' %osdata
            #cmd4 = 'ping -c 3 %s > %s' %(loopDir+codeType)
            cmd5 = 'cp -rvvf /etc/sysconfig/network-scripts/ %s' %osdata
            cmd6 = 'arp -e >> %sarp.log' %osdata
            cmdList = []
            cmdList.append(cmd1)
            cmdList.append(cmd2)
            cmdList.append(cmd3)
            #cmdList.append(cmd4)
            cmdList.append(cmd5)
            cmdList.append(cmd6)
            for cmds in cmdList:
                rCode,output = commands.getstatusoutput(cmds)
                status_write('\n%s\nRcode:    %s\nOutput:\n%s' %(cmds,rCode,output))
#                if rCode == '0':
#                    status_write('\nThe comand %s was a success:\n%s' %(cmds,output))
#                else:
#                    status_write('\nThe comand %s did not succeed!!!:\n%s' %(cmds,output))

            for url in urlList:
                cmd4 = 'ping -c 3 %s >> %s/ping.log' %(url,osdata)
                rCode2,output2 = commands.getstatusoutput(cmd4)
                status_write('\n%s\nRcode:    %s\nOutput:\n%s' %(cmd4,rCode2,output2))
#                if rCode2 == '0':
#                    status_write('\nThe comand %s was a success:\n%s' %(cmds,output))
#                else:
#                    status_write('\nThe comand %s did not succeed!!!:\n%s' %(cmds,output))

        except Exception as e:
            status_write('\nFailed to create %s  :\n%s' %(osdata,e))
        #end

def main():
    global codeLevel
    #global loop
    global lin
    global win
    global log
    global dmi
    global dir
    global flashDir
    global glCodeList
    global stopDir
    global loopStopper
    global stopLoop
    global removeME
    global urlList
    global sysarch
    global vmCheck
    global immerrorlist
    global dsaerrorlist
    global uefierrorlist
    global fpgaerrorlist

    dmi = DMIDATA()
    lin   = Linux()
    win   = Windows()
    code  = Code()
    log = Log()
    #loop = ''
    sysarch = platform.architecture()
    mount_code_dir()
    log.mountWFvtwiki()


    immerrorlist = []
    dsaerrorlist = []
    uefierrorlist = []
    fpgaerrorlist = []
    codeList = []
    newList = []



    if 'lin' in sys.platform:
        dir = '/root/'
        flashDir = '/flashProject/'
        stopDir = '/mnt/STOP/%s' %sys.argv[1].replace('.', '-')+'-'+sys.argv[2]+'/'
        cmd2 = 'cat /etc/issue'
        var = os.popen(cmd2).read()
        if 'vmware' in var.lower():
            vmCheck = 'yes'
            status_write('\nSleeping to allow VMWare to "settle"......')
            time.sleep(300)
            status_write('\nFinished sleeping....')
        else:
            vmCheck = 'pass'

    else:
        dir = 'c:\\'
        flashDir = 'c:\\flashProject\\'
        stopDir = 'f:\\%s' %sys.argv[1].replace('.', '-')+'-'+sys.argv[2]+'\\'


    if os.path.isdir(flashDir):
        status_write('\nflashDir exists.\n')
        #open(flashDir+'dontrunfromscratch.txt', 'w').write('\ndont run\n')
    else:
        try:
            os.mkdir(flashDir)
            #open(flashDir+'dontrunfromscratch.txt', 'w').write('\ndont run\n')
        except Exception as e:
            status_write('creation of flashDir bombed..:\n%s' %e)


    if os.path.isdir(stopDir):
        status_write('stopDir exists.\n')
    else:
        try:
            status_write('\n%s\n' %stopDir)
            os.mkdir(stopDir)
        except Exception as e:
            status_write('creation of stopDir bombed..:\n\n%s\nTEST FAILED' %e)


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

    if 'tloop' in newList:
        tmpvar = newList.index('tloop')
        loopStopper = newList[tmpvar+1].split(' ')[0]
        status_write('\nrunning for %s loops...' %loopStopper)
    else:
        loopLevel = 'DontRun'

    #status_write(str(newList))
#    popStop = newList.index('stoploop')
#    status_write(popStop)

    for item in newList:
        #status_write('\n%s\n' %item)
        if 'stoploop' in item:
            loopStopper = newList.index(item)
            status_write('\nindex for removal is: %s' %str(loopStopper))
            status_write('\nRunning for %s loops...\n' %item[1])
            stopLoop = item[1]
            newList.pop(int(loopStopper))
            
    for item in newList:
        if 'multinode' in item:
            removeME = newList.index(item)
            newList.pop(int(removeME))
            if 'yes' in item[1]:
                status_write('\nlooks like we have multi-node\n')
                urlList = ['169.254.95.118', '169.254.96.118']
            else:
                urlList = ['169.254.95.118']
                status_write('\nlooks like we have single node\n')

    for item in newList:
        if 'fromscratch' in item:
            scratchRemove = newList.index(item)
            newList.pop(int(scratchRemove))
            if 'yes' in item[1]:
                if os.path.isfile(flashDir+'dontrunfromscratch.txt'):
                    pass
                else:
                    log.startFromScratch()
            if 'no' in item[1]:
                pass


    
    glCodeList = newList
    log.rebootCheck()
    #log.stopCheck('stop.now')
    status_write('\nFlashing the following levels:\n%s\n' %str(newList))

    for item in newList:
        codeLevel = item[1]
        #status_write(item[1])

        if 'lin' in sys.platform:
            #status_write('\nRetrieving DMI DATA...')
            #dmi.writeInfo(lin.dmiDataSearchString(codeLevel))
            #status_write('\nLooking for match on server')
            #log.stopCheck('stop.now')
            status_write('\nChecking locally for code : %s' %(codeLevel))
            flashFile = code.parseCodeDir(lin.defSearchCmd('/root/', codeLevel))
            if flashFile == None:
                status_write('\nCould not find code on local server looking on netshare\n')
                flashFile = code.parseCodeDir(lin.defSearchCmd('/mnt/server/', codeLevel))
                code.grab(flashFile)
            status_write('\nExecuting flash...')
            state = lin.runFlash(flashFile)
            log.stopCheck('stop.now')
        else:
            #status_write('\nRetrieving DMI DATA...')
            #dmi.writeInfo(win.dmiDataSearchString(codeLevel))
            #status_write('\nLooking for match on server')
            status_write('here is codelevel:\n%s\n' %codeLevel)
            flashFile = code.parseCodeDir(win.defSearchCmdPDSA('c:\\', codeLevel))
            if flashFile == None:
                status_write('\nCould not find code on local server looking on netshare\n')
                flashFile = code.parseCodeDir(win.defSearchCmdPDSA('l:', codeLevel))
                code.grab(flashFile)
            status_write('\nExecuting flash...')
            state = win.runIflash(flashFile)
            log.stopCheck('stop.now')          

    log.check4LoopStopper(stopLoop)
    data = 'finished'
    log.loopChecker(data)
    log.loopTotals(flashDir+'loopcounter.txt')
    log.systemReset()


if __name__ == "__main__":
    main()


##need to add an output sanitizer to check for weird output from flash package..