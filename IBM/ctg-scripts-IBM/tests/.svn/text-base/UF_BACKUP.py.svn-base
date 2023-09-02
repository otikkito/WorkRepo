__author__     = "Kito Joseph"
__date__       = "$Mar 22, 2011 1:48:32 PM$"
__version__    = "$Revision: 517 $"
__ID__         = "$Id: UF.py 517 2011-03-30 15:01:31Z svn $"

import sys
import os
import shutil
import glob
from kickstart_script import reboot,status_write,mount_code_dir

def grabDeps():
    #copy over testobject; quick fix till dependienciesd implemented in kickstart
    if "lin" in sys.platform:
        root = '/root/'
        testDir = '/mnt/status/tests/'
    else:
        root = 'c:\\'
        testDir = 's:\\tests\\'
    script = 'testobject.py'
    status_write("\nCopying over testobject...")
    shutil.copy(testDir+script, root)
    if os.path.isfile('testobject.py') :
        status_write("Done\n")
    else:
        status_write("Unable to copy over testobject.py \n TEST FAILED")
        
def grabCode(codetype,codelevel):
    """Copies the specified flash file to the root directory
    param1: codetype -> codetype either uefi, fpga,dsa or imm as string
    param2: codelevel -> code level that you wish to flash to
    return: returns file name with the given codetype and codelevel
    """
    if ufTO.isLinux:
        cmd = "ls /mnt/server/ | grep -i ibm | grep -i linux | grep -i bin | grep -i %s | grep -i %s" %(codetype,codelevel)
        filetoget,err,rc = ufTO.runCMD(cmd)
        if rc == 0:
            filename = filetoget.strip()
            shutil.copy('/mnt/server/'+filename,ufTO.root)
            status_write("\nGrabbing code :%s \n " %filetoget)
            return extractCode(filename,codetype,codelevel)
        else :
            status_write("We did not found it :%s \n TEST FAILED" %filetoget)
    else:
        cmd = "dir /B /O l: | find /I \"ibm\" | find /I \"windows\" | find /I \"exe\" | find /I \"%s\" | find /I \"%s\"" %(codetype,codelevel)
        filetoget,err,rc = ufTO.runCMD(cmd)
        if rc == 0:
            filename = filetoget.strip()
            shutil.copy('l:'+filename,ufTO.root)
            status_write("\nGrabbing code :%s \n " %filetoget)
            return extractCode(filename,codetype,codelevel)
        else :
            status_write("We did not found it :%s \n TEST FAILED" %filetoget)

def checkVPD(list,codetype,codelevel):
    status_write("Checking VPD...")
    for items in list:
        if ((codetype.upper() in items) and (codelevel.upper() in items)):
            status_write("Done \n TEST PASSED" )
    #If there is no match in VPD -> Fail test
    status_write("\nThe code level you flashed doesn't match what is in VPD\n")
    status_write("codetype used: %s codelevel used: %s \n TEST FAILED" %(codetype,codelevel))

def extractCode(filename,codetype,codelevel):
    status_write("\nExtracting files...")
    if ufTO.isLinux:
        cmd = "./%s -x %s" %(filename,os.getcwd())
    else:
        cmd = "%s -x %s" %(filename,os.getcwd())
    #extract the file
    rc = ufTO.runCMD(cmd,rcOnly=True)
    if rc != 0 : status_write("Unable to extract file: %s \n TEST FAILED" %filename)
    #get the upd file name and return it
    for upd_filename in glob.glob(os.path.join(os.getcwd(),"*.upd")):
        if ((codelevel in upd_filename) and (codetype in upd_filename)):
            status_write("Found UPD file: %s  Done" %upd_filename)
            return upd_filename
    #unable to find the file -> fail test
    status_write("Unable to find UPD file.. \n TEST FAILED")

def runFlash(filename):
    #determine iflash version
    if ufTO.is64bit:
        iflash = "iflash64"
    else:
        iflash = "iflash"
    if ufTO.isLinux:
        cmd = "echo Y | ./%s --package %s --backup" %(iflash,filename)
    else:
        cmd = "echo Y | %s --package %s --backup"   %(iflash,filename)
        #remove Windows log directory
        if os.path.exists("c:\\IBM_Support\\"):
            try:
                shutil.rmtree("c:\\IBM_Support\\")
            except:
                status_write("\nUnable to remove c:\\IBM_Supprot\\ \n")

    status_write("Flashing code. Please be patient...\n")
    output,error,rc = ufTO.runCMD(cmd)
    if ((rc == 0) and (len(error) == 0)):
        status_write("We successfully flashed: %s\n Output: \n%s \n"%(filename,output))
        #place file lock to indicate a flash has occured
        open('uf_backup_lock.txt','w')
        reboot()
    else:
        status_write("Unable to flash or error printed to stderr: %s\n Output:%s \nError:%s\nreturncode:%s \nTEST FAILED"%(filename,output,error,str(rc)))


def main():
    print "made it to main()"
    global ufTO
    grabDeps();
    from testobject import TestObject
    
    ufTO = TestObject(sys.argv[1].split('-')[0])
    ufTO.codeDir = mount_code_dir()
    ufTO.dumpDebugInfo()
    codetype  = sys.argv[3].split('=')[0]
    codelevel = sys.argv[3].split('=')[1]
    if codetype != "uefi" :
        status_write("\nArguments passed in are incorrect please refer to the documentation \n TEST FAILED")
    if os.path.isfile('uf_backup_lock.txt'):
        #Sucessfully rebooted, now remove file lock
        os.remove('uf_backup_lock.txt')
        ufTO.checkABR()
        ufTO.checkLED()
        list = ufTO.getVPD()
        checkVPD(list,codetype,codelevel)
    else:
        runFlash(grabCode(codetype,codelevel))
    

if __name__ == "__main__":
    main()
