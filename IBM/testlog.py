__author__   = "K Joseph"
__date__     = "$Date$"
__version__  = "$Revision$"
__ID__       = "$Id$"

import sys
import os
import platform
import logging

"""simple logging mechanism for tests"""
#global variable containg clean up files
global cufiles
global islinux
global isWindows2003

#assign global variables
if "linux" in sys.platform:
    isLinux = True
    isWindows2003 = False
else:
    isLinux = False
    osVersion = platform.platform().lower()
    if "2003" in osVersion and "wind" in osVersion:
        isWindows2003 = True
    else:
        isWindows2003 = False

def setupLogging(logname,cleanupfiles,**kwargs):
    """Setup logging in order to use status_write
    param: logname -> the string name of the log you want to create
    param: cleanupfiles -> tuple containg all the files needed to be deleted on exit
    param: **kwargs variable argument dictonary.Currently the only supported
    entry is 'reboot' and 'rebootfile' which indicates a reboot will be required
           reboot -> boolean indicating if reboot is needed
           rebootfile -> string indicating filename to check after reboot 
    """
    global cufiles
    cufiles = cleanupfiles
    if ((len(kwargs) ==2) and ('reboot' in kwargs) and (kwargs['reboot'])):
        rebooting = True
        rebootfile = kwargs['rebootfile']
    else:
        rebooting = False

    if "linux" in sys.platform:
        if rebooting: rebootfilePath = "/root/%s" %rebootfile
        #Desktop directory is not present if cli install
        if os.path.exists('/root/Desktop'):
            LOG_FILENAME = "/root/Desktop/%s" %logname
        else:
            LOG_FILENAME = "/root/%s" %logname
    else:
        if rebooting: rebootfilePath = "c:\\%s" %rebootfile
        if '2003' in platform.release():
            LOG_FILENAME = "c:\\Documents and Settings\\Administrator\\Desktop\\%s" %logname
        else:
            LOG_FILENAME = "c:\\Users\\Administrator\\Desktop\\%s" %logname
        #set filemode to append after each boot unless it the first boot
    fm = 'w'
    if rebooting and os.path.isfile(rebootfilePath):
        print "LOG: %s is there using append mode current dir: %s" %(rebootfile,os.getcwd())
        fm = 'a'
    else:
        print "LOG: %s is not there using overwrite mode current dir: %s" %(rebootfile, os.getcwd())
    logging.basicConfig(level=logging.DEBUG,
                        format='%(asctime)s %(levelname)s %(message)s',
                        filename=LOG_FILENAME,
                        filemode=fm)

def cleanUP():
    for file in cufiles:
        try:
            if os.path.isfile(file): os.remove(file)
        except: logging.exception("Unable to remove a file")
    if isLinux:
        if os.path.isfile(".bashrc"):os.remove(".bashrc")
    else:
        if isWindows2003:
            path = "c:\\Documents and Settings\\Administrator\\Start Menu\\Programs\\Startup\\start.cmd"
        else:
            path = "c:\\ProgramData\\Microsoft\\Windows\\Start Menu\\Programs\\Startup\\start.cmd"
        if os.path.isfile(path):os.remove(path)

def status_write(message):
   print message
   if    "TEST FAILED" in message:
       logging.critical(message)
       cleanUP()
       sys.exit(1)
   elif  "TEST PASSED" in message:
       logging.info(message)
       cleanUP()
       sys.exit(0)
   else:
       logging.debug(message)
