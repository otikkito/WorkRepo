#! /usr/bin/python

__author__="J. Marcom"
__date__ ="$Mar 1, 2010 1:06:01 PM$"



import os
import platform
import sys
import time
import re
import shutil
import commands
import urllib
import tarfile
from subprocess import Popen,PIPE
from kickstart_script import status_write,reboot,mount_code_dir

class Code():

    def parseCodeDir(s,cmd):
        fileList = os.popen(cmd).read().split()
        if len(fileList) == 0:
            status_write('\nCould not find %s on server\nTEST FAILED' % codeLevel)
            sys.exit()
        else:
            flashCode = fileList[len(fileList)-1]
            status_write('\nFound match: %s\n' % flashCode)
        return flashCode
    #end
    
    def getDistroInfo(s):
        distro_info = platform.linux_distribution()
        if 'suse' in distro_info[0].lower():
            dist = 'sles'+platform.linux_distribution()[1]
        elif 'red' in distro_info[0].lower():
            dist = 'rhel'+distro_info[1].split('.')[0]
        elif 'vmware' in distro_info[0].lower() \
        or 'vmware' in  os.popen('cat /etc/issue').read():
            dist = 'vmware'+distro_info[1]
        status_write('\nusing Uxlite version: %s\n' % dist)
        return dist
    #end

    def getUxlitePackage(s,uxliteLvl):
        if 'lin' in sys.platform:
            dist = s.getDistroInfo()
            path = '/'
        else:
            dist = '.exe'
            path = '\\'
        uxlitePackage = 'uxspi'+self.tool+'.'+dist
        try: shutil.copy(mount_code_dir()+'uxliteTools'+path+uxlitePackage, os.getcwd())
        except (IOError,shutil.Error) as e:
            status_write('\nFailed to grab '\
            +'%s from server..reason:%s\n\nTEST FAILED' % (uxlitePackage,str(e)))
            sys.exit()
        return uxlite_package
    
    #end
        
    def checkDir4Code(s,flashCode):
        if flashCode in os.listdir(os.getcwd()):
            status_write('\nCode found in root directory\n')
        else:
            status_write('\nCould not find flash file in local directory\n'\
            +'current files in directory:%s\nTEST FAILED' % (str(os.listDir())))
        time.sleep(5)
    #end

    def grab(s,codeFile):
        status_write('\ngrabbing %s\n' % codeFile)
        try:
            shutil.copy(mount_code_dir()+codeFile,os.getcwd())
        except (IOError,OSError) as e:
            status_write('\nFailed to copy '\
            +'%s from server output:\n%s\nTEST FAILED' % (codeFile,str(e)))
            sys.exit()
        s.checkDir4Code(codeFile)
    #end
#end


class DMIDATA():

    def writeInfo(s,cmd):
        if 'linux' in sys.platform:
            dir = '/root/'
        else: dir = 'c:\\'
        os.chdir(dir)
        dmiOutput = os.popen(cmd).read()
        if os.path.isfile('currentDmi.txt'):
            try:os.remove('previousDmi.txt')
            except Exception as e: print e
            os.rename('currentDmi.txt','previousDmi.txt')
            open('currentDmi.txt','w').write(str(dmiOutput))
            s.compare()
        else:
            open('currentDmi.txt','w').write(str(dmiOutput))
    #end

    def compare(s):
        previous = open('previousDmi.txt').read()
        current  = open('currentDmi.txt').read()
        if current == previous:
            if codeLevel in current.lower():
                status_write('\nhmm..it seems like you '\
                +'tried to flash over the same verson'\
                +'\nPrevious:\n%s\nCurrent:\n%s\nTEST PASSED' % (previous,current))
            else:
                status_write('\nCode Level did not change...'\
                +'\nPrevious:\n%s\nCurrent:\n%s\nTEST FAILED' % (previous,current))
        else:
            status_write('\ndetected level change..'\
            +'\nPrevious:\n%s\nCurrent:\n%s\nTEST PASSED' % (previous,current))
        sys.exit()
    #end
#end

class Linux():

    def defSearchCmd(s,codeLevel):
        return 'ls /mnt/server/ | grep -i ibm | grep -i '\
        +codeLevel+' | grep -v portable | grep -v install '\
        +'| grep -i linux | grep -i bin'
    #end

    def dmiDataSearchString(s):
        return 'dmidecode | grep -i diag '
    #end

    def runFlash(s,package,uxlite):
        status_write('\nFlashing %s' % package)
        cmd = './'+uxlite+' update -s all -u -l '+package
        returnCode,output = commands.getstatusoutput(cmd)
        if returnCode != 0:
            status_write('\nFlash seems to have failed..\nOutput:%s' % str(output))
            return 'failed'
        else:
            status_write('\ncompleted successfully output:\%s' % (output))
            return 'pass'
    #end
#end

class Windows():
    def defSearchCmd(s,codeLevel):
        return r'dir /B /O l: | find "ibm" | find "'\
        +codeLevel+'" | find /V "portable" '\
        +'| find /V "install" | find "windows" | find "exe"'
    #end

    def dmiDataSearchString(s):
        return 'c:\\dmidecode | find "Diagnostics"'
    #end

    def uxlogFile(s):
        try: return_Code = open('c:\\UXLOG\\UX.LOG','r').read()
        except IOError:
            try:
                uxlogPath = 'c:\\IBM_Support\\'
                fileName = re.findall('\S*UXSPI.*',str(os.listdir(uxlogPath)))
                fileName = fileName[len(fileName)-1].replace("'",'').replace(']','')
                return_Code = open('c:\\IBM_Support\\'+fileName).read()
                return str(return_Code)
            except Exception as e:
                status_write('\nCould not check return '\
                +'code REASON:\n%s\nTEST FAILED' % str(e))
    #end

    def clearUxlog(s):
        status_write('\nClearing previous logs...')
        if os.path.exists('c:\\UXLOG\\'):
            os.system('del /F /Q c:\\UXLOG\\') #remove previous uxlog files
        if os.path.exists('c:\\IBM_Support\\'):
            try: os.system('del /F /Q c:\\IBM_Support\\')
            except Exception as e: status_write(str(e))
    #end


    def runFlash(s,package,uxlite):
        status_write('\nFlashing %s' % package)
        s.clearUxlog()
        cmd = uxlite+' update -s all -u -l '+package
        flashRun = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
        error, output = flashRun.communicate()
        flashRun.wait()
        reason = s.uxlogFile()
        if "exited with a return code: 0" not in reason:
            status_write('\nFlash seems to have failed'\
            +'..\nOutput:%s\n%s' % (str(error),reason))
            return 'failed'
        else:
            status_write('\ncompleted successfully '\
            +'output:\n%s\n%s' % (output,reason))
            return 'pass'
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
            status_write('\Could not start ipmi interface '\
            +'after 3 attempts please check what little output '\
            +'was provided from flash package\nTEST FAILED')
            sys.exit()
    #end

    def runIPMICMD(s):
        for url in s.check4Multinode():
            cmd = 'ipmitool -H '+url+' -U USERID '\
            +'-P PASSW0RD -I lanplus raw 0x3a 0x49 0x01'
            if 'lin' in sys.platform:
                s.startIPMI()
        status_write('\nSending IPMI command to generate info from IMM')
        if os.system(cmd) is not 0: 
            status_write('\nHmm...failed to generate fail package')
        time.sleep(4*60)
    #end

    def check4Multinode(s):
        if 'lin' in sys.platform:
            cmd = 'dmidecode | grep -i cpu'
        else: cmd = 'dmidecode | find /I "cpu"'
        if len(os.popen(cmd).readlines())-1 > 4:
            status_write('\nDetected Multinode...')
            return ['169.254.95.118','169.254.96.118']
        else: return ['169.254.95.118']
    #end


    def DisplayFMLog(s,path):
        try:
            fmOutput = open(path+'fm.log').read()
            return fmOutput
        except Exception as e: status_write('\n%s\nTEST FAILED' % str(e))
    #end

    def openFMTar(s,urlList):
        inc = 1
        for url in urlList:
            url = url.replace('.','')
            if 'linux' in sys.platform:
                if os.path.isdir('/root/var/'):os.system('rm -rf /root/var/')
                cmd = 'tar -zxvf fmpackage'+url+'.tgz'
                returnCode, output = commands.getstatusoutput(cmd)
                if returnCode != 0:
                    status_write('\nFailed to extract '\
                    +'package. Output:%s\nTEST FAILED' % output)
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
                    +'package. Output:%s\nTEST FAILED' % str(e))
                path = 'c:\\ffdc\\var\\imm_dump\\tmp\\'
            s.writeContents(s.DisplayFMLog(path),inc)
            inc +=1
    #end


    def writeContents(s,data,node):
        status_write('\nOutput from NODE %s:\n%s' % (str(node),str(data)))
    #end

    def retrievePackage(s,urlList):
        x = 0
        IMM = sys.argv[1].split('-')[0]
        for url in urlList:
            link = 'http://'+url+'/ffdc.tgz'
            while x < 3:
                try:
                    file = urllib.urlretrieve(link,\
                    'fmpackage'+url.replace('.','')+'.tgz')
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
                +'flash package\nTEST FAILED')

    #end

    def getXMLLogInfo(s):
        if 'linux' in sys.platform:
            uxlogPath = '/var/log/IBM_Support/'
        else:
            uxlogPath = 'c:\\UXLOG\\UX.LOG\\'
        fileName = re.findall('\S*UXSPI.*',str(os.listdir(uxLogPath)))
        if fileName != '':
            output = open(uxLogPath+fileName[len(fileName)-1]).read()
            status_write('XML Output:%s' % output)
        else:
            status_write('\nCould not find uxlog output file...')
    #end

    def copyToArchive(s,urlList):
        if 'lin' in sys.platform:
            path = '/mnt/status/flashPackageArchive/'
            dir = '/root/'
        else:
            path = 's:\\flashPackageArchive\\'
            dir = 'c:\\'
        inc = 1
        for url in urlList:
            try:
                newName = sys.argv[1].split('-')[0]+'-'\
            	+sys.argv[2]+'-'+time.strftime('%m%d%H%M')\
                +'fmpackageNode%s.tgz' % str(inc)
                link = '<a href="/flashPackageArchive/'+newName+'">failPackage</a>'
                status_write('\nLink to fail package:\n%s' % link)
                os.rename(dir+'fmpackage'+url.replace('.','')+'.tgz',dir+newName)
                shutil.copy(dir+newName,path)
                os.rename(dir+newName,dir+'fmpackage'+url.replace('.','')+'.tgz')
                inc+=1
            except Exception as e: status_write('\n%sTEST FAILED' %str(e))
    #end

    def getInfo(s):
        status_write('\nflash bombed...'\
        +'trying to get more info..please wait\n')
        #s.getXMLLogInfo()
        urlList = s.check4Multinode()
        s.runIPMICMD()
        s.retrievePackage(urlList)
        s.copyToArchive(urlList)
        s.openFMTar(urlList)
        status_write('\nTEST FAILED')
    #end

#end

def main():
    global codeLevel
    dmi   = DMIDATA()
    lin   = Linux()
    win   = Windows()
    code  = Code()
    log   = Log()
    
    var = sys.argv[3].split('@')
    
    codeLevel = var[0].split('=')[1]

    if 'tool' in sys.argv[3].lower():
        uxliteLvl = var[1].split('=')[1]
    else:
        status_write('\nPlease provide a tool '\
        +'version..thanks\nTEST FAILED')

    mount_code_dir()


    if 'lin' in sys.platform:
        status_write('\nRetrieving DMI DATA...')
        dmi.writeInfo(lin.dmiDataSearchString())
        status_write('\nLooking for match on server')
        uxlitePackage = code.getUxlitePackage(uxliteLvl)
        flashFile = code.parseCodeDir(lin.defSearchCmd(codeLevel))
        code.grab(flashFile)
        code.grab(flashFile.replace('.bin','.xml'))
        status_write('\nExecuting flash...')
        state = lin.runFlash(flashFile.replace('.bin','.xml'),uxlitePackage)
    else:
        status_write('\nRetrieving DMI DATA...')
        dmi.writeInfo(win.dmiDataSearchString())
        status_write('\nLooking for match on server')
        uxlitePackage = code.getUxlitePackage(uxliteLvl)
        flashFile = code.parseCodeDir(win.defSearchCmd(codeLevel))
        code.grab(flashFile)
        code.grab(flashFile.replace('.exe','.xml'))
        status_write('\nExecuting flash...')
        state = win.runFlash(flashFile.replace('.exe','.xml'),uxlitePackage)

    if 'pass' in state: reboot()
    else: log.getInfo()


    


if __name__ == "__main__":
    main()
