#! /usr/bin/env python

__author__     = "J Marcom"
__date__       = "$Aug 5, 2009 12:25:37 PM$"
__version__    = "$Revision: 216 $"
__ID__         = "$Id: MismatchUpdate.py 216 2011-03-11 20:23:08Z svn $"
__maintainer__ = "K Joseph"

#imports
import sys
import commands
import os
import shutil
import time
from kickstart_script import status_write,mount_code_dir


def getMTM():
    #this is used to determine the current mtm
    if isLinux:
        product_name = os.popen('dmidecode | grep -i product ').read()
    else:
        product_name = os.popen('dmidecode | find /I "product"').read()

    #determine version not to use
    if '7946' in product_name or '7947' in product_name: search_option = ['uefi','g0e']
    elif '7145' in product_name or '7143' in product_name: search_option = ['uefi','mle']
    elif '7147' in product_name or '7148' in product_name: search_option = ['uefi','g0e']
    elif '7233' not in product_name: search_option = ['bios','a3e']
    else: search_option = ['bios','gfe']
    status_write("\nDetermined  product name: "+product_name+'\n getting code....please be patient\n')
    getCode(search_option)
#end

def getCode(search_option):
    status_write("Getting mismatch code level for search option-> %s: " %search_option)
    if isLinux:
        cmdline = 'ls /mnt/server/ | grep -i ibm | grep -i %s | grep -i %s | grep -i \
        linux| grep -i .bin' % (search_option[0], search_option[1]) #look for latest file
        file_list = os.popen(cmdline).read().split('\n')
        file_ver = file_list[len(file_list)-2]
        status_write('grabbing '+file_ver+' from server \n')
        shutil.copy("/mnt/server/"+file_ver+"", '/root/') #copy file to root directory
    else:
        cmdline = 'dir /B /O l:\\ | find /I "ibm" | find /I "%s" | find /I "%s" | find /I \
        "windows" | find /I "exe"' % (search_option[0], search_option[1])
        file_list = os.popen(cmdline).read().split('\n') #look for latest file
        file_ver = file_list[len(file_list)-2]
        status_write('grabbing '+file_ver+' from server')
        shutil.copy("l:\\"+file_ver+"",'c:\\') #copy file to root directory
    run_flash(file_ver)
#end

def run_flash(file_ver):
    cmdline = '%s -s' % file_ver #build command line
    if isLinux:
        return_code, result = commands.getstatusoutput('./'+cmdline)
        output = 'Return Code:'+str(return_code)+'Result:'+result
    else:
        #check for previous UXLOG files
        if os.path.exists('c:\\IBM_Support\\'):
            os.system('del /F /Q c:\\IBM_Support\\')
        else: pass
        os.popen(cmdline)
        time.sleep(5)
        if os.path.exists('c:\\IBM_Support\\'):
            output = open('c:\\IBM_Support\\UX.LOG','r').read()
        else: status = "\nhmmm the system failed to attempt a flash\nThis was \
                        the command that was sent: %s\nTEST FAILED" % cmdline
    if 'update not meant for this' in output or 'mismatch' in output or 'not valid for this system' in output or 'update is not meant for this':
        status = '\nCommand sent was:%s -s\nOutput: %s\nTEST PASSED' % (file_ver,output)
    else:
        status = '\nCommand sent was:%s -s\nOutput: %s\nTEST FAILED' % (file_ver,output)
    status_write(status) # write to status
#end

def main():
    global isLinux
    mount_code_dir()
    
    if 'linux' in sys.platform:
        isLinux = True
    else :
        isLinux = False

    getMTM()
#end

if __name__ == "__main__":
    main()