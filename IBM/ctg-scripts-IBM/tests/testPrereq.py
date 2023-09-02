from kickstart_script import status_write,reboot,mount_code_dir
import platform
#TEST PASSED
#TEST FAILED
''' the purpose of this file is to be copied over, it is a test for prereqCheck.py '''
def runtest():
    for i in range(1,15):
        status_write('\nWriting from import:  {%s}' %i)