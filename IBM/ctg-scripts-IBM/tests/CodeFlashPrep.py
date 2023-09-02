__author__="k. born"
__date__ ="18mar11"
''' The purpose of this script is to prepare the system for flashing by running the following:
        1.  Sync the IMM and OS time to central NTP server
        2.  Pull a baseline FFDC
        3.  Clear all of the system logs (Web/SEL)
        4.  Flash the system to current levels supplied by user
        5.  Flash the uEFI backup to n-1
        6.  Configure IMM for generic SNMP
        7.  ....
    If this script fails any portion then the SUT will be not be in the correct state to flash'''
from kickstart_script import status_write,reboot,mount_code_dir
import os
import sys
#PREREQ=FlashImports.py
#TEST PASSED
#TEST FAILED
class timeSync():
    '''This will hopefully be added to kickstart'''
    pass
#end

class Setup():
    def superGlobal(s):
        global dir
        global flashDir
        global vmvar
        global locallog
        global failData
        global failDir
        global mpxlogs
        global syspath
        global codeDir
        global immIp
        global osType
        global osArch
        
        immIp = sys.argv[1].split('-')[0]
        if 'lin' in sys.platform:
            dir = '/root/'
            flashDir = '/flashProject/'
            cmd2 = 'cat /etc/issue'
            vmvar = os.popen(cmd2).read()
            locallog = '/root/localflashlog.log'
            failData= '/mnt/LOGS/scriptLogs/%s' %sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'/'
            failDir = sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'/'
            mpxlogs = '/MPx/logs/'
            syspath = '/'
            codeDir = '/root/code/'
            osType = 'linux'
            osArch = ''
            status_write('\nScript Vars:\n%s\n%s' %(flashDir,failData))

        else:
            dir = 'c:\\'
            flashDir = 'c:\\flashProject\\'
            locallog = 'c:\\localflashlog.log'
            failData = 's:\\logs\\flashProjectData\\scriptLogs\\%s' %sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'\\'
            failDir = sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'\\'
            mpxlogs = 'c:\\MPx\logs\\'
            syspath = '\\'
            codeDir = 'c:\\code\\'
            osType = 'windows'
            osArch = ''
            status_write('\nScript Vars:\n%s\n%s' %(flashDir,failData))
    #end
class WikiGrab():
    def asu(s):
        asupath = wikitoolspath+syspath+'asu'
        asuList = os.listdir(asupath)
        asuList.sort()
        asulen = len(asuList)
        staus_write('\nHere is the asu list:\n%s' %str(asuList))
        status_write('\nHere is the latest asu:')
        latestasu = asulist[asulen]
        status_write('\n%s' %str(latestasu))
        

    #end
#end

def main():
    import FlashImports
    global wikitoolspath
    global wikicodespath
    global sestup
    global wiki
    
    setup = Setup()
    wiki = WikiGrab()
    
    
    status_write('\nRunning:    {%s}' %('mountWikiTools'))
    mountwikitoolsreturn = FlashImports.mountWikiTools()
    if 'pass' in mountwikitoolsreturn:
        wikitoolspath = mountwikitoolsreturn.split('#')[1]
        
    
    status_write('\nRunning:    {%s}' %('mountwikiCodes'))
    mountwikicodesreturn = FlashImports.mountWikiCodes()
    if 'pass' in mountwikicodesreturn:
        wikicodespath = mountwikicodesreturn.split('#')[1]
    
    wiki.asu()
    status_write('\nTEST PASSED')

if __name__ == "__main__":
    main()