from kickstart_script import status_write,reboot,mount_code_dir
import platform
import sys
import os
#PREREQ=prereqTest.py
#TEST PASSED
#TEST FAILED
status_write('The function of this is to test the prereq arg.')
status_write('\nWe passed %s as the prerq' %'prereqTest.py')
status_write('Checking for prereq:')

if 'lin' in sys.platform:
    rPath = '/root/'
else:
    rPath = 'c:\\'
    

if 'prereqTest.py' not in os.listdir(rPath):
    status_write('\nWe did not fine the prereq!!!!\n')
else:
        status_write('We FOUND the Prereq!!!!\nTEST PASSED')

status_write('\nFinished checking.. goodbye!!\nTEST FAILED')
