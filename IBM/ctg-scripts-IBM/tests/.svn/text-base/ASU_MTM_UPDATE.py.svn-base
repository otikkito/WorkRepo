#! /usr/bin/python

__author__="J. MARCOM"
__date__ ="$Apr 13, 2010 9:19:53 AM$"

import os
import re
import platform
import sys
import shutil
import random
import filecmp
import time
from subprocess import Popen,PIPE
from kickstart_script import status_write,mount_code_dir,reboot

class Asu():

    def searchString(s,lvl):
        if distro is 'linux':
            return 'ls '+mount_code_dir()+' | grep ibm '\
            +'| grep asu | grep '+lvl+' | grep linux | grep '\
            +arch+' | grep .tgz'
        else:
            return 'dir /B /O '+mount_code_dir()+' | find "ibm" '\
            +'| find "asu" | find "'+lvl+'" | find "windows" | find "'\
            +arch+'" | find "exe"'
    #ends

    def asuFile(s,lvl):
        status_write('\nSearching for asu level:%s...' % lvl)
        string  = s.searchString(lvl)
        asuFile = os.popen(string).read()

        if asuFile != '': return asuFile
        else: status_write('\nCould not find code on server. '\
        +'Seach String used:%s\nTEST FAILED' % string)
    #end

    def grab(s,lvl):
        file = s.asuFile(lvl).strip('\n')
        status_write('\nGrabbing %s' % file)
        try: shutil.copy(mount_code_dir()+file,os.getcwd())
        except Exception as e:
            status_write('\nERROR:%s\nTEST FAILED' % str(e))
        return file
    #end

    def extract(s,file):
        status_write('\nExtracting %s...' % file)
        if distro is 'linux':
            cmd = 'tar -zxvf '+file
        else: cmd = file
        p = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
        error,output = p.communicate()
        if p.returncode is not 0:
            status_write('\nFailed to extract '\
            +'asu file %s. Output:%s\n' % (file,str(error+output)))
        else:
            status_write(str(error+output))
    #end

#end

class MTM():

    def writeCmdFailure(s,cmd,exception):
        status_write('\ncmd %s failed...REASON:%s\nTEST FAILED' % (cmd,exception))
        sys.exit()
    #end


    def getMachineInfo(s):
        try:
            cmd = s.asuCmd()+' show SYSTEM_PROD_DATA'
            status_write('\nRunning cmd: %s' % cmd)
            info = os.popen(cmd).read()
            list = re.findall('\S*SYSTEM_PROD_DATA.*', str(info))
        except Exception as e:
            s.writeCmdFailure(s.asuCmd(),str(e))
        return list
    #end

    def runCmd(s,item,value):
        endPoint = len(item[1])
        if endPoint is 0: endPoint = 3
        if 'uuid' in item[0].lower():
            value = str(randomDigits(32))
        status_write('\n'+('-')*100+'\nChanging %s to %s...'% (item[0],value))
	cmd = s.asuCmd()+' set %s %s' % (str(item[0]),(value[:endPoint]))
        output = os.popen(cmd).read()
        if 'successfully' in output:
            status_write('\nsuccess!!!!!\n'+('-')*100)
            return 'pass'
        else:
            status_write('\nFAILURE!!!!....\n'\
            +'OUTPUT:%s\nFAILURE!!!\n'% output +('-')*100 ) 
            return 'fail'
    #end

    def changeValuesBack(s):
        list = open('first.txt').readlines()
        failCount = 0
        for item in list:
            item = item.replace('\n','')
            item = item.split('=')
            state = s.runCmd(item,item[1])
            if state is 'fail': failCount += 1
        if failCount > 0:
            status_write('\nERRORS:%s...failed to change values back' % str(failCount))
            return 'fail'
        else:
            status_write('\nNo errors...')
            return 'pass'
    #end


    def changeValuesToRandomNumber(s,list):
        failCount = 0
        for item in list:
            item = item.split('=')
            value = str(random.random()).split('.')[1]
            state = s.runCmd(item,value)
            if state is 'fail': failCount += 1
        if failCount > 0:
            status_write('\nERRORS:%s...changing values back' % str(failCount))
            s.changeValuesBack()
            status_write('\nTEST FAILED')
            sys.exit()
    #end

    def compare(s):

        if filecmp.cmp('first.txt','second.txt'):
            status_write('\nhmmm...Values did not change')
            return 'fail'
        else:
            status_write('\nLooks like the values changed!..')
            return 'pass'
    #end

    def writeInfo(s,list,text):
        status_write('\nCurrent MTM INFO:')
        if len(list) is 0: 
            status_write('\nASU failed to return values\nTEST FAILED')
            sys.exit()
        for item in list:
            open(text+'.txt','a').write(str(item)+'\n')
        status_write('\n%s' % str(open(text+'.txt').read()))
    #end

    
    def asuCmd(s):
        if '64' in arch: ext ='64'
        else: ext = ''

        if distro is 'linux':
            return './asu'+ext
        else:
            return'asu'+ext+'.exe'
    #end
#end

def check4PreviousRun():
    if 'linux' in sys.platform:
        root = '/root/'
    else: root = 'c:\\'
    if os.path.isfile(root+'second.txt'):
        if 'fail' in open(root+'status.txt').read():
            status_write('\nTEST FAILED')
        else:
            status_write('\nTEST PASSED')
        sys.exit()

    if os.path.isfile(root+'first.txt'):
        currentInfoList = mtm.getMachineInfo()
        mtm.writeInfo(currentInfoList,'second')
        status_write(('=')*100)
        state = mtm.compare()
        state2 = mtm.changeValuesBack()
        status_write('\nRebooting for new values to take effect')
        
	open(root+'status.txt','w').write('\n%s\n%s' % (state,state2))
        reboot()
#end


def getPlatformInfo():
    global distro
    global arch
    if 'lin' in sys.platform:
        distro = 'linux'
    else: distro = 'windows'

    if '32' in platform.architecture()[0]:
        arch = 'i686'
    else:
        arch = 'x86-64'
#end

def randomDigits(digits):
    lower = 10**(digits-1)
    upper = 10**digits - 1
    return random.randint(lower, upper)
#end

def main():
    global mtm
    asu = Asu()
    mtm = MTM()

    asuLvl = sys.argv[3].split('=')[1]
    
    
    getPlatformInfo()
    check4PreviousRun()
    time.sleep(10)
    asu.extract(asu.grab(asuLvl))
    status_write(('=')*100)
    currentInfoList = mtm.getMachineInfo()
    mtm.writeInfo(currentInfoList,'first')
    status_write(('=')*100)
    mtm.changeValuesToRandomNumber(currentInfoList)
    reboot()


if __name__ == "__main__":
    main();
