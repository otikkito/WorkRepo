#! /usr/bin/python

# To change this template, choose Tools | Templates
# and open the template in the editor.

__author__="k. born"
__date__ ="$Oct 6, 2010 11:53:18 AM$"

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
from subprocess import Popen,PIPE
from kickstart_script import status_write,mount_code_dir,reboot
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
        time.sleep(5)
    #end

    def grab(s,codeFile):
        #status_write('\ngrabbing %s\n' % codeFile)
        try:
            for item in codeFile:
                shutil.copy(mount_code_dir()+item,dir)
                return 'pass'
        except (IOError,OSError) as e:
            status_write('\nFailed to copy '\
            +'%s from server output:\n%s\nTEST FAILED' % (item,str(e)))
            #sys.exit()
        s.checkDir4Code(codeFile)
    #end

    def checkWiki4Code(s):
        pass

    #end

    def grabuxlite(s, uxlevel):
        global uxcmd
        uxpath = log.mountTools()
        status_write('#####################\n%s\n#####################' %uxpath)
        if uxpath != 'failed':
            uxlist = os.listdir(uxpath)
            status_write('\n%\n\n' %str(uxlist))
            for item in uxlist:
                if uxlevel in item:
                    uxfolder = item
                    status_write('\n%\n\n' %str(uxfolder))
                    uxlist2 = os.listdir(uxpath+slash+uxfolder)
                    status_write('\n%\n\n' %str(uxlist2))
                    for item2 in uxlist2:
                        if linux_dist in item2:
                            uxcmd = item2
                            shutil.copy(uxpath+uxfolder+slash+item2, flashDir)
        #end

#end
class Logs ():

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

    def mountTools(s):

        status_write('\nmounting tools share\n')
        if 'linux' in sys.platform:
            if os.path.isdir('/mnt/tools/'):
                return '/mnt/tools/'
            else: os.mkdir('/mnt/tools')
            if os.path.ismount('/mnt/tools/'):
                return '/mnt/tools/'
            else:
                x =0
                while x <3:
                    try:
                        os.popen('mount -rw 10.10.201.136:/mnt/backup/tools/ /mnt/tools/')
                        return '/mnt/tools/'
                    except Exception as e:
                            status_write('\nattempt to mount tools share failed: %s\nerror:\n' %(str(x),e))
                            x +=1
                            time.sleep(15)
                            status_write('\nsleeping\n')

                            if x ==3:
                                status_write('\nTired to mount tools 3x with fails..unable to continue..\n')
                                return 'failed'
                                break


        else:
            if os.path.isdir('t:\\'): pass
            else:
                x = 0
                while x < 3:
                    try:
                        os.system('net use t: \\\\10.10.201.136\\tools')
                        status_write('\nnet use command was a success..\n')
                        return 't:\\'
                        break
                    except Exception as e:
                        status_write('\nattempt to mount tools share failed: %s\nerror:\n' %(str(x),e))
                        x +=1
                        time.sleep(15)
                        status_write('\nsleeping\n')

                    if x ==3:
                        status_write('\nTired to mount tools 3x with fails..unable to continue..\n')
                        return 'failed'
                        break


        #end
    #end

class Linux():

    def linver (s):
        global linux_dist
        linux_dist = ""
        if sys_info4[0].lower().find("suse") >=0:
            if sys_info4[1].lower().find("11") >=0:
                linux_dist = "sles11"
            if sys_info4[1].lower().find("10") >=0:
                linux_dist = "sles10"
            if sys_info4[1].lower().find("9") >=0:
                linux_dist = "sles9"

        elif sys_info4[0].lower().find("red") >=0:
                if sys_info4[1].lower().find("5") >=0:
                    linux_dist = "rhel5"
                if sys_info4[1].lower().find("4") >=0:
                    linux_dist = "rhel4"
                if sys_info4[1].lower().find("3") >=0:
                    linux_dist = "rhel3"

        elif sys_info5.lower().find("vmware") >=0:
            if sys_info5.lower().find("4") >=0:
                linux_dist = "vmware4"
            elif sys_info5.lower().find("3.5") >=0:
                linux_dist = "vmware3.5"
            elif sys_info5.lower().find("3") >=0:
                linux_dist = "vmware3"
        else:
            print 'linux is: ' +linux_dist
            linux_dist = 'FAIL'
        return linux_dist
        #end



    def flash(s,uxcmd):
            cmd = '%s up -l -s ALL -u -F' %uxcmd
            var = os.popen(cmd)
            status_write(str(var))
        #end

    def defSearchCmd(s,path,codeLevel):
        return 'ls ' +path+ ' | grep -i ibm | grep -i '\
        +codeLevel+' | grep -i linux  |grep -v port'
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
#end

class Windows():

    def defSearchCmd(s,path, codeLevel):
        return r'dir /B /O '+path+ '| find "ibm" | find "'\
        +codeLevel+'" | find "windows"'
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

#end

class Misc():

    def dirchecker(s,dir,data):
        status_write('\nruning dirchecker\n')
        tmpvar = os.listdir(dir)
        for item in tmpvar:
            if data in item:
                return 'found'
            else: return 'missing'
        #end

    def netmounter(s,ldir,rdir):

        status_write('\nMounting: %s  on  %s\n' %(ldir,rdir))
        if 'linux' in sys.platform:
            if os.path.isdir(ldir): pass
            else: os.mkdir(ldir)
            if os.path.ismount(ldir): pass
            else:
                os.popen('mount -rw %s %s' %(rdir,ldir))
                return 'mounted'

        else:
            if os.path.isdir(ldir): pass
            else:
                x = 0
                while x < 3:
                    try:
                        os.system('net use %s %s '%(ldir,rdir)) #t: \\\\10.10.201.136\\tools')
                        status_write('\nnet use command was a success..\n')
                        return 'mounted'
                        break
                    except Exception as e:
                        status_write('\nattempt to mount tools share failed: %s\nerror:\n' %(str(x),e))
                        x +=1
                        time.sleep(15)
                        status_write('\nsleeping\n')

                    if x ==3:
                        status_write('\nTired to mount tools 3x with fails..unable to continue..\nTEST FAILED')
                        break



        #end


    #end




###define Main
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
    global immerrorlist
    global dsaerrorlist
    global uefierrorlist
    global fpgaerrorlist
    global failData
    global flashLevel
    global newList
    global oldList
    global runningList
    global vpdget
    global sys_info4
    global sys_info5
    global slash

    lin   = Linux()
    win   = Windows()
    code  = Code()
    log = Logs()
    #vpdget = VpdGetInfo()
    misc = Misc()
    #loop = ''
    sysarch = platform.architecture()
    sys_infor4 = platform.dist()
    sys_info5 = os.popen('cat /etc/issue').read()
    mount_code_dir()
    log.mountWFvtwiki()
    log.mountLogs()
    log.mountTools()

    immerrorlist = []
    dsaerrorlist = []
    uefierrorlist = []
    fpgaerrorlist = []
    codeList = []
    newList = []
    flashList = []
    oldList = []

    if 'lin' in sys.platform:
        slash = '/'
        dir = '/root/'
        flashDir = '/flashProject/'
        stopDir = '/mnt/STOP/%s' %sys.argv[1].replace('.', '-')+'-'+sys.argv[2]+'/'
        #failData= '/mnt/LOGS/scriptLogs/%s' %sys.argv[1].replace('.', '-')+'-'+sys.argv[2]+'/'
        failData= '/mnt/LOGS/scriptLogs/%s' %sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'/'
        status_write('\nfailData is:    %s'%failData)



    else:
        slash = '\\'
        dir = 'c:\\'
        flashDir = 'c:\\flashProject\\'
        stopDir = 'f:\\%s' %sys.argv[1].replace('.', '-')+'-'+sys.argv[2]+'\\'
        #failData = 'l:\\scriptLogs\\%s' %sys.argv[1].replace('.', '-')+'-'+sys.argv[2]+'\\'
        failData = 'l:\\scriptLogs\\%s' %sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'\\'
        status_write('\nfailData is:    %s'%failData)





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
            if 'file exists' in e.lower():
                status_write('%s    already appears to exist since we cannot create, trying current hope it works:\n%s\n' %(stopDir,e))
            #status_write('creation of stopDir bombed..:\n\n%s\nTEST FAILED' %e)



    newArgs = sys.argv[3].replace('@', ' ').split(' ')
    for item in newArgs: codeList.append(item.split('='))

    for item in codeList:
        #status_write('\nHere is item in codeList:    %s'%item)
        if 'current' in str(item):
            #status_write('\nappending:    %s' %item)
            newList.append(item)
        if 'old' in str(item):
            #status_write('\nappending:    %s' %item)
            oldList.append(item)


    if os.path.isfile(flashDir+'codetorun.txt'):
        if 'current' in open(flashDir+'codetorun.txt').readlines():
            #this means that current was last levels flashed, need to flash old
            runningList = oldList
            flashLevel = 'old'
        else:
            #this means that the last levls flashed were old, need to flash current
            runningList = newList
            flashLevel = 'current'
    else:
        #start with new list since no file exists this should be the beginning
        runningList = newList
        flashLevel = 'current'

    status_write('\nHere is flashLevel:    %s'%flashLevel)
    status_write('\nHere is runningList:    %s' %str(runningList))


    for item2 in runningList:
        #status_write('\n\nHere is item:    %s\n' %str(item2))
        #status_write('\nHere it item1:    %s\nHere is item2:    %s\n' %(item2[0], item2[1]))
        flashList.append(item2[1])


    for item in codeList:
        #status_write('\n%s\n' %item)
        if 'stoploop' in item:
            loopStopper = codeList.index(item)
#            status_write('\nindex for removal is: %s' %str(loopStopper))
            status_write('\nRunning for %s loops...\n' %item[1])
            stopLoop = item[1]
#            newList.pop(int(loopStopper))

        if 'multinode' in item:
#            removeME = codeList.index(item)
#            newList.pop(int(removeME))
            if 'yes' in item[1]:
                status_write('\nlooks like we have multi-node\n')
                urlList = ['169.254.95.118', '169.254.96.118']
            else:
                urlList = ['169.254.95.118']
                status_write('\nlooks like we have single node\n')

###        if 'fromscratch' in item:
####            scratchRemove = newList.index(item)
####            newList.pop(int(scratchRemove))
###            if 'yes' in item[1]:
###                if os.path.isfile(flashDir+'dontrunfromscratch.txt'):
###                    pass
###                else:
###                    log.startFromScratch()
###            if 'no' in item[1]:
###                pass

        if 'uxsplevel' in item:
            status_write('\nuxlevel is:  %s' %item)
            uxlevel = item[1]
        else: status_write('\nuxlevel is not:  %s' %item)



    glCodeList = flashList
    try:
        log.rebootCheck()
        status_write('\nlog.rebootcheck was a success')
    except Exception as e:
        status_write('\nlog.rebootcheck was a failure:\n%s' %e)

    stopcheck1 = os.listdir(stopDir)
    status_write('\nrunning stopCheck\n')
    if 'stop.now' in stopcheck1:
        log.enderLog()
        log.stopCheck('death')


    if os.path.isfile(flashDir+'waitfortotals.txt'):
        log.loopTotals2(flashDir+'loopcounter.txt')
    else:
        pass


    ##check for uxlite
    if misc.dirchecker(flashDir,'uxsp') == 'found': pass
    else: code.grabuxlite(uxlevel)

    status_write('\nFlashing the following levels:\n%s\n' %str(flashList))

    for item in flashList:
        codeLevel = item
        #status_write(item[1])

        if 'lin' in sys.platform:
            status_write('\nChecking locally for code : %s' %(codeLevel))
            flashFile = code.parseCodeDir(lin.defSearchCmd('/root/', codeLevel))
            if flashFile == None:
                status_write('\nCould not find code on local server looking on netshare\n')
                flashFile = code.parseCodeDir(lin.defSearchCmd('/mnt/server/', codeLevel)).split()
                code.grab(flashFile)

        else:
            status_write('Checking locally for code  :\n%s\n' %codeLevel)
            flashFile = code.parseCodeDir(win.defSearchCmdPDSA('c:\\', codeLevel))
            if flashFile == None:
                status_write('\nCould not find code on local server looking on netshare\n')
                flashFile = code.parseCodeDir(win.defSearchCmdPDSA('l:', codeLevel)).split()
                code.grab(flashFile)

    ##run flash
    if 'lin' in sys.platform:
        status_write('\nExecuting flash...')
        state = lin.flash(uxcmd)
        log.stopCheck('stop.now')
    else:
        status_write('\nExecuting flash...')
        state = win.runIflash(uxcmd)
        log.stopCheck('stop.now')
        

    open(flashDir+'codetorun.txt','w').write(flashLevel)
    log.check4LoopStopper(stopLoop)
    data = 'finished'
    log.loopChecker(data)
    #log.loopTotals(flashDir+'loopcounter.txt')
    open(flashDir+'waitfortotals.txt', 'w').write('Waiting for totals\n')
    status_write('\nRebooting mahine, please stand by, will compute loop totals after restart....\n\n')
    log.systemReset()


if __name__ == "__main__":
    main()