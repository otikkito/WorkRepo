
# To change this template, choose Tools | Templates
# and open the template in the editor.

__author__="sptest"
__date__ ="$Jan 4, 2002 10:21:05 AM$"

import os
import time
info = time.ctime()
from kickstart_script import status_write
os.chdir('c:\\')
x = 0
while x < 10:
    status = os.popen('dir')
    status_write(status)
    time.sleep(5)
    status = os.popen('dir /p')
    status_write(status)
    time.sleep(5)
    status = os.popen('dir /w')
    status_write(status)
    time.sleep(5)
    x +=1
    #TEST FAILED
status_write('TEST PASSED')
#end