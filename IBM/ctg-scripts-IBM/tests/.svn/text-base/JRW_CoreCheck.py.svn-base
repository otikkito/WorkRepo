#! /usr/bin/python

# To change this template, choose Tools | Templates
# and open the template in the editor.

__author__="J. Marcom"
__date__ ="$Apr 29, 2010 11:25:22 AM$"


#imports
import os
import re
import platform
import sys
from kickstart_script import status_write



def numofCores():
    if 'linux' in sys.platform:
        cmd = 'dmidecode | grep -i core | grep -i count'
	cmd2 = 'grep MemTotal /proc/meminfo'
    else:
        cmd = 'c:\\dmidecode | find /I "core" | find /I "count"'
	cmd2 = 'systeminfo | find /I "mem"'
    try:return os.popen(cmd).readlines()[0].split(':')[1].strip(' \n'),os.popen(cmd2).readlines()[0].strip('\n')
    except Exception:return 2

#end

def main():
    userSpecified = sys.argv[3].split('=')[1]
    try: int(userSpecified)
    except Exception as e:
        status_write('\n%s is not a valid option' % str(userSpecified)\
        +'\nTEST FAILED')
    coreCount,memAmount = numofCores()
    if int(coreCount) != int(userSpecified):
        state='TEST FAILED'
    else: state = 'TEST PASSED'

    status_write('\nUSER SPECIFIED CORE COUNT:%s' % userSpecified\
    +'\nACTUAL CORE COUNT:%s\n%s\n%s' % (coreCount,memAmount,state))

#end



if __name__ == "__main__":
    main();
