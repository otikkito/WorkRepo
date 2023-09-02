#! /opt/python/bin/python

#hack to copy qtesterIFT.py to SUT


import platform
import os
import shutil
import sys
import time

scriptName = 'cpQtester'
ipImm = sys.argv[1]
osVer = sys.argv[2]
print ipImm + "\n"
print osVer + "\n"

if platform.uname()[0] == 'Linux':
    
    os.popen('echo Test Started > /media/nfs3/var/www/html/' + scriptName + '-' + ipImm + '-' + osVer + '.txt' )
    try:
        os.popen('cp /media/nfs3/var/www/html/files/qtesterIFT.py /opt/python/lib/python2.6/site-packages')
        
    except ValueError:
        print "Oops! Unable to copy qtesterIFT.py to local system.\n"
        sys.exit() 
    os.popen('echo Test Passed > /media/nfs3/var/www/html/status/' + scriptName + '-' + ipImm + '-' + osVer + '.txt' )
    os.popen('mv /media/nfs3/var/www/html/status/' + scriptName + '-' + ipImm + '-' + osVer + '.txt /media/nfs3/var/www/html/complete')
    sys.exit()

if platform.uname()[0] == 'Windows':
    print "Attempting to copy qtesterIFT.py to SUT \n"
    os.popen('net use M: \\\\10.10.201.110\\web')
    time.sleep(5)
    os.popen('echo Test Started > M:\\status\\' + scriptName + '-' + ipImm + '-' + osVer + '.txt' )
    time.sleep(3)
    try:
        shutil.copy('M:\\files\\qtesterIFT.py', 'c:\\Python26\\Lib\\site-packages\\')
        
    except ValueError:
        print "Oops! Unable to copy qtesterIFT to local system.\n"
        sys.exit()
    os.popen('echo Test Passed > M:\\status\\' + scriptName + '-' + ipImm + '-' + osVer + '.txt' )
    os.popen('move M:\\status\\' + scriptName + '-' + ipImm + '-' + osVer + '.txt M:\\complete\\')
    os.popen('net use /del M:')
    sys.exit()
    

sys.exit()



