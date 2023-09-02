
'''
Setup NOS on SUT with the following:
    /logs folder
    /mpx folder
    copy mpx from qTester Server:
    requires the following folders on qtester server:
    /ift/tools/mpx/windows/64bit/
    /ift/tools/mpx/windows/32bit/
    /ift/tools/mpx/redhat3/32bit/
    /ift/tools/mpx/redhat4/32bit/
    /ift/tools/mpx/redhat5/32bit/
    /ift/tools/mpx/redhat6/32bit/
    /ift/tools/mpx/redhat3/64bit/
    /ift/tools/mpx/redhat4/64bit/
    /ift/tools/mpx/redhat5/64bit/
    /ift/tools/mpx/redhat6/64bit/
    /ift/tools/mpx/suse8/32bit/
    /ift/tools/mpx/suse9/32bit/
    /ift/tools/mpx/suse10/32bit/
    /ift/tools/mpx/suse11/32bit/
    /ift/tools/mpx/suse8/64bit/
    /ift/tools/mpx/suse9/64bit/
    /ift/tools/mpx/suse10/64bit/
    /ift/tools/mpx/suse11/64bit/
'''

import qtesterIFT
import platform
import sys
import shutil
import os


scriptName = "envSetupIFT"
ipImm = sys.argv[1]
osVer = sys.argv[2]

#create qTester instance
qTestInstance = qtesterIFT.Qtester(scriptName, ipImm, osVer)

qTestInstance.mountShares()

qTestInstance.setStatus("Setup Started.")


#create logs folder
try:
    if os.path.exists('/logs'):
        pass
    else:
        os.mkdir("/logs")
except ValueError:
        print "Unable to create log file!"
        sys.exit()
        
qTestInstance.setStatus("Logs folder created.")
       
#create mpx folder
try:
    if os.path.exists('/mpx'):
        pass
    else:
        os.mkdir("/mpx")
except ValueError:
        print "Unable to create log file!"
        sys.exit()

qTestInstance.setStatus("mpx folder created.")

#copy appropriate mpx version to /mpx folder
#make sure to detect osflavor

if platform.uname()[4] == 'x86_64' or platform.uname()[4] == 'AMD64':
    arch = '64bit'
    mpxName = "setupMPx_Windows_x86_64.exe"
else:
    arch = '32bit'
    mpxName = "setupMPx_Windows_IA32.exe"

print arch + "=arch"

if platform.uname()[0] == 'Windows':
    osFlavor = 'windows'
    print osFlavor + "\n"
elif platform.uname()[0] == 'Linux' and platform.dist()[0] == 'redhat':
    osRelease = platform.dist()[1]
    osFlavor = str.lower(platform.dist()[0]) + osRelease[0]
    print osFlavor + "= os\n"
elif platform.uname()[0] == 'Linux' and platform.dist()[0] != 'redhat':
    osRelease = platform.dist()[1]
    osFlavor = str.lower(platform.dist()[0]) + osRelease
else:
    print osFlavor + "= os\n"
    print "Can't detect OS"
    sys.exit()


if platform.uname()[0] == 'Linux':
        
    try:
        os.popen('cp /media/nfs3/var/www/html/files/ift/tools/mpx/' + osFlavor + '/' + arch + '/* /mpx/')
        
    except ValueError:
        print "Oops! Unable to copy mpx to local system.\n"
        sys.exit() 

if platform.uname()[0] == 'Windows':
    print "Attempting to copy files...\n"    
    try:
        os.popen('copy M:\\files\\ift\\tools\\mpx\\' + osFlavor + '\\' + arch + '\\' + mpxName + ' c:\\mpx')
        
    except ValueError:
        print "Oops! Unable to copy mpx to local system.\n"
        sys.exit()

qTestInstance.setStatus("mpx copied to local system")

#unzip or install mpx into mpx folder here
if platform.uname()[0] == 'Windows':
    os.popen('c:\\mpx\\' + mpxName + ' -i silent -D"USER_INSTALL_DIR=C:\\mpx"')
elif platform.uname()[0] == 'Linux':
    os.popen('unzip /mpx/* -d /mpx/')
else:
    print "can't install mpx\n"
    sys.exit()
qTestInstance.setStatus("Mpx installed")


qTestInstance.setStatus("Setup complete")


qTestInstance.setComplete()
qTestInstance.unmountShares()

sys.exit()

