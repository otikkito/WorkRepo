__author__="k. born"
__date__ ="17mar11"
''' the purpose of this file is to be used as a place holder for commonly used functions'''
from kickstart_script import status_write,reboot,mount_code_dir
#TEST PASSED
#TEST FAILED
import thread
import os.path
from os.path import isfile
import os
import sys
import shutil
import commands
import urllib
import time
import re
import tarfile
import platform
import telnetlib
import threading

def getWEL(url, logDir):
    status_write('\nGrabbing WEL at %s' %url)
    try:
        ip = url
        cel = telnetlib.Telnet(ip)
        status_write('\nSending login')
        cel.read_until('login :',30)
        cel.write('USERID'+'\r\n')
        cel.read_until('Password:',30)
        status_write('\nSending pssword')
        cel.write('PASSW0RD'+'\r\n')
        time.sleep(5)
        info = ''
        #START READ LOOP
        status_write('\nCurrent time before READ is:  {%s}' %time.ctime())
        inc=1
        while True:
            status_write('\nReadloop:   %s' %inc)
            cellInfo = cel.read_until('system>')
            cel.write('readlog'+'\r\n')
            if cellInfo not in info:
                info = info+cellInfo
                inc +=1
            else: break
        status_write('\nCurrent time after READ is:  {%s}' %time.ctime())
        cel.read_until('system>',30)
        cel.write('exit'+'\r\n')
        status_write(''*100)
        info.strip('system>readlog')
        status_write('\nCEL:\n%s' % str(info))
        status_write('#'*100)
        open(logDir+'WELData.log', 'w').write(str(info))
        heinousFailure = cel.msg(9)
        status_write('\nHere is the HF-Data:\n%s\n' %str(heinousFailure))
        return 'pass'
    except Exception as e:
        status_write('\nThere was a failure gathering WEL data:\n%s' %e)
        return 'fail\n%s' %e


#end

def clearWEL(url):
    status_write('\nClearing WEL')
    try:
        ip = url
        cel = telnetlib.Telnet(ip)
        cel.set_debuglevel(9)
        status_write('\nSending login')
        cel.read_until('login :')
        cel.write('USERID'+'\r\n')
        status_write('\nSending pssword')
        cel.read_until('Password:')
        cel.write('PASSW0RD'+'\r\n')
        cel.read_until('system>')
        status_write('\nSending clear')
        cel.write('clearlog'+'\r\n')
        cel.read_until('system>')
        cel.write('exit'+'\r\n')
        heinousFailure = cel.msg(9)
        status_write('\n%s\n' %str(heinousFailure))
        return 'pass'
    except Exception as e:
        status_write('\nThere was a failure clearing WEL:\n%s' %e)
        return 'fail\n%s' %e
#end

def getVpd(url):
    global vpdDataInfo

    try:
        host = url
        userid = 'USERID'
        passwd = 'PASSW0RD'

        status_write('\nConnecting to: %s' %host)
        ###Removed 600 timeout
        tn = telnetlib.Telnet(host)
        tn.set_debuglevel(9)
        status_write('\nSending login')
        tn.read_until(':')
        tn.write(userid+'\n')
        status_write('\nSending pssword')
        tn.read_until(':')
        tn.write(passwd+'\n')
        tn.read_until('>')
        status_write('\nSleeping and then Sending command')
        time.sleep(5)
        status_write('\nGetting MT-MN-SN')
        tn.write('vpd sys\n')
        var1 = tn.read_until('>')
        if len(var1) > 0:
            status_write('\n%s\n' %var1)
        else:
            status_write('\nUnable to get MT-MN-SN....\n%s' %var1)
        tn.write('vpd fw\n')
        vpdDataInfo = tn.read_until('>')
        if len(vpdDataInfo) > 0:
            status_write('\n%s\n' %vpdDataInfo)
            return str(vpdDataInfo)
        else:
            status_write('\nUnable to get vpd\n%s' %vpdDataInfo)
            return 'fail\n%s' %str(vpdDataInfo)
        tn.write('exit\n')
        status_write(str(tn.read_all()))
        heinousFailure = cel.msg(9)
        status_write('\n%s\n' %str(heinousFailure))
    except Exception as e:
        status_write('\nThere was a failure gathering VPD data:\n%s' %e)
        return 'fail\n%s' %e

#end

def processVpd(datatoprocess, logDir):

    status_write('\nProcessing VPD info')
    vpdList = glCodeList
    vpdFile = 'flashlog.txt'

    for vpdcheck in vpdList:
        #status_write(str('\n%s\n' %vpdcheck[1]))
        if vpdcheck[1].lower() not in str(datatoprocess).lower():
            status_write('\nLooking for %s, it was not found ERROR!!' %vpdcheck[1])
            open(logDir+vpdFile, 'a').write('\nVPD check for %s fails' %vpdcheck[1])
        else:
            status_write('\nLooking for %s, it was found Success!!!' %vpdcheck[1])
            open(logDir+vpdFile, 'a').write('\nVPD check for %s is a pass' %vpdcheck[1])
    #end
#end
def getFFDCOOB(ffdcip):
    ''' this will call a php page to automatically generate FFDC and return pass/fail'''
            
    ffdcurl = 'http://10.10.201.110/jeffMPHP/generateFFDC.php'
    status_write('\nRunning command to generate FFDC via OOB on %s, please this can take up to 5 miutes....' %ffdcip)
    data = urllib.urlopen(ffdcurl+'?ip='+ffdcip).read()
    
    if 'fail' in str(data):
        status_write('\nOOB FFDC generation has finished, check the following for data:\n%s' %str('https://fvtnotifier.raleigh.ibm.com/logs/ffdc/data/'+ffdcip+'/'))
        status_write('\nFFDC should be located by IP of system and then by date/time')
        status_write('\nERROR Detected while generating OOB-FFDC!!\n%s' %str(data))
        return 'fail'
    else:
        status_write('\nOOB FFDC generation has finished, check the following for data:\n%s' %str('https://fvtnotifier.raleigh.ibm.com/logs/ffdc/data/'+ffdcip+'/'))
        status_write('\nFFDC should be located by IP of system and then by date/time')
        return 'pass'
#end
def mountWikiTools():
    global wikiTooolsPath
    status_write('\nMounting wikiTools...\n')
    if 'linux' in sys.platform:
        if os.path.isdir('/mnt/wikiTools/'): pass
        else: os.mkdir('/mnt/wikiTools')
        if os.path.ismount('/mnt/wikiTools/'):
            return 'pass#/mnt/wikiTools/'
        else:
            try:
                os.popen('mount -rw 10.10.201.136:/mnt/backup/tools /mnt/wikiTools/')
                wikiToolsPath = '/mnt/wikiTools/'
                return 'pass#%s' %wikiToolsPath
                #return 'pass'
            except Exception as e:
                return 'failed to mount wiki\n%s' %e
                #status_write('\nFailed to mount share for UXLite...\n%s\nTEST FAILED' %e)

    else:
        if os.path.isdir('f:\\'): pass
        else:
            x = 0
            while x < 3:
                try:
                    os.system('net use f: \\\\10.10.201.136\\tools')
                    wikiToolsPath = 'f:\\'
                    return 'pass#%s' %wikiToolsPath
                    #return 'pass'
                    break
                except Exception as e:
                    status_write('\nAttempt to mount wiki share failed, retrying: %s\nerror:\n' %(str(x),e))
                    x +=1
                    time.sleep(15)
                    status_write('\nSleeping\n')
                if x ==3:
                    return 'failed to mount wiki'
                    break
#end
def mountWikiCodes():
    global wikiCodesPath
    status_write('\nMounting wikiCodes...\n')
    if 'linux' in sys.platform:
        if os.path.isdir('/mnt/wikiCodes/'): pass
        else: os.mkdir('/mnt/wikiCodes')
        if os.path.ismount('/mnt/wikiCodes/'):
            return 'pass#/mnt/wikiCodes/'
        else:
            try:
                os.popen('mount -rw 10.10.201.136:/mnt/backup/codes /mnt/wikiCodes/')
                wikiCodesPath = '/mnt/wikiCodes/'
                return 'pass#%s' %wikiCodesPath
                #return 'pass'
            except Exception as e:
                return 'failed to mount wiki\n%s' %e
                #status_write('\nFailed to mount share...\n%s\nTEST FAILED' %e)

    else:
        if os.path.isdir('g:\\'): pass
        else:
            x = 0
            while x < 3:
                try:
                    os.system('net use g: \\\\10.10.201.136\\codes')
                    wikiCodesPath = 'g:\\'
                    return 'pass#%s' %wikiCodesPath
                    #return 'pass'
                    break
                except Exception as e:
                    status_write('\nAttempt to mount wiki share failed, retrying: %s\nerror:\n' %(str(x),e))
                    x +=1
                    time.sleep(15)
                    status_write('\nSleeping\n')
                if x ==3:
                    return 'failed to mount wiki'
                    break
#end