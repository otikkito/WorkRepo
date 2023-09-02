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
import platform
import commands
import urllib
import time
import re
import shutil
import os.path
from os.path import isfile
import telnetlib
import threading
from subprocess import Popen,PIPE
#PREREQ=FlashImports.py
#TEST PASSED
#TEST FAILED
class timeSync():
    '''This will hopefully be added to kickstart'''
    pass
#end
class Setup():
    
    def rebootCheck(s):

        status_write('\nRunning reboot check')
        if os.path.isfile(flashDir+'removeme.txt'):
            #running for the second time.. flashes have completed
            status_write('\nWe found:%s%s starting afterRestart function.....' %(flashDir,'removeme.txt'))
            worker.afterRestart()
        else:
            #running for the first time.. writing file
            #open(flashDir+'removeme.txt', 'w').write('Remove me!!!\n')
            status_write('\nWe did not find %s%s  continuing to run preFlash'%(flashDir,'removeme.txt'))
            worker.beforeRestart()
            
    #end
    
    def systemReset(s):

        status_write('\nWriting remove file')
        try: open(flashDir+'removeme.txt', 'w').write('Remove me!!!\n')
        except Exception as e: status_write('\nFailed to write removefile:\n%s' %e)
        reboot()

    #end
    
    def mountLogs(self):
        #status_write('\nMounting Logs...\n')
        if 'linux' in sys.platform:
            if os.path.isdir('/mnt/LOGS/'): pass
            else: os.mkdir('/mnt/LOGS')
            if os.path.ismount('/mnt/LOGS/'): pass
            else:
                os.popen('mount -rw 10.10.201.110:/var/www/html/logs/flashProjectData/ /mnt/LOGS/')
        else:
            if os.path.isdir('l:\\'): pass
            else:
                x = 0
                while x < 3:
                    try:
                        os.system('net use l: \\\\10.10.201.110\\web\\logs\\flashProjectData')
                        status_write('\nnet use command was a success..\n')
                        break
                    except Exception as e:
                        status_write('\nattempt to mount log share failed: %s\nerror:\n' %(str(x),e))
                        x +=1
                        time.sleep(15)
                        status_write('\nsleeping\n')

                    if x ==3:
                        status_write('\nTired to mount log share 3x with fails..unable to continue..\nTEST FAILED')
                        break
    #end
    
    def theLog(self,logfile,data):
        #status_write(setup.htmlhr('yellow'))
        #status_write('\nRunning theLog....')
        '''this will attempt to open the logfile and write log data'''
        try:
            #status_write('\nrunning inside try/except...this is try...')
            open(logfile, 'a').write(data)
            #status_write(setup.htmltags('pass'))
            return 'pass'
        except Exception as e:
            #status_write('\nFailed writing data to logFile...:')
            #status_write(setup.htmltags('fail'))
            setup.htmlhr('red')
            status_write(preFlashDir+'scriptlog.log','\nWriting to {%s} has failed, here is why:\n%s' %(logfile,e))
            setup.htmlhr('red')
            setup.theLog(preFlashDir+'scriptlog.log','\nWriting to {%s} has failed, here is why:\n%s' %(logfile,e))
            return 'fail'
    #end
        
    
    def theSleeper(self,timevar):
        status_write('\nSleeping for %s seconds.....'%timevar)
        inc = 1
        while inc < timevar:
            time.sleep(inc)
            status_write('===>  %s seconds.' %inc)
            inc +=1
    
    def configOptions(self):
        newList = []
        status_write('\nProcessing vars passed to script, if any.')
                
        newArgs = sys.argv[3].replace('@', ' ').split(' ')
        for item in newArgs: newList.append(item.split('='))
        if 'no_vars_passed' not in item:
            status_write('\nLooks like we have vars:')
            for item in newList:
                status_write('\n%s' %str(item))
        else:
            status_write('\nLooks like we have NO vars:')
            for item in newList:
                status_write('\n%s' %str(item))
            
        if 'uefi' in newList:
            var = newList.index('uefi')
            var2 = newList[var+1].split(' ')[0]
            codeList.append(var2)
        else:
            uefiLevel = 'DontRun'
    
        if 'imm' in newList:
            var = newList.index('imm')
            var2 = newList[var+1].split(' ')[0]
            codeList.append(var2)
        else:
            immLevel = 'DontRun'
    
        if 'dsa' in newList:
            var = newList.index('dsa')
            var2 = newList[var+1].split(' ')[0]
            codeList.append(var2)
        else:
            dsaLevel = 'DontRun'
    
        if 'fpga' in newList:
            var = newList.index('fpga')
            var2 = newList[var+1].split(' ')[0]
            codeList.append(var2)
        else:
            fpgaLevel = 'DontRun'
        
        global glCodeList
        glCodeList = newList
        
    
                
        for item in newList:
            
            global varurlList
            global stateis            
                
            if 'systemstate' in item:
                removeME = newList.index(item)
                newList.pop(int(removeME))
                if 'multinode' in item[1]:
                    varurlList = ['169.254.95.118', '169.254.96.118']
                    stateis = 'multinode'
    
                if 'singlenode' in item[1]:
                    varurlList = ['169.254.95.118']
                    stateis = 'dontrun'
    
                if 'mechaking' in item[1]:
                    varurlList = ['169.254.95.118']
                    stateis = 'mechaking'
                
                if 'exa' in item[1]:
                    varurlList = ['169.254.95.118','169.254.96.118']
                    stateis = 'exa'

    
        for stoponerror in newList:
            if 'stoponerror' in stoponerror:
                soeRemove = newList.index(stress)
                newList.pop(int(soeRemove))
                if 'yes' in stoponerror[1]:
                    soe = 'yes'
                    status_write('\nEnabling stop_on_error')
                else:
                    soe = 'no'
                    status_write('\nDisabling stop_on_error')
    #end
    
    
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
        global fileExt
        global preFlashDir
        
        immIp = sys.argv[1].split('-')[0]
        sysarch = platform.architecture()
        if '64' in str(sysarch):
            osArch = '64'
        else:
            osArch = '32'
            

        
        status_write('\nHere is sysarch: {%s}, here is osArch:   {%s}' %(str(sysarch),str(osArch)))
        
        if 'lin' in sys.platform:
            dir = '/root/'
            flashDir = '/flashProject/'
            cmd2 = 'cat /etc/issue'
            vmvar = os.popen(cmd2).read()
            locallog = '/root/localflashlog.log'
            failData= '/mnt/LOGS/scriptLogs/%s' %sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'/'
            failDir = sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')
            mpxlogs = '/MPx/logs/'
            syspath = '/'
            codeDir = '/root/code/'
            osType = 'linux'
            fileExt = '.bin'
            preFlashDir = '/root/preflash/'
            status_write('\nScript Vars:\n%s\n%s' %(flashDir,failData))


        else:
            dir = 'c:\\'
            flashDir = 'c:\\flashProject\\'
            locallog = 'c:\\localflashlog.log'
            failData = 's:\\logs\\flashProjectData\\scriptLogs\\%s' %sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')+'\\'
            failDir = sys.argv[1].replace('.', '-')+'_'+sys.argv[2].replace('_', '-')
            mpxlogs = 'c:\\MPx\logs\\'
            syspath = '\\'
            codeDir = 'c:\\code\\'
            osType = 'windows'
            fileExt = '.exe'
            preFlashDir = 'c:\\preflash\\'
            status_write('\nScript Vars:\n%s\n%s' %(flashDir,failData))
    #end
    
    def htmltags(self, pfdata,datatoreturn=None):
        #status_write('\nrunning htmltags, var passed was:\n%s' %str(colortag))
        #colortag.split('#')
        #status_write('\ncolortag[0]:\n%s' %str(colortag[0]))
        #status_write('\ncolortag[1]:\n%s' %str(colortag[1]))
        #return str('<font color="%s">%s/font>' %(colortag[0],colortag[1]))
        #return str("<font color='"+colortag[0]+"'>"+colortag[1]+"/font>")   
        #status_write('<font color="%s">%s</font>' %(str(colortag[0]),str(colortag[1])))
        if pfdata == 'pass':
            return ('                   ========>    <font color="green">Command was a success!!!</font> ')
        else:
            return ('                   ========>    <font color="red">Command was a failure.\n%s</font> ' %str(datatoreturn)) 
    #end
    def htmlhr(self,rowcolor):
        return str("<hr color='"+rowcolor+"'>")
    #end
    
    def dirCreator(s, dirToCreate):
        if os.path.isdir(dirToCreate):
            #status_write('\n%s exists.\n' %dirToCreate)
            return 'exist'
        else:
            try:
                os.mkdir(dirToCreate)
                #status_write('\nCreated %s' %dirToCreate)
                return 'pass'
            except Exception as e:
                #status_write('creation of failData bombed..:\n%s' %e)
                return 'fail\n%s' %e
    #end
    
    def cmdRunner(self,cmdToRun):
        
        cmdRunning = Popen(cmdToRun,stderr=PIPE,stdout=PIPE,shell=True)
        output, error = cmdRunning.communicate()
        cmdRunning.wait()
        outReader = output+'\nRETCODE:    '+error
        return outReader
        
        #end
#    #end
class WikiGrab():
    
    def toolsMounter(self):
        global wikitoolspath
        status_write('\nRunning:    {%s}' %('mountWikiTools'))
        mountwikitoolsreturn = FlashImports.mountWikiTools()
        if 'pass' in mountwikitoolsreturn:
            wikitoolspath = mountwikitoolsreturn.split('#')[1]
        else:
            status_write('\nMounting of wikitools has failed:\n%s' %str(mountwikitoolsreturn))
    #end
    
    def codesMounter(self): 
        global wikicodespath
        status_write('\nRunning:    {%s}' %('mountwikiCodes'))
        mountwikicodesreturn = FlashImports.mountWikiCodes()
        #status_write('\n%s' %str(mountwikicodesreturn))
        if 'pass' in mountwikicodesreturn:
            wikicodespath = mountwikicodesreturn.split('#')[1]
        else:
            status_write('\nMounting of wikitools has failed:\n%s' %str(mountwikicodesreturn))
    #end
    
    def asu(s):
        global linasu
        global winasu
        global cmdAsu
        asupath = wikitoolspath+syspath+'asu'
        asuList = os.listdir(asupath)
        asuList.sort()
        asulen = len(asuList)
        status_write('\nHere is asulen:   {%s}' %asulen)
        status_write('\nHere is the asu list:\n%s' %str(asuList))
        status_write('\nHere is the latest asu:')
        asulen = int(asulen)-1
        latestasu = asuList[asulen]
        status_write('\n%s' %str(latestasu))
        if osArch == '64':
            arch = 'x86-64'
            linasu = 'asu64'
            winasu = 'asu64.exe'
            #fileExt = '.tgz'
        else:
            arch = 'i686'
            linasu = 'asu'
            winasu = 'asu.exe'
            #fileExt = '.tgz'
        if osType == 'linux':
            fileExt = '.tgz'
        else: fileExt = '.exe' 
        
        #if fileExt == '.bin':
        #    fileExt = '.tgz'
        asuvar = setup.dirCreator(codeDir+syspath+'asu')
        if 'fail' in asuvar:
            status_write('\nCreation of %s has failed.\n%s\nTEST FAILED' %(codeDir+syspath+'asu',str(asuvar)))
        elif 'exist' in asuvar: status_write('\n%s%s, already exists.' %(codeDir+syspath,'asu'))
        elif 'pass' in asuvar:  status_write('\n%s%s, was created.' %(codeDir+syspath,'asu'))
        
        
        #fileExt = '.tgz'
        status_write('\nWe are looking for the following:')
        #status_write('fileExt is {%s}' %fileExt)
        info = [osType,arch,fileExt,'ibm']
        inc = 0
        for item in info:
            status_write('\n%s  {%s}'%(info[inc],item))
            inc +=1
        for item in os.listdir(asupath+syspath+latestasu):
            item = item.lower()
            
            if fileExt == '.bin':
                fileExt = '.tgz'
            
            if osType in item and arch in item and fileExt in item and 'ibm' in item:
                try:
                    status_write('\nHere is item:  {%s}' %item)
                    asuFile = item
                    if asuFile not in os.listdir(codeDir+syspath+'asu'):
                        copyasu = 'yes'
                    else:
                        copyasu = 'no'
                    #status_write('\nHere is copyasu:    {%s}' %copyasu)
                    if copyasu == 'yes':
                        #shutil.copy(item, codeDir)
                        shutil.copy(asupath+syspath+latestasu+syspath+item,codeDir+syspath+'asu'+syspath+item)
                        status_write('\n%s appears to have been copied, checking locally.' %item)
                        if item in os.listdir(codeDir+syspath+'asu'):
                            status_write('\nFound it:    {%s}' %str(item))
                            extractwish = 'yes'
                        else:
                            status_write('\n%s doesnt to exist in:\n%s' %(asuFile,codeDir+syspath+'asu'))
                    else:
                        status_write('\n%s already exists, not attempting copy.' %asuFile)
                        extractwish = 'no'
                except Exception as e:
                    status_write('\nFailed to copy:  {%s} from server:\n%s' %(item,e))
            else:
                #status_write('\nThis is not the file:    {%s}' %str(item))
                pass                
        
        ''' file should be copied, need to extract...'''

            
        if osType == 'linux':
            if extractwish != 'no':
                extractvar = setup.cmdRunner('tar -zxvvf %s  -C %s '%(codeDir+syspath+'asu'+syspath+asuFile,codeDir+syspath+'asu'+syspath))
                status_write('\nHere is extractvar:\n%s' %str(extractvar))
            else:
                status_write('\nSince %s exists not attempting extract.' %asuFile)
            #cmdAsu = codeDir+syspath+'asu'+syspath+linasu
            cmdAsu = './%s' %linasu
            status_write('\nHere is cmdAsu:\n%s' %str(cmdAsu))
        else:
            if extractwish != 'no':
                extractvar = setup.cmdRunner('%s %s' %(codeDir+syspath+'asu'+syspath+asuFile, codeDir+syspath+'asu'+syspath))
                status_write('\nHere is extractvar:\n%s' %str(extractvar))
            else:
                status_write('\nSince %s exists not attempting extract.' %asuFile)
            #cmdAsu = codeDir+syspath+'asu'+syspath+winasu
            cmdAsu = winasu
            status_write('\nHere is cmdAsu:\n%s' %str(cmdAsu))

    #end
#end
class WorkerClass():
    
    def beforeRestart(self):
        status_write(setup.htmlhr('green'))
        status_write('\nRunning beforeRestart!!!')
        wiki.asu()
        
        #status_write('\nTEST PASSED')
        ''' need to change into the asu dir'''
        try:
            os.chdir(codeDir+syspath+'asu')
            status_write('\nAttempting to change into:    %s' %(codeDir+syspath+'asu'))
            dirvar = os.getcwd()
            status_write('\nCWD:    {%s}' %dirvar)
        except Exception as e:
            status_write('\nChanging into asu dir has failed:\n%s' %e)
        worker.checkimmalive()
        worker.immdefaulter()    
#        worker.asuLogGenerator()
#        worker.snmpconfig()
#        worker.contactConfig()
#        worker.alertconfig()
#        worker.immtime()    
#        worker.immlog()
#        worker.immrestart()
        setup.systemReset()
    #end
    
    def afterRestart(self):
        status_write(setup.htmlhr('yellow'))
        
        plist = []
        flist = []
        pfloglist = open(preFlashDir+'passfail.log').readlines()
        for item in pfloglist:
            if 'pass' in item:
                plist.append(item)
            elif 'fail' in item:
                flist.append(item)
        if len(flist) >= 1:
            exitCode = 'fail'
            status_write('\nflist:\n%s' %str(flist)) 
        else:
            exitCode = 'pass'

        worker.flashCleaner()
        worker.dhcpdnsCleaner()
        
        if exitCode == 'fail':
            status_write('\nSystem has been through preFlash and has FAILED, please check the provided logs for more details.\nTEST FAILED')
        else:
            status_write('\nSystem has been through preFlash and is good to go!!!\nTEST PASSED')
        
    #end
        
        
    
    def getSSHIp(s): #RETURN LOCAL IP
        print 'getting local IP of system...'
        if 'linux' in sys.platform:
            ssh_ip = str(re.findall('\S*inet addr.*.', os.popen('ifconfig eth0').read())).split()[1].split(':')[1]
        else:
            ssh_ip = str(re.findall('\d.*',os.popen('ipconfig | find "IPv4 Address"').readlines()[0])).split(':')[1].strip("]'").lstrip(' ')
        return ssh_ip
    #end
    
    def getMac(self, sstr=None):
        if sstr == None:
            macRegex = '^([a-fA-F0-9]{2}[:|\-]?){5}[a-fA-F0-9]{2}$'
        if sstr == 'macRegex2':
            macRegex = '([a-fA-F0-9]{2}[:|\-]?){6}'
        status_write('\nHere is the regex:    : %s' %macRegex)
        
        print 'getting local MAC of system...'
        if 'linux' in sys.platform:
            status_write('\nSearching for MAC in:\n%s' %(os.popen('ifconfig eth0 | grep -i hwaddr').read()))
            #macAddr = str(re.findall(macRegex, os.popen('ifconfig eth0 | grep -i hwaddr').read()))
            macvar = (os.popen('ifconfig eth0 | grep -i hwaddr').read())
            macAddr = macvar.split('HWaddr')[1]    
            
        else:
            status_write('\nSearching for MAC in:\n%s' %(os.popen('ipconfig /all | find "Physical Address"').readlines()))
            #macAddr = str(re.findall(macRegex,os.popen('ipconfig /all | find "Physical Address"').readlines()))
            macvar = os.popen('ipconfig /all | find "Physical Address"').readlines()
            #macvar.split('\n')
            maclist = []
            for item in macvar:
                if 'Physical Address. . . . . . . . . : 00-00-00-00-00-00-00' not in item:
                    maclist.append(item)
                    status_write('\nAppending:     %s    to list' %item)
            macAddr = maclist
            
        return macAddr
    
    def dhcpdnsCleaner(self,):
        ssh_ip  = worker.getSSHIp()
        macAddr = worker.getMac()
        
        '''need to add code to handle the list from winBlows....'''
        status_write('\nmacAddr type is:  %s' %str(type(macAddr)))
        
        
        status_write('\nRunning dhcpdnscleaner, macaddr is:      [%s], its len is:    _%s_' %(macAddr,len(macAddr)))
#        if len(macAddr) <=2:
#            macAddr = worker.getMac('macRegex2')
            
        stripperList = [' ', '\n']
        for macad in macAddr:
            for stripper in stripperList:
                for var in [ssh_ip,macAddr]:
                    var.strip(stripper)
                    status_write('\nJust stripped %s from %s' %(stripper,var))
        #ssh_ip.strip()
        #macAddr.strip()
        status_write('\nHere is the data for cleaning:    %s    %s' %(ssh_ip,macAddr))
        
        cleanerUrl = 'http:/10.10.1.1/dns/'
        
    
    def flashCleaner(self):
        if osType == 'linux':
            startupFile = '/root/.bashrc'
            
        else:
            startupFile = 'c:\Documents and Settings\Administrator\Start Menu\Programs\Startup\start.cmd'
            
        try:
            status_write('\nAttempting to remove startup file(s):')
            os.remove(startupFile)
            status_write(setup.htmltags('pass'))
        except Exception as e:
            status_write(setup.htmltags('fail', e))
        

        for item in [flashDir,preFlashDir,codeDir]:       
            status_write('\nAttempting to remove flash dir(s):    %s' %item)
            tmpvar = worker.notifierCopyTest(item)
            if tmpvar == 'pass':
                try:
                    status_write('\nAttempting removal of:    %s' %item)
                    shutil.rmtree(item)
                    status_write(setup.htmltags('pass'))
                except Exception as e:
                    status_write(setup.htmltags('fail', e))
            else:
                status_write('\nFailed to copy %s, this should be interesting please copy/remove manually.' %item)
    #end
    
    def notifierCopyTest(self,ffdctocopy):

        if os.path.isdir(ffdctocopy):
            try:
                status_write('\nAttempting copy of %s to %s' %(ffdctocopy, failData+'/'+ffdctocopy.replace('c:\\', '')))
                #status_write('\nSending command:\n%s %s'%(str(ffdctocopy), str(failData)))
                shutil.copytree(str(ffdctocopy), str(failData)+'/'+ffdctocopy.replace('c:\\', ''))
                #status_write('\nLink:1\nPlease see the following for  Flash / Script DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+sys.argv[1].replace('.', '-')+'_'+sys.argv[2])))
                status_write('\nPlease see the following for  Flash / Script DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
                #status_write('\nOr:\n%s' %(str('http://qtester/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
                return 'pass'
            except Exception as e:
                    status_write('\nCopy of failure data did not happen, you will need to get it manually..:\n%s\n' %e)
                    return 'fail'
        
                    
        elif os.path.isfile(ffdctocopy):  
    
            status_write('\nHere is ffdctocopy:    { %s }' %ffdctocopy)
            try:
                status_write('\nAttempting copy of %s to %s' %(str(flashDir+ffdctocopy), str(failData+ffdctocopy)))
                status_write('\nSending command:\n%s %s'%(str(flashDir+ffdctocopy), str(failData+ffdctocopy)))
                shutil.copyfile(str(flashDir+ffdctocopy), str(failData+ffdctocopy))
                status_write('\nLink:1\nPlease see the following for FFDC FAIL DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+sys.argv[1].replace('.', '-')+'_'+sys.argv[2])))
                status_write('\nLink:2\nPlease see the following for FFDC FAIL DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
                #status_write('\nOr:\n%s' %(str('http://qtester/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
                return 'pass'
            except Exception as e:
                status_write('\nCopy of %s to %s has failed\n%s' %(flashDir+ffdctocopy, failData, e))
                return 'fail'

        #status_write('\nPlease see the following for FFDC / FAIL / PASS DATA:\n%s\n' %(str('https://fvtnotifier.raleigh.ibm.com/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
        #status_write('\nOr:\n%s' %(str('http://qtester/logs/flashProjectData/scriptLogs/'+failDir.replace('\\', ''))))
    #end
    
    def asuLogGenerator(self):
        asulogbeforeimmdefault = 'asulogbeforeimmdefault.log'
        asulogafterimmdefault = 'asulogafterimmdefault.log'
        asulogcomparedefaults = 'asulogcomparedefaults.log'
        if asulogbeforeimmdefault not in os.listdir(preFlashDir):
            status_write('\nThere doesnt seem to be an existing baseline log, creating....')
            logvar1 = setup.cmdRunner(cmdAsu+' show all >> %s%s'%(preFlashDir,asulogbeforeimmdefault))
            if 'Command completed successfully.' in str(logvar1):
                status_write('                   ========>    <font color="green">Command was a success!!!</font> ')
                setup.theLog(preFlashDir+'passfail.log', '\npass')
            else:
                status_write('                   ========>    <font color="red">Command was a failure.\n%s</font> ' %(logvar1))
                setup.theLog(preFlashDir+'asulogGenerator.log', cmdAsu+' show all >> %s%s'%(preFlashDir,asulogbeforeimmdefault)+'\n'+logvar1)
                setup.theLog(preFlashDir+'passfail.log', '\nfail')

        else:
            status_write('\nThere is an existing baseline, generating new log....')
            logvar2 = setup.cmdRunner(cmdAsu+' show all >> %s%s'%(preFlashDir,asulogbeforeimmdefault))
            if 'Command completed successfully.' in str(logvar2):
                status_write('                   ========>    <font color="green">Command was a success!!!</font> ')
                setup.theLog(preFlashDir+'passfail.log', '\npass')
                status_write('\nNew log has been generated, getting default compare:')
                logvar3 = setup.cmdRunner(cmdAsu+' comparedefault  >> %s%s' %(preFlashDir,asulogcomparedefaults))
                if 'Command completed successfully.' in str(logvar3):
                    status_write('                   ========>    <font color="green">Command was a success!!!</font> ')
                    setup.theLog(preFlashDir+'passfail.log', '\npass')
                else:
                    status_write('                   ========>    <font color="red">Command was a failure.\n%s</font> ' %(logvar3))
                    setup.theLog(preFlashDir+'asulogGenerator.log', cmdAsu+' comparedefault  >> %s%s' %(preFlashDir,asulogcomparedefaults)+'\n'+logvar3)
                    setup.theLog(preFlashDir+'passfail.log', '\nfail')
            else:
                status_write('                   ========>    <font color="red">Command was a failure.\n%s</font> ' %(logvar2))
                setup.theLog(preFlashDir+'asulogGenerator.log', (cmdAsu+' show all >> %s%s'%(preFlashDir,asulogbeforeimmdefault)+'\n'+logvar2))
                setup.theLog(preFlashDir+'passfail.log', '\nfail')
    #end
    
    def immdefaulter(self):
        defaultvar = ' loaddefault  imm'
        immsbntmsk = '255.255.0.0'
        immdg = '10.10.1.1'
        immdhcp = 'Disable'
        
        asuimmip = 'IMM.HostIPAddress1'
        asuimmsbntmsk = 'IMM.HostIPSubnet1'
        asugateway = 'GatewayIPAdress1'
        asuimmdhcp = 'IMM.DHCP1'
        
        cmd1 = asuimmip+' '+immIp
        cmd2 = asuimmsbntmsk+' '+immsbntmsk
        cmd3 = asuimmdhcp+' '+immdhcp
        status_write('\n%s %s' %(cmdAsu,defaultvar))
        for cmd in [defaultvar,cmd1,cmd2,cmd3]:
            status_write('\nRunning command:    {%s %s}' %(cmdAsu,cmd))
            defaultervar = setup.cmdRunner('%s set %s' %(cmdAsu,cmd))
            if 'Command completed successfully.' in str(defaultervar):
            #status_write('\nCommand was a success!!!')
                status_write('                   ========>    <font color="green">Command was a success!!!</font> ')
                setup.theLog(preFlashDir+'passfail.log', '\npass')
            else:
                status_write('                   ========>    <font color="red">Command was a failure.\n%s</font> ' %(defaultervar))
                setup.theLog(preFlashDir+'immdefaulter.log', cmd+'\n'+defaultvar)
                setup.theLog(preFlashDir+'passfail.log', '\nfail')
        self.immrestart()
        #end       
    
    def immrestart(self):
        restartvar = '  rebootimm'
        status_write(setup.htmlhr('blue'))
        status_write('Running %s %s' %(cmdAsu,restartvar))
        immrestartvar = setup.cmdRunner('%s %s' %(cmdAsu,restartvar))
        if 'Command completed successfully.' in str(immrestartvar):
            #status_write('\nCommand was a success!!!')
            status_write('                   ========>    <font color="green">Command was a success!!!</font> ')
            setup.theLog(preFlashDir+'passfail.log', '\npass')
        else:
            status_write('                   ========>    <font color="red">Command was a failure.</font> ')
            setup.theLog(preFlashDir+'immrestart.log', cmd+'\n'+immrestartvar)
            setup.theLog(preFlashDir+'passfail.log', '\nfail')
    #end
    
    def snmpconfig(self):
        snmpagent1 = 'IMM.SNMPv1Agent Enabled'
        snmptrap1 = 'IMM.SNMPTraps Enabled'
        snmpcomm1 = 'IMM.Community_Name.1 public'
        snmpcomm2 = 'IMM.Community_Name.2 private'
        snmpcommacc1 = 'IMM.Community_AccessType.1 Get'
        snmpcommacc2 = 'IMM.Community_AccessType.2 Set'
        snmpip1 = 'IMM.Community_HostIPAddress1.1 0.0.0.0'
        snmpip2 = 'IMM.Community_HostIPAddress1.2 0.0.0.0'
        status_write(setup.htmlhr('blue'))
        status_write('Running snmp config:')
        for cmd in [snmpagent1,snmptrap1,snmpcomm1,snmpcomm2,snmpcommacc1,snmpcommacc2,snmpip1,snmpip2]:
            status_write('\nRunning cmd:  %s set %s' %(cmdAsu,cmd))
            snmpvar = setup.cmdRunner('%s set %s' %(cmdAsu,cmd))
            if 'Command completed successfully.' in str(snmpvar):
                #data = str(status_write('\nRunning cmd:  %s set %s       ========>    <font color="green">Command was a success!!!</font> ' %(cmdAsu,cmd)))
                #status_write(data)
                #status_write('\nRunning cmd:  %s set %s <"&nbsp;&nbsp;"> <"&nbsp;&nbsp;"> <"&nbsp;&nbsp;"> <font color="green">\nCommand was a success!!!</font> ' %(cmdAsu,cmd))
                #status_write('\nRunning cmd:  %s set %s       ========>    <font color="green">Command was a success!!!</font> ' %(cmdAsu,cmd))
                status_write('                                 ========>    <font color="green">Command was a success!!!</font> ')
                setup.theLog(preFlashDir+'passfail.log', '\npass')
                #status_write('\nRunning cmd:  %s set %s       ========>    <font color="green">Command was a success!!!</font> ' %(cmdAsu,cmd))
            else:
                #status_write('\nRunning cmd:  %s set %s       ========>    <font color="red">Command was a failure.\n%s</font> ' %(cmdAsu,cmd,snmpvar))
                status_write('                                 ========>    <font color="red">Command was a failure.</font> ')
                setup.theLog(preFlashDir+'snmpConfig.log', cmd+'\n'+snmpvar)
                setup.theLog(preFlashDir+'passfail.log', '\nfail')
        
#        vrfysnmpagent1 = 'Enabled'
#        vrfysnmptrap1 = 'Enabled'
#        vrfysnmpcomm1 = 'public'
#        vrfysnmpcomm2 = 'private'
#        vrfysnmpcommacc1 = 'Get'
#        vrfysnmpcommacc2 = 'Set'
#        vrfysnmpip1 = '0.0.0.0'
#        vrfysnmpip2 = '0.0.0.0'
#        for cmd in [snmpagent1,snmptrap1,snmpcomm1,snmpcomm2,snmpcommacc1,snmpcommacc2,snmpip1,snmpip2]:
#            status_write('\nRunning cmd:  %s show %s' %(cmdAsu,cmd))
#            setup.cmdRunner('%s show %s' %(cmdAsu,cmd))
            
        
    #end
    def contactConfig(self):
        
        ccimmname = 'IMM.IMMInfo_Name %s' %immIp.replace('.','-')
        cccontname = 'IMM.IMMInfo_Contact Flashproject'
        cconloc = 'IMM.IMMInfo_Location Flashproject'
        status_write(setup.htmlhr('blue'))
        status_write('Running contact config:')
        for cmd in [ccimmname,cccontname,cconloc]:
            status_write('\nRunning cmd:  %s set %s' %(cmdAsu,cmd))
            contactvar = setup.cmdRunner('%s set %s' %(cmdAsu,cmd))
            if 'Command completed successfully.' in str(contactvar):
                status_write('                   ========>    <font color="green">Command was a success!!!</font> ')
                setup.theLog(preFlashDir+'passfail.log', '\npass')
            else:
                status_write('                   ========>    <font color="red">Command was a failure.</font> ')
                setup.theLog(preFlashDir+'contactConfig.log', cmd+'\n'+contactvar)
                setup.theLog(preFlashDir+'passfail.log', '\nfail')
    #end
    def alertconfig(self):
        
        alertdnsenable = 'IMM.DNS_Enable Enable'
        alertdnspref = 'IMM.DNSPreference IPv4'
        alertdnsip1 = 'IMM.DNS_IP_Address1 10.10.1.1' 
        status_write(setup.htmlhr('blue'))
        status_write('Running alert config:')
        for cmd in [alertdnsenable,alertdnspref,alertdnsip1]:
            status_write('\nRunning cmd:  %s set %s' %(cmdAsu,cmd))
            alertvar = setup.cmdRunner('%s set %s' %(cmdAsu,cmd))
            if 'Command completed successfully.' in str(alertvar):
                status_write('                   ========>    <font color="green">Command was a success!!!</font> ')
                setup.theLog(preFlashDir+'passfail.log', '\npass')
            else:
                status_write('                   ========>    <font color="red">Command was a failure.</font>')
                setup.theLog(preFlashDir+'alertConfig.log', cmd+'\n'+alertvar)
                setup.theLog(preFlashDir+'passfail.log', '\nfail')

    #end
    def immtime(self):

        timentp1 = 'IMM.NTPAutoSynchronization Enable'
        timentphost1 = 'IMM.NTPHost 10.10.1.1'
        ##THIS NEEDS TO BE CHANGED TO WSUS
        timefreq1 = 'IMM.NTPFrequency 60'
        status_write(setup.htmlhr('blue'))
        status_write('Running imm time config:')
        for cmd in [timentphost1,timefreq1,timentp1]:
            status_write('\nRunning cmd:  %s set %s' %(cmdAsu,cmd))
            immtimevar = setup.cmdRunner('%s set %s' %(cmdAsu,cmd))
            if 'Command completed successfully.' in str(immtimevar):
                status_write('                   ========>    <font color="green">Command was a success!!!</font> ')
                setup.theLog(preFlashDir+'passfail.log', '\npass')
            else:
                status_write('                   ========>    <font color="red">Command was a failure.</font> ')
                setup.theLog(preFlashDir+'immtime.log', cmd+'\n'+immtimevar)
                setup.theLog(preFlashDir+'passfail.log', '\nfail')
    #end
    def immlog(self):
        ''' this will call the clearWel,getWel imported functions'''
        status_write(setup.htmlhr('blue'))
        status_write('Running imm log and vpd:')
        #urlList = ['169.254.95.118']
        for url in urlList:  
            status_write('\nRunning:    {%s}' %('getWel'))
            getwelreturn = FlashImports.getWEL(url, preFlashDir)
            #status_write('\nOutput:\n%s' %str(getwelreturn))
            try:
                status_write('\nWriting getwelrturn to log.')
                open(preFlashDir+syspath+'getWel.log', 'a').writelines(getwelreturn)
            except Exception as e: status_write(setup.htmltags('fail',e))
             
            status_write('\nRunning:    {%s}' %('clearWel'))
            clearwelreturn = FlashImports.clearWEL(url)
            #status_write('\nOutput:\n%s' %str(clearwelreturn))
            try:
                status_write('\nWriting clearwelreturn to log.')
                open(preFlashDir+syspath+'clearWel.log', 'a').writelines(clearwelreturn)
            except Exception as e: status_write(setup.htmltags('fail',e))
             
            status_write('\nRunning:    {%s}' %('getVpd'))
            getvpdreturn = FlashImports.getVpd(url)
            #status_write('\nOutput:    {%s}' %str(getvpdreturn))
            try:
                status_write('\nWriting getwelrturn to log.')
                open(preFlashDir+syspath+'getvpd.log', 'a').writelines(getvpdreturn)
            except Exception as e: status_write(setup.htmltags('fail',e))
            
#            status_write('\nRunning:    {%s}' %('processVPD'))
#            procvpdreturn = FlashImports.processVpd(getvpdreturn,flashDir)
#            status_write('\nOutput:    {%s}' %str(procvpdreturn))
    #end
    def grabffdc(self):
        pass
        '''this will call the getOOBFFDC imported function '''
    #end
    def checkimmalive(self):
        global urlList        
        ''' this will check to see if the imm is alive via lan over usb, and use asu to restart as needed '''
        status_write(setup.htmlhr('blue'))
        
        
        status_write('\nChecking to see if nodes was passed manually.')
        if 'varurlList' in locals() or 'varurlList' in globals():
            urlList = varurlList
            status_write('\nDetected local vars, we have IMM(s) at:    %s' %str(urlList))
        else:
            status_write('\nManual systemstate var does appear to have been passed, cheching locally.....')  
            nodevar = setup.cmdRunner('%s %s' %(cmdAsu, 'nodes'))
            status_write('\n%s' %nodevar)
            if 'System Nodes : 1' in nodevar:
                urlList = ['169.254.95.118']
                status_write('\nDetected 1node at:    %s' %str(urlList))
            elif 'System Nodes : 2' in nodevar:
                urlList = ['169.254.953118', '169.254.96.118']
                status_write('\nDetected 2node at:    %s' %str(urlList))
            
            elif 'System Nodes : 1' not in nodevar or 'System Nodes : 2' not in nodevar:
                pass
                #status_write('\nNodes was not found, please re-run with the systemstate variable.  Goodby\nTEST FAILED')    
        
        if osType == 'linux':
            pinger = 'ping -c 3'
        else:
            pinger = 'ping -n 3'
        
        for url in urlList:
            inc = 1            
            status_write('\ninc is %s at url in urlList, resetting to 1' %inc)

            
            status_write('\nAttempting to ping detected IMM(s), we will attempt up to 5 times......')
            while inc <= 5:
                #status_write('\nnow running while for inc')
                return1 = 'Packets: Sent = 3, Received = 3, Lost = 0 (0% loss)'
                return2 = '3 packets trasmitted, 3 received, 0% packet loss'

                status_write('<center><font size=3 color=blue>\nAttempt %s.</font></center>'%inc)
                status_write('\nRunning cmd:  %s' %pinger+ ' '+url)
                pingvar = setup.cmdRunner(pinger+ ' '+url)
                if return1 in str(pingvar) or return2 in str(pingvar):
                    #status_write('                   ========>    <font color="green">Command was a success!!!</font> ')
                    status_write(setup.htmltags('pass'))
                    break
                else:
                    #status_write('                   ========>    <font color="red">Command was a failure.\n%s</font> ' %(pingvar))
                    status_write(setup.htmltags('fail',' '))
                    logvar = setup.theLog(preFlashDir+'pinglog.log','Cmd:  %s    has failed:\n%s' %(pinger+ ' '+url,pingvar))
                    if 'pass' in logvar:
                        status_write(setup.htmltags('pass'))
                    setup.theSleeper(5)
                    inc +=1
                    if int(inc) == int('5'):
                        logData = 'Command:    %s %s\n%s' %(pinger,url,pingvar)
                        setup.theLog(preFlashDir+'pinglog.log', logData)
                        status_write('\nHere is inc at decision for pass fail:      {%s}' %inc)
                        #status_write('\nWe have attempted to ping the IMM(s) detected 5 times with no response, goodbye.\nTEST FAILED')
                        break
                    else:
                        status_write('\nMoving on to next attempt...')      
    #end
    
#end
def main():
    import FlashImports
    global wikitoolspath
    global wikicodespath
    global setup
    global wiki
    global worker
    global flashimports
    global FlashImports
    
    flashimports = FlashImports   
    worker = WorkerClass()
    setup = Setup()
    wiki = WikiGrab()
    setup.superGlobal()
    setup.configOptions()
    wiki.toolsMounter()
    wiki.codesMounter()
    setup.mountLogs()  
         
    for dir in [codeDir,flashDir,preFlashDir]:
        tmpvar = setup.dirCreator(dir)
        if 'fail' in tmpvar:
            status_write('\nCreation of %s has failed.\n%s\nTEST FAILED' %(dir,str(tmpvar)))
        elif 'exist' in tmpvar: status_write('\n%s, already exists.' %dir)
        elif 'pass' in tmpvar:  status_write('\n%s, was created.' %dir)
    setup.rebootCheck()
    

if __name__ == "__main__":
    main()