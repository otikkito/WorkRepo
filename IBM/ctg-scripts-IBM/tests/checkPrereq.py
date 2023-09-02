from kickstart_script import status_write,reboot,mount_code_dir
import platform
import sys
import os
#PREREQ=testPrereq.py
#TEST PASSED
#TEST FAILED
status_write('\nThe function of this is to test the prereq arg.')
status_write('\nWe passed %s as the prerq' %'prereqTest.py')
status_write('\nChecking for prereq:')

if 'lin' in sys.platform:
    rPath = '/root/'
else:
    rPath = 'c:\\'
    

tmplist = os.listdir(rPath)
for item in tmplist:
    if 'testPrereq.py' not in item:
        #status_write('\nWe did not find the prereq:   {%s}' %item)
        pass
    else:
        status_write('\nWe did find the prereq:  {%s}' %item)
        from testPrereq import runtest
        runtest()
status_write('\nTEST PASSED')