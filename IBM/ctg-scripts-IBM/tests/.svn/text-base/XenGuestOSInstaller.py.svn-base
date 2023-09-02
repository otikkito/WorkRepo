#! /usr/bin/python

# XEN GUEST OS INSTALLER
# Script attempts to install and configure guest
# OS for use based on user supplied arguments



__author__="J. Marcom"
__date__ ="$May 21, 2010 11:18:25 AM$"

#@!IMPORTS
import os
import sys
import time
import re
import threading
import commands
import pexpect
from subprocess import Popen,PIPE
from kickstart_script import status_write


class Test():
    pass
#end

class Selector():
    
    def send(s,cmd,expect):
        status_write('\nSending line: %s' % cmd)
        child.expect(expect, timeout=10)
        status_write('\n%s'% str(child.before))
        returncode = child.sendline(cmd)
        status_write('\nReturn Code:%s' % str(returncode))
        return returncode,child.before,child.readline
    #end

    def Session(s):
        global child
        status_write('\nStarting Xen Guest OS installer')
        child = pexpect.spawn('sudo vm-install')
    #end

    def operatingSys(s,operatingSystem):
        if operatingSystem is None:
            operatingSystem = 'rhel5_u5_64bit'
        status_write('\nSelecting OS choice: %s' % operatingSystem)
        response = s.send('3','>')
        if response[0] != 2:
            status_write('\nFailed option: '\
            +'operating system. OUTPUT: %s' % str(response[2]))
    #end

    def paraOrFull(s):
        status_write('\nSelecting Full Virtualization...')
        response = s.send('1','>')
        if response[0] != 2:
            status_write('\nfailed to select full virtualization')
        #status_write('\n%s' % response[2])
    #end

    def pxeBoot(s):
        status_write('\nSelecting PXE boot...')
        response = s.send('Y','>')
        if response[0] != 2:
            status_write('\nfailed to select PXE boot option')
        #status_write('\n%s' % response[2])
    #end

    def name(s):
        global machineName
        machineName =''
        status_write('\nSelecting name:')
        if operatingSystem is '': machineName='rhel5_u5_64bit'
        response = s.send(machineName,'>')
        if response[0] != 15:
            status_write('\nfailed to select a valid name')
        #status_write('\n%s' % response[2])
    #end
    
    def numOfProcs(s,arg):
        status_write('\nChoosing number of processors:')
        if arg is None:
            procs = child.before.split('[')[1].replace(']','')
        else: procs = arg
        response = s.send(procs,'>')
        if response[0] != 2:
            status_write('\nfailed to select a valid name')
        #status_write('\n%s' % response[2])
    #end

    def memory(s,arg):
        status_write('\nSelecting memory configuration:')
        if arg is None:
            mem = child.before.split('[')[1].replace(']','')
        else: mem =arg
        response = s.send(mem,'>')
        if response[0] is not 4:
            status_write('\nfailed to select a valid memory cnfg')
        #status_write('\n%s' % response[2])
    #end

    def graphics(s,arg):
        status_write('\nSelecting graphics:')
        if arg is None:
            option = '3'
        else: option = arg
        response = s.send(option,'>')
        if response[0] is not 2:
            status_write('\nfailed to select graphics')
        #status_write('\n%s' % response[2])
    #end

    def additionalVirtNetAdapter(s):
        status_write('\nSelecting additional network adapter:')
        response = s.send('y','>')
        if response[0] is not 2:
            status_write('\nfailed to choose no to addtional virt disk')
        #status_write('\n%s' % response[2])
    #end

    def virtDiskType(s):
        status_write('\nChoosing storage based on type:')
        response = s.send('3','>')
        if response[0] is not 2:
            status_write('\nfailed to choose a virtual disk type')
        #status_write('\n%s' % response[2])
    #end

    def virtDiskOption(s):
        status_write('\nChoosing storage:')
        response = s.send('y','>')
        if response[0] is not 2:
            status_write('\nfailed to choose a virtual disk')
        #status_write('\n%s' % response[2])
    #end

    def virtDiskDirectory(s):
        status_write('\nselecting virtual disk directory:')
        #virtDir = child.before.split('[')[1].replace(']','')
        response = s.send("/var/lib/xen/images/"+machineName+"/hda",'>')
        if response[0] is not 39:
            status_write('\nfailed to choose a virtual disk directory')
        #status_write('\n%s' % response[2])
    #end

    def virtDiskSize(s):
        status_write('\nChoosing disk size:')
        size = child.before.split('[')[1].replace(']','')
        response = s.send('10','>')
        if response[0] is not 3:
            status_write('\nfailed to choose a virtual disk size')
        #status_write('\n%s' % response[2])
    #end 

    def additionalVirtDisk(s):
        status_write('\nadditional virtual disk:')
        response = s.send('n','>')
        if response[0] is not 2:
            status_write('\nfailed to choose no to addtional virt disk')
        #status_write('\n%s' % response[2])
    #end
    
    def virtNetAdapterType(s):
        status_write('\nChoosing adapter type:')
        response = s.send('1','>')
        if response[0] is not 2:
            status_write('\nfailed to choose no to addtional virt disk')
        #status_write('\n%s' % response[2])
    #end

    def addVirtNetAdapter2(s):
        status_write('\nChoosing no to additional network adapter:')
        response = s.send('n','>')
        if response[0] is not 2:
            status_write('\nfailed to choose no to addtional virt disk')
        status_write('\n%s' % response[2])
    #end

#end

class PXESetup(threading.Thread):

    def createNewMachine(s):
        cmd = 'virst create /root/GuestOsConfig.xml'
        returnCode,output = commands.getstatusoutput(cmd)
        status_write('\nOutput:%s' % output)
        if returnCode is not '0':
            status_write('\nGuest OS creation failed\nTEST FAILED')
            sys.exit()
        else:
            status_write('\nguest machine added...')
    #end

    def shutDownCurrentGuestOS(s,number):
        cmd = 'virsh shutdown '+number
        returnCode, output = commands.getstatusoutput(cmd)
        status_write('\nOutput: %s' % output)
        if returnCode is not '0':
            status_write('\nShutdown command failed\nTEST FAILED')
            sys.exit()
        else:
            status_write('\nshutdown succeeded...')
    #end

    def touchHDAFile(s):
        open('/var/lib/xen/images/'\
        +machineName+'/hda','w').write('')
    #end

    def editXMLStartOptions(s):
        info = open('/root/GuestOsConfig.xml').read()
        info = info.replace('destroy','restart')
        open('/root/GuestOsConfig.xml','w').write(info)
    #end

    def mountPXE(s):
        try:
            if os.path.exists('/pxe') == False:
                os.mkdir('/pxe')
            os.popen('mount 10.10.1.1:/tftpboot /pxe')
        except Exception as e:
            status_write(str(e)+'\nTEST FAILED')
            sys.exit()
    #end
    
    def createBootFile(s,mac):
        status_write('\nCreating Boot image...')
        info =  'default os_install\n' \
        +'prompt 1\n'\
        +'timeout 2\n'\
        +'display install-message\n'\
        +'label os_install\n\n'\

	+'kernel '+os+'-vmlinuz'\
	+'append noipv6 noreboot=1 '\
        +'ks=nfs:10.10.201.58:/data/'+os+'/kickstart.cfg '\
        +'initrd='+os+'-initrd.img devfs=nomount ramdisk_size=9216'\
        'ksdevice=eth0 console=tty1'
        open('01-'+mac,'w').write(info)
        status_write('\n%s' % info)
        try:
            status_write('\nCopying to server...')
            shutil.copy('01-'+mac,'/pxe/pxelinux.cfg/')
        except Exception as e:
            status_write('\n%s\nTEST FAILED' % str(e))
    #end

    def grabDomainNumber(s):
        status_write('\nGrabbing Domain number...')
        list = os.popen('virsh list').read()
        domainList = re.findall('\S\D*'+machineName,list)
        domainNumber = domainList[len(domainList)-1].split()[0]
        status_write('\nFound: %s' % str(domainNumber))
        return domainNumber
    #end

    def grabMacAddress(s,domNumber):
        status_write('\nMAC Address...')
        data = os.popen('virsh dumpxml '+domNumber).read()
        status_write('XML CONFIG:\n%s\n' % str(data))
        open('/root/GuestOsConfig.xml','w').write(data)
        macData = re.findall('\S*mac address*.',data)
        macAddress = macData[0].split('=')[1].replace("'",'')[:-2]
        status_write('\nfound: %s' % str(macAddress))
        return macAddress
    #end

    def check4MachineRunning(s,number):
        out = os.popen('virsh domstate '+number).read()
        if 'running' in out:
            status_write('Domin is currently running...')
        else:
            status_write('\nFailed to restart domain..\nTEST FAILED')
    #end
    
    def mountCompletionDirectory(s):
        try:
            if os.path.exits('/mnt/complete/') is 'False':
                os.mkdir('/mnt/complete/')
                status_write('\n%s\nTEST FAILED' % str(e))
            os.system('mount 10.10.201.110:/var/www/html/queue/ '\
            +'/mnt/complete/')
        except Exception as e:
            status_write('\n%s\nTEST FAILED' % str(e))
    #end

    def writeOSInfo(s):
        status_write('\nRetrieving OS info:')
        item = s.grabDomainNumber()
        domInfo = os.popen('virsh dominfo '+item).read()
        status_write('\nOS info:%s\nTEST PASSED' % domInfo)
        sys.exit()
    #end

    def waitForCompletion(s,mac):
        startTime = time.time()
        currentTime = time.strftime('%H:%M', time.localtime())
        endTime = time.strftime('%H:%M', time.localtime(startTime + 60 * 60))
        status_write('\nCurrent Time:%s\n')

        while currentTime <= endTime:
            time.sleep(5*60)
            status_write('\nwaiting for install to complete...')
            if os.path.exists('/mnt/complete/01-'+mac):
                status_write('\nInstallation complete!')
                s.writeOSInfo()
        status_write('\nOS install did not complete in '\
        +'reasonable time\nTEST FAILED')
    #end

    def run(s):
        time.sleep(30)
        status_write('\nStarting XEND....')
        if os.system('xend start') is not 0: 
            status_write('\nFailed to start xend daemon\nTEST FAILED')
        time.sleep(5)
        status_write('\nGrabbing MAC address created by XEN...')
        try:
            mac = s.grabMacAddress(s.grabDomainNumber())
            s.mountPXE()
            s.createBootFile(mac)
            s.editXMLStartOptions()
            s.touchHDAFile()
            s.shutdownCurrentGuestOS(s.grabDomainNumber())
            s.createNewMachine()
            s.check4MachineRunning(s.grabDomainNumber())
            s.waitForCompletion(mac)
        except Exception as e: 
            status_write('\nfailure:%s\nTEST FAILED' % str(e))
            sys.exit()
    #end

    def __init__(s):
        threading.Thread.__init__(s)

def configVirtMachine():
    status_write('\nSetting up Guest OS...')
    status_write('\n'+('='*100))
    select.Session()
    select.operatingSys(os)
    status_write('\nChecking for para and full virtualization options...')
    if 'para' in child.before.lower():
        status_write('\nfound options for this OS')
        select.paraOrFull()
    else: status_write('\nNo options for this OS')
    select.pxeBoot()
    select.name()
    select.memory('128')
    select.memory('512')
    select.numOfProcs('1')
    select.graphics('3')
    select.virtDiskOption()
    select.virtDiskType()
    select.virtDiskDirectory()
    select.virtDiskSize()
    select.additionalVirtDisk()
    select.additionalVirtNetAdapter()
    select.virtNetAdapterType()
    status_write('\nSetting up PXE info...')
    status_write('\n'+('*'*100))
    setup.start()
    select.addVirtNetAdapter2()
#end

def main():
    global setup
    global select
    global timer
    global operatingSystem
    global processors
    global memory
    global graphics

    setup  = PXESetup()
    select = Selector()
    test   = Test()
  
    operatingSystem=''
    
    try:
        operatingSystem = sys.argv[3].split('os=')[1]
    except Exception as e: status_write('\nNo os selection.')

    configVirtMachine()



if __name__ == "__main__":
    main();
