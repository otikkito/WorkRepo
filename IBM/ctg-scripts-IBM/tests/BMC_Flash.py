import sys
#! /usr/bin/python

__author__="J. Marcom"
__date__ ="$Dec 17, 2009 10:16:46 AM$"

from kickstart_script import status_write,mount_code_dir
import os
import platform
import sys
import shutil
import commands


class BMC:

    def checkUxlogFile(s):
        status_write('\nChecking return code')
        try: return_Code = open('c:\\UXLOG\\UX.LOG','r').read()
        except IOError:
            status_write('\nCould not check return code '+\
            'uxlog file not found\nTEST FAILED')
            sys.exit()
        if "ReturnCode=0" in return_Code: return 'success\n'+return_Code
        else: return 'fail\n'+return_Code
    #end

    def flashBMC(s,file):
        status_write('\nFlashing....')
        cmd  = file+' -s'
        if 'lin' in sys.platform: 
            retCode, output = commands.getstatusoutput('./'+cmd)
        else:
            try:os.remove('c:\\UXLOG\\UX.LOG')
            except OSError as e: status_write(str(e))
            retCode = os.system(cmd+' -a -s')
            output = s.checkUxlogFile()
        status_write('\ncmd sent %s' % cmd)
        if 'success' in output:
            status_write('\nFlash was a success output: '\
            +'%s\nTEST PASSED' % output)
        else: status_write('\nFlash failed output: '\
            +'%s\nTEST FAILED' % output)
    #end

    def grabBMC(s,file):
        status_write('\nAttempting to copy %s' % file)
        try:
            shutil.copy(s.codeServer+'%s' % file,s.root)
        except (IOError,OSError) as e:
            status_write('%s\nTEST FAILED' % str(e))
    #end


    def constructBMC(s):
        status_write('\nSearching for code...%s' % s.bmcType)
        if 'lin' in sys.platform:
            file = os.popen('ls /mnt/server/ | grep ibm | grep bmc '\
                +'| grep %s | grep linux | grep sh' % s.bmcType).read()
        else:
            file = os.popen('dir /B /O l:\\ | find "ibm" | find "bmc" '\
                +'| find "%s" | find "windows" | find "exe"' % s.bmcType).read()
                
        if len(file) < 1:
            status_write('\nCould not find bmc type: '\
                        +'%s\nTEST FAILED' % s.bmcType)
            sys.exit()
        else:
            status_write('\nFound %s' % file)
            return file.strip('\n')
    #end

    def __init__(s,bmcType,codeServer,root):
        s.bmcType    = bmcType
        s.codeServer = codeServer
        s.root = root
    #end

#end



def main():
    if 'lin' in sys.platform:
        server = '/mnt/server/'
        rootDir = '/root/'
    else:
        server='l:\\'
        rootDir = 'c:\\'

    bmc = BMC(sys.argv[3].split('=')[1],server, rootDir)
    status_write('\nmounting code dir')
    mount_code_dir()

    bmcFile = bmc.constructBMC()
    bmc.grabBMC(bmcFile)
    os.chdir(rootDir)
    bmc.flashBMC(bmcFile)


if __name__ == "__main__":
    print main();
