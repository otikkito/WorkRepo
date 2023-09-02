#REMOTE
#SLES
#PREREQ=Remote_test2.py
from remote_start import status_write
import os
import sys
import time
x = 0
while x < 15:
    status_write('x is now %s\n' %(str(x)))
    time.sleep(.5)
    x+=1

status_write('sending pass')
status_write('\nTEST PASSED')
#TEST FAILED
''' adding addtional comments for SVN test...'''
sys.exit()
