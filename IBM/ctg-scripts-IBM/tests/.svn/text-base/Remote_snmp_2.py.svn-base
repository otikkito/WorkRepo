#REMOTE
#SLES

from remote_start import status_write
import os
import sys
import time
cmdtorun = ('snmpget -c public -v 2c %s  1.3.6.1.4.1.2.3.51.3.5.1.4.0' %sys.argv[1])
var = os.popen(cmdtorun).read()

status_write('cmd to run:\n%s' %var)

status_write('sending pass')
status_write('\nTEST PASSED')
#TEST FAILED

'''adding comments...'''
sys.exit()
