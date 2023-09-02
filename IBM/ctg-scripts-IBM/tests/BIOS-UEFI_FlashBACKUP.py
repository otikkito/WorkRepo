#! /usr/bin/python

__author__="jeff"
__date__ ="$Jan 15, 2010 9:07:56 AM$"

import os
import sys
import shutil
import re
import filecmp
from subprocess import Popen,PIPE
from kickstart_script import status_write,reboot,mount_code_dir

class Code:

    def search(s, codeLevel):
        mount_code_dir()
        if 'linux' in sys.platform:
            file_list = os.popen('ls /mnt/server/ | grep -i ibm | grep -i '\
            +codeLevel+' | grep -i linux | grep -i bin').read().split()
        else:
            file_list = os.popen(r'dir /B /O l: | find "ibm" | find "'\
            +codeLevel+'" | find "windows" | find "exe"').read().split()
        if len(file_list) == 0:
            status_write('\nCould not find code level on server\nTEST FAILED')
        else:
            flash_code = file_list[len(file_list)-1]
            status_write('\nFound match: %s\n' % flash_code)
        return flash_code
    #end

    def grab(s,codeFile):
        try: shutil.copy(codeDir+codeFile,rootPath)
        except (OSError,IOError) as e:
            status_write('\nFailed to grab %s, Error:%s' % (codeFile,str(e)))
    #end

    def extract(s,codeFile):
        cmd = codeFile+' -x '+rootPath
        if 'lin' in sys.platform: cmd = './'+cmd
        p = Popen(cmd,stderr=PIPE,stdout=PIPE,stdin=PIPE,shell=True)
        p.wait()
        #status_write('\nReturn code: %s' % p.stderr.read())
        if 'upd' in str(os.listdir(os.getcwd())):
            status_write('Extracted successfully')
        else:
            status_write('\nfailed to extract code, error: %s' % str(p.stdout.read()))
    #end

    def getUPDFileName(s):
        updFile = re.findall('\S*upd',str(os.listdir(rootPath)))
        if len(updFile) <1:
            status_write('\nfailed to find upd file to use\nTEST FAILED')
        else:
            status_write('\nusing file: %s' % updFile)
        return str(updFile).strip(']').strip('[').replace('"','').replace("'",'')
    #end



#end

class DMI():

    def get(s):
        if 'linux' in sys.platform:
            dmiCmd = 'dmidecode | grep -i version | grep - '
        else:
            dmiCmd = rootPath+'dmidecode | find "Version" | find "-"'
        data = os.popen(dmiCmd).read()
        if data =='':
            status_write('\nfailed to get dmiData...cmd sent:%s'%dmiCmd)
        else: return data
    #end

    def write(s,data,attempt):
        open(rootPath+'backupdmi'+str(attempt)+'.txt','w').write(data)
    #end
        
    def compare(s):
        os.chdir(rootPath)
        status_write('\nComparing previous DMI with Current...')
        previous = open('backupdmi1.txt').read()
        current  = open('backupdmi2.txt').read()
        status_write('\nPrevious data: %s\nCurrent data:%s' % (previous,current))
        if filecmp.cmp('backupdmi1.txt','backupdmi2.txt'):
            if codeLevel.lower() in open(rootPath+'backupdmi2.txt').read().lower():
                status_write('\nUser tried to flash the same code level return '\
                +'code was still 0\nTEST PASSED')
            else:
                status_write('\nCode_levels did not change,the user tried '\
                +'to flash %s\nTEST FAILED' % codeLevel)
        else: status_write('\nTEST PASSED')


class Flash:

    def check_uxlog_return(self):
        '''checks the uxlog file for status on current flash note: windows only'''
        try: return_Code = open('c:\\UXLOG\\UX.LOG','r').read()
        except IOError:
            try: 
                return_Code = open('c:\\IBM_Support\\UX.LOG','r').readlines()
                return_Code = return_Code[len(return_Code)-2]
            except Exception as e:
                status_write('\nCould not check return '\
                +'code REASON:\n%s\nTEST FAILED' % str(e))
        if "ReturnCode=0" in return_Code: return return_Code , 'pass'
        else: return return_Code , 'failed'
        
    #end

    def check4PreviousFlash(s):
        status_write('\nchecking for previous flash attempt....')
        if os.path.isfile(rootPath+'backupdmi1.txt'):
            dmi.write(dmi.get(),2)
            dmi.compare()
        else: pass

    #end
    
    def linuxBackup(s,updFile):
        import commands
        cmd = 'echo Y | ./'+flashUtility+' --backup --package '+updFile
        returnCode,output = commands.getstatusoutput(cmd)
        status_write('\nOutput:\n%s'% output)
        if returnCode!= 0:status_write('\nflash attempt failed\nTEST FAILED')
    #end

    def windowsBackup(s,updFile):
        status_write('\nDeleting UXLog File...')
        if os.path.exists('c:\\UXLOG\\'):
            try: os.system('del /F /Q c:\\UXLOG\\')
            except Exception as e: status_write(str(e))
        if os.path.exists('c:\\IBM_Support\\'):
            try: os.system('del /F /Q c:\\IBM_Support\\')
            except Exception as e: status_write(str(e))
        cmd = 'echo Y | '+flashUtility+'.exe --backup --package '+updFile
        os.popen(cmd)
        status_write('\nOutput:\n%s'% s.check_uxlog_return()[0])
        if 'pass' in s.check_uxlog_return()[1]:
            status_write('\nFlash was successful')
        else: status_write('\nflash attempt failed\nTEST FAILED')
    #end
    def reboot(s):
        reboot()
    #end

#end

def main():
    global rootPath
    global codeDir
    global flashUtility
    global dmi
    global codeLevel

    code  = Code()
    dmi   = DMI()
    flash = Flash()

    vars=sys.argv[3].split('=')
    type,codeLevel = vars[0],vars[1]
    
    if 'linux' in sys.platform:
        rootPath = '/root/'
        codeDir  = '/mnt/server/'
    else:
        rootPath = 'c:\\'
        codeDir  = 'l:\\'

    if 'i386' or 'i686' in platform.architecture()[0]:
        flashUtility = 'iflash'
    else:
        flashUtility = 'iflash64'

    if 'uefi' in type: pass
    elif 'bios' in type: pass
    else:
        status_write('\n%s is not a valid flash type '%type\
        +'for this script\nTEST FAILED')
        sys.exit()

    flash.check4PreviousFlash()

    status_write('\nSearching code dir for flash level: %s' % codeLevel)
    codeFile = code.search(codeLevel)
    status_write('\nAttempting to copy: %s' % codeFile)
    code.grab(codeFile)
    status_write('\nExtracting file...')
    code.extract(codeFile)
    status_write('\nSearching for extracted upd...')
    updFile = code.getUPDFileName()
    status_write('\nGetting DMI info...')
    status_write('\nWriting DMI data...')
    dmi.write(dmi.get(),1)
    status_write('\nflashing code....please wait')
    if 'lin' in sys.platform:
        flash.linuxBackup(updFile)
    else:
        flash.windowsBackup(updFile)
    flash.reboot()

if __name__ == "__main__":
    main();
