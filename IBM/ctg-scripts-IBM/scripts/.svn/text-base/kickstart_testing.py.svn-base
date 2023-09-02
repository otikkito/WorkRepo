import os.path
#! /usr/bin/python

__author__="J. Marcom"
''' contributors/maintainers= k.born c. haakinson'''
__date__ ="$May 30, 2010 10:37:10 AM$"

 #_______  _______  _______  _______  _______  _______  _______ 
 #|   _   ||       ||   _   ||   _   ||       ||   _   ||   _   \
 #|.  |   ||.|   | ||.  1___||   1___||.|   | ||.  1___||.  l   /
 #|.  |   |`-|.  |-'|.  __)_ |____   |`-|.  |-'|.  __)_ |.  _   1
 #|:  1   |  |:  |  |:  1   ||:  1   |  |:  |  |:  1   ||:  |   |
 #|::..   |  |::.|  |::.. . ||::.. . |  |::.|  |::.. . ||::.|:. |
 #`----|:.|  `---'  `-------'`-------'  `---'  `-------'`--- ---'
  #    `--'

# Kickstart
# Handles exectution of user scripts under automation platform
# Contributors: Chris Haakinson, Jeff Marcom, Ken Born
# Written by J. Marcom

# ----------------------------------------------------------------------
# Kickstart will perform the following functions:
#   Local Clean up of directories after script completion
#   Local and Remote test execution
#   Writes to status files to be displayed in Qtester
#   Checks for proper OS and script criteria

#IMPORTS
import os
import sys
import shutil
import time
import platform
import string
import commands
import socket
import re
import filecmp

class Kickstart():

    def changeVT(s):
        print 'changing vt'
        if os.path.isfile('/root/x.sh'):
            return os.system('chvt 7')
        else:
            return os.system('chvt 1')
    #end

    def getSSHIp(s): #RETURN LOCAL IP
        print 'getting local IP of system...'
        if 'linux' in sys.platform:
            ssh_ip = str(re.findall('\S*inet addr.*.', \
            os.popen('ifconfig eth0').read())).split()[1].split(':')[1]
        else:
            ssh_ip = str(re.findall('\d.*',\
            os.popen('ipconfig | find "IPv4 Address"')\
            .readlines()[0])).split(':')[1].strip("]'").lstrip(' ')
        return ssh_ip
    #end

    def displayMessage(s):
        if 'lin' in sys.platform:
            if os.system('cat /root/message.txt > /dev/tty4') is not 0:
                print 'failed to set message'
            else: os.system('chvt 4')
            os.system('echo -n "       Test: `ps ax | grep kickstart_script | grep -v grep | awk \'{print $7}\'`" > /dev/tty4')
            os.system('echo "	Vars: `ps ax | grep kickstart_script | grep -v grep | awk \'{print $10}\' | tr "@" " "`" > /dev/tty4')
            os.system('echo -e "\n\n\n\n\n\n\n" > /dev/tty4')
            os.system('echo "################################################################################" > /dev/tty4')
        else:
                if os.path.isfile('C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup\start.cmd'):
                    os.system('start /b mshta c:\python\message.hta')
                elif os.path.isfile('C:\Documents and Settings\Administrator\Start Menu\Programs\Startup\start.cmd'):
                    os.system('start /b mshta c:\python\message.hta')
                else: os.system('c:\psexec -s -d -i \\\\localhost mshta c:\python\message.hta')
    #end

    def runSSHCheck(s): #CHECK 4 #SSH N SCRIPT
        print 'checking for ssh request in script...'
        if '#SSH' in open(root+sys.argv[1]).read():
            ssh = s.getSSHIp()
            status_write('remote script requested ssh ip\n'+\
                         'passing ip:%s\n' % ssh)
            if 'no_vars_passed' in sys.argv: sys.argv[4] = ssh
            else: sys.argv[4]=sys.argv[4]+'@sshIP='+ssh
            return sys.argv[4]
    #end

    def runRemotScript(s): #SEND VARS TO LISTENER
        print 'sending data to remote Qtester...'
        """SEND VARIABLES TO LISTENING SERVICE EDITED FROM KEN BORN'S SOCKET
        SCRIPT"""
        HOST = '10.10.251.144'    # The remote host
        PORT = 50007              # The same port as used by the server
        scon = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        scon.connect((HOST, PORT))
        
        sys.argv[4] = s.runSSHCheck()
        var=('remote_start.py '\
        +sys.argv[1]+' '+sys.argv[2]+' '\
        +sys.argv[3]+' '+sys.argv[4])
        
        scon.send(var)
        data = s.recv(1024)
        scon.close()
        if 'SCRIPT FAILED' in data: status_write(data)
        time.sleep(5)
        scon.cleanUp()
        sys.exit()
    #end

    def runLocalScript(s): #RUN USER SCRIPT W VARS
        print 'executing local test...'
        status_write('\nExecuting Local TEST: %s\nTIME: %s\n' \
            % (sys.argv[1], time.ctime()))
        if os.path.isfile('reboot.txt')==False:
            status_write('\nArguments passed to script:%s' % sys.argv[4])
        execute_path = os.path.join(root,str(string.join(sys.argv[1:])))
        if 'linux' in sys.platform:
            cmdline = '/opt/python/bin/python2.6 '+execute_path
            return_code, output = commands.getstatusoutput(cmdline)
            s.scriptCompletionCheck(return_code,output)
        else:
            os.popen(execute_path+' 2> '+root+'scriptfail.txt').read()
            output = open(root+'scriptfail.txt').read()
            s.scriptCompletionCheck(len(output),output)
    #end

    def scriptCompletionCheck(s,returnCode,output): #CHECK SCRIPT RETURN CODE
        print 'checking script return state...'
        if returnCode is not 0:
            status_write('\n\nScript problem '\
            +'detected: %s\nScript FAILED' % output)
            sys.exit()
    #end

    def checkScriptCriteria(s): #CHECK 4 "TEST PASSED" AND "TEST FAILED" in SCRIPT
        print 'checking script criteria...'
        if 'TEST PASSED' and 'TEST FAILED' not in \
        open(root+sys.argv[1].replace('c:\\','')).read():
            status_write('\nScript needs to contain the words' \
            +'TEST PASSED\n\and TEST FAILED\nSCRIPT FAILED')
        if '#REMOTE' in open(root+sys.argv[1]).read():
            status_write('\nDetermined that this is a remote script\n')
            status_write('\nHanding off monitoring process to remote server\n')
            return 'remote'
        else: return 'local'
    #end

    def copyScript(s, prereq=None): #COPY USER SCRIPT(SYS.ARGV[1]) TO LOCAL DIRECTORY
        if prereq == None:
            remoteFile = os.path.join(testDir+str(sys.argv[1]).replace(r'c:\\','').replace(r'C:\\','').replace('c:\\',''))
            localFile  = os.path.join(root+str(sys.argv[1]))
            scriptName = sys.argv[1]
        else:
            remoteFile = prereq
            scriptName = prereqDep
            localFile  = os.path.join(root+str(scriptName))
            
            
        x = 0
        print 'copying script to local directory...'
        #remoteFile = os.path.join(testDir+str(sys.argv[1]).replace(r'c:\\','').replace(r'C:\\','').replace('c:\\',''))
        #localFile  = os.path.join(root+str(sys.argv[1]))
        if os.path.exists(localFile):
            if filecmp.cmp(localFile,remoteFile)==False:
                try:
                    os.remove(localFile)
                except Exception as e:
                    status_write("\nCouldn't remove old version of "+scriptName+'\n')
            else: return
        while x < 3:
            try:
                print 'copying ', remoteFile, 'to ' ,root
                shutil.copy(remoteFile,root)
                if scriptName not in os.listdir(root):
                    status_write('\nScript did not copy wait/retry..')
                    time.sleep(10)
                    x +=1
                else:
                    status_write('\nFound %s' %remoteFile)
                    return 'pass'
                    break                    
            except Exception as e:
                status_write('\nFailed to copy script from test directory on server. REASON:%s' % str(e))
                x +=1
                return 'fail'
    #end

    def checkForXen(s): #CHECK 4 XEN KERNEL
        print 'checking for XEN Kernel'
        if 'xen' not in os.popen('uname -a').read().lower():
            status_write('XEN kernel was not detected. '\
            +'According to Qtester Specified test need xen\nTEST FAILED')
            sys.exit()
    #end

    def grabDeps(s): #GRAB DEPENDENCES IF NECESSARY
        global prereqDep
        print 'grabbing dependances...'
        for lines in open(sys.argv[1]).readlines():
            if '#PREREQ' in lines:
                print lines
                scripts = lines.replace('#PREREQ=','').strip('\n').strip('\r')
                status_write('\nScript Dependencies detected:\n')
                print '\nScript Dependencies detected:\n'
                status_write('\nGrabbing %s\n' % scripts)
                prereqDep = scripts
                print 'Grabbing %s\n' % scripts
                print 'prereq path: %s root path: %s' %((testDir+scripts),root)
                #shutil.copy(testDir+scripts, root)
                print "After the copy"
                tmpvar = s.copyScript(testDir+scripts)
                #status_write('\ntmpvar is:  %s' %tmpvar)
                if tmpvar == 'fail':
                    status_write('\nFailed to copy %s\nTEST FAILED' %scripts)
                else:
                    status_write('\nCopied over: %s' %scripts)
    #end

    def checkOs(s): #CHECK TO BE SURE OS IS SAME AS ARGUMENT FROM QTESTER
        print '#checking os version'
        if 'xen' in sys.argv[3].lower():s.checkForXen()
        if platform.architecture()[0].lower()\
        .replace('bit','') in sys.argv[3]: pass
        elif 'efi' in sys.argv[3].lower():pass
        elif '86' in sys.argv[3] and '32' in platform.architecture()[0]: pass
        elif 'vmware' in sys.argv[3]: pass
        else:
            status_write('OS is not the correct version, '\
            +'Detected platform: %s\n\' % str(platform.architecture()[0])'\
            +'\nTest was meant to run on %s\nTEST FAILED' % str(sys.argv[3]))
    #end
    
    def cleanUp(s): #PERFORM CLEANUP OF LOCAL DIRECTORY
        print 'clean up routine..'
        if 'linux' in sys.platform:
            root='/root/'
        else: root='c:\\'
        os.chdir(root)
        if os.path.isfile('dir_list.txt'):
            print 'running cleanup...'
            pastFiles = open('dir_list.txt').read()
            curFiles = os.listdir(os.getcwd())
            try:[os.remove(item) for item in \
            curFiles if item not in pastFiles]
            except Exception as e: print e
        else:
            print 'getting list of current files/folders...'
            open('dir_list.txt','w').\
            write(str(os.listdir(root)))
    #end

    def definePaths(s): #DEFINE ENVIRONENT VARIABLES FOR OS TYPE
        global root
        global testDir
        global completeDir
        global statusDir
        

        sys.argv[1]=sys.argv[1].replace('C:\\','')
        sys.argv[1]=sys.argv[1].replace('c:\\','')

        print 'getting environment variables...'
        path1 = ['/root/' ,'/mnt/status/tests/',\
        '/mnt/status/complete/','/mnt/status/status/']
        path2 = ['c:\\','s:\\tests\\',\
        's:\\qtester\\complete\\','s:\\status\\']
        root=testDir=completeDir=statusDir = ''
        if 'lin' in sys.platform: list = path1
        else:list = path2

        root,testDir,completeDir,statusDir = list[0],list[1],\
        list[2],list[3]
        for item in list: print item
        os.chdir(root)
    #end

    def writeInfo(s,root,file1,file2): #WRITE PLATFORM INFO TO STATUS FILE
        info = '<br>Platform detected:%s' % platform.platform()\
              +'<br>Processor:%s\n'         % platform.processor()
        info = info+"<br><hr color='blue'><br>"
        try:
            print 'writing info to %s' % root+file1
            open(root+file1,'a').write(info)
            print 'writing info to %s' % file2
            open(file2,'a').write(info)
        except Exception as e: print e
    #end

    def mountStatusDir(s): #MOUNT STATUS DIRECTORY
        print 'mounting status directory...'
        if 'linux' in sys.platform:
            if os.path.isdir('/mnt/status'): pass
            else: 
                try:os.mkdir('/mnt/status')
                except OSError as e: print 'failed to make /mnt/status/'
            os.popen('mount 10.10.201.110:/web /mnt/status/')
        else:
            if os.path.exists(r's:\\tests\\')==False:
                print 'mounting windows status directory...'
                try:os.popen(r'net use s: \\10.10.201.110\web')
                except Exception as e: print e
    #end

    def manageStartup(s): #CREATE SCARTUP SCRIPTS 4 TEST TO CONTINUE
        if 'linux' in sys.platform:
            #creat bashrc
            startup = "tty_var=`tty | grep tty1 >/dev/null 2>&1 ; echo $?`\n"\
            +'if [ "$tty_var" == "0" ]\n'\
            +"then\n"\
            +"  /opt/python/bin/python2.6 kickstart_script.py "\
            +sys.argv[0].replace('/root/','')+' '+sys.argv[1]+' '\
            +sys.argv[2]+' '+sys.argv[3]\
            +"\nelse"\
            +'  \necho "Not running kickstart commands on `tty`"'\
            +'\nfi'
            
            

            open('.bashrc','w').write(startup)
        else:
            if '2003' in platform.release():
                try: shutil.copy(s.writeStartupData4Windows(),\
                                 "c:\\Documents and Settings\\Administrator"\
                                 +"\\Start Menu\\Programs\\Startup\\")
                except OSError: status_write('failed to copy over start.cmd file')
            else:
                try: shutil.copy(s.writeStartupData4Windows(),\
                                 "c:\\ProgramData\\Microsoft\\Windows"\
                                 +"\\Start Menu\\Programs\\Startup\\")
                except OSError: status_write('failed tp copy start.cmd')
    #end

    def writeStartupData4Windows(s): #WRITE TO START.CMD (WINDOWS ONLY)
        file = 'c:\\start.cmd'
        path = 'C:\Python26\Lib\site-packages\kickstart_script.py '\
                +str(sys.argv[0])+' '+str(sys.argv[1])+' '\
                +str(sys.argv[2])+' '+str(sys.argv[3])
        open(file,'w').write(path)
        return file
    #end

    def removeStartupItems(s): #REMOTE STARTUP SCRIPTS 
        if 'linux' in sys.platform:
            os.popen('rm -rf .bashrc')
        else:
            if '2003' in platform.release():
                #path = "c:\\Documents and Settings\\Adminitrator"\
                #       +"\\Start Menu\\Programs\\Startup\\"
                #try: os.popen('del /Q /F %s\\start.cmd' % path)
                try: os.remove('c:\Documents and Settings\Administrator\Start Menu\Programs\Startup\start.cmd')
                except: print 'no startup file exists!'
            else:
                #try: os.popen('del /Q /F c:\Documents and Settings\Administrator\Start Menu\Programs\Startup\start.cmd')
                #except: print 'start.cmd could not be deleted. .'
                #path = "c:\\ProgramData\\Microsoft\\Windows"\
                #       +"\\Start Menu\\Programs\\Startup\\"
                #try: os.popen('del /Q /F %s\\start.cmd' % path)
                #try: os.popen('del /Q /F C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup\start.cmd')
                try: os.remove('c:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup\start.cmd')
                except: print 'no startup file exists!'
    #end

    def checkTestState(s,path,status,statusFile,completeFile): #CHECK STATUS 4 KEY WORDS
        if 'linux' in sys.platform:
            completeDir = '/mnt/status/complete/'
        else: completeDir = 's:\\complete\\'
        statusFile = statusFile.replace('/root/','')
        statusFile = statusFile.replace('c:\\','')
        if 'PASSED' in status or 'FAILED' in status:
            print 'copying %s to complete directory...' % statusFile
            shutil.copy(path.replace('c:\\','')+statusFile,completeDir)
            time.sleep(5)
            try: os.remove(path+statusFile)
            except OSError: print "couldn't remove status file"
            print 'starting cleanup'
            s.cleanUp()
            s.removeStartupItems()
            if 'lin' in sys.platform:
                if s.changeVT() is 0: print 'changed vt'
                else: print 'failed to change vt'
            if 'win' in sys.platform:
                if os.system('taskkill /f /im mshta.exe') is not 0:
                    print 'mshta process not found, nothing killed'
            try: os.remove(path+'dir_list.txt')
            except: print 'could not remove dir_list'
            sys.exit()
        else:
            shutil.copy(path.replace('c:\\','')+statusFile,\
            completeDir.replace('complete','status'))
    #end

    def checkTags(s,root,file1,file2): #CHECK 4 BEGINNING HTML TAGS IF NOT THERE WRITE
        info = "<html>\n<body>\n<img src='/qtesterImages/BANNER.png'>"\
        +"</img><hr color='blue'>"
        if '<html>' not in file1:
            try:
                print 'writing tags to %s' % root+file1
                open(root+file1,'a').write(info)
                print 'writing tags to %s' % file2
                open(file2,'a').write(info)
            except Exception as e: print e
        s.writeInfo(root,file1,file2)
    #end

    def formatString(s,string): #FORMATE STRING PASSED FOR HTML COMPATIBILITY
        if 'fail' in string.lower():
            string = "<em><font color='red'>"+string+"</font></em>"
        elif 'pass' in string.lower():
            string = "<em><font color='green'>"+string+"</font></em>"

        line = re.findall('\S*http.*',string)
        if len(line) is not 0:
            for word in line:
                string = string.replace(word,'<a href="'+word+'">'+word+'</a>')
        return string.replace('\n','\n<br>\n')
    #end

#end

###################################################################################
# _______   ____  ___  ___   __     ______  ___  _____________________  _  __ ____#
#/ ___/ /  / __ \/ _ )/ _ | / /    / __/ / / / |/ / ___/_  __/  _/ __ \/ |/ // __/#
#/ (_ / /__/ /_/ / _  / __ |/ /__  / _// /_/ /    / /__  / / _/ // /_/ /    /_\ \ #
#\___/____/\____/____/_/ |_/____/ /_/  \____/_/|_/\___/ /_/ /___/\____/_/|_//___/ #
#                                                                                 #
###################################################################################

global status_write
global reboot
global mount_code_dir
global manage_startup

def reboot(): #CREATE STARTUP SCRIPTS AND REBOOT MACHINE
    '''manages startup and shutsdown system'''
    print 'script issued reboot...'
    kickstart.manageStartup()
    open('reboot.txt','w').write('rebooting')
    status = '\nScript has sent a reboot command...'\
    +'rebooting system please be patient\n'
    status_write(status)
    if 'linux' in sys.platform: os.popen('reboot')
    else: os.popen('shutdown -r -t 1')
#end

def manage_startup(): #CREATE SCARTUP SCRIPTS 4 TEST TO CONTINUE
        if 'linux' in sys.platform:
            open('.bashrc','w').\
            write('/opt/python/bin/python2.6 kickstart_script.py '\
            +sys.argv[0].replace('/root/','')+' '+sys.argv[1]+' '\
            +sys.argv[2]+' '+sys.argv[3])
        else:
            try: shutil.copy(s.writeStartupData4Windows(),\
            "c:\\Documents and Settings\\Administrator"\
            +"\\Start Menu\\Programs\\Startup\\")
            except OSError: status_write('failed to copy over runme file')
    #end


def status_write(string): #WRITES MESSAGE PASSED BY USER SCRIPT TO STATUS FILE
    global kickstart
    kickstart =Kickstart()
    if 'linux' in sys.platform: path = '/root/'
    else: path = 'c:\\'
    if 'kickstart' in sys.argv[0]:
        statusFile = sys.argv[1].strip('.py')+'-'+sys.argv[2]+'-'\
                                                    +sys.argv[3]+'.html'
        completeFile = '/mnt/status/complete/'\
                       +sys.argv[2].split('-')[0]+'-complete.html'
    else:
        statusFile = sys.argv[0].strip('.py')+'-'+sys.argv[1]+'-'\
                                                    +sys.argv[2]+'.html'
        completeFile = '/mnt/status/complete/'\
                       +sys.argv[1].split('-')[0]+'-complete.html'
    
    if os.path.isfile(statusFile)==False:
        kickstart.cleanUp()
        kickstart.checkTags(path,statusFile,completeFile)
    status = kickstart.formatString(string)

    try: open(statusFile,'a').writelines(status)
    except Exception: open(root+statusFile,'a').writelines(status)

    try: open(completeFile,'a').write(status)
    except Exception as e: print e

    kickstart.checkTestState(path,status,statusFile,completeFile)
#end

def mount_code_dir(): #MOUNT FVTNOTIFIER SHARE FOR CODE RETRIEVAL
    print 'mounting code directory...'
    if 'lin' in sys.platform:
        codeDir, cmd = '/mnt/server/','mount 10.10.201.110:/data/codes'
        try: os.mkdir(codeDir)
        except Exception as e: print e
    else:
        codeDir, cmd  = 'l:\\', r'net use l: \\10.10.1.1\codes'
    if os.path.exists('l:\\')==False:
        try:
            os.system(cmd+' '+codeDir)
        except Exception as e: print e
    return codeDir
#end

def main():
    #Define variables
    global imageDir
    global kickstart


    banner= "      ) (             ) (                   (     \n"\
        +"( /( )\ )  (    ( /( )\ )  *   )   (     )\ )  *   )\n"\
        +")\()|()/(  )\   )\()|()/(` )  /(   )\   (()/(` )  /(\n"\
        +"|((_)\ /(_)|((_)|((_)\ /(_))( )(_)|(((_)(  /(_))( )(_))\n"\
        +"|_ ((_|_)) )\___|_ ((_|_)) (_(_()) )\ _ )\(_)) (_(_())\n"\
        +"| |/ /|_ _((/ __| |/ // __||_   _| (_)_\(_) _ \|_   _|\n"\
        +"  ' <  | | | (__  ' < \__ \  | |    / _ \ |   /  | |  \n"\
        +" _|\_\|___| \___|_|\_\|___/  |_|   /_/ \_\|_|_\  |_|  \n"

    print banner

    kickstart = Kickstart()
    kickstart.definePaths()
    kickstart.mountStatusDir()
    kickstart.checkOs()
    kickstart.displayMessage()
    kickstart.copyScript()
    kickstart.grabDeps()
    testType = kickstart.checkScriptCriteria()
    if 'remote' in testType:
        kickstart.runRemotScript()
        kickstart.cleanUp()
    else:
        kickstart.runLocalScript()

#end


if __name__ == "__main__":
    main();
