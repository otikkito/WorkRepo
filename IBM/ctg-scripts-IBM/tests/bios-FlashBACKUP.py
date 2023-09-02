#!/usr/bin/env python
import os, sys, platform, time, logging, time, commands, re, filecmp


#Created by J Marcom



global current_Time
current_Time = time.ctime()


def mount_Server():
    #manually mounting server instead of using urlretrieve or ftp because of environment
    if OS_TYPE == 'linux' or OS_TYPE == 'linux2':
        #check for previous code directory
        if os.path.exists('/mnt/server/'):
            print "code server exists!................."
        else:
            os.mkdir('/mnt/server')
        if os.path.exists('/mnt/web/'):
            print "status server exists!........"
        else:
            os.mkdir('/mnt/web/')
        #mount server so that we can cp code levels from it later
        print "mounting code server.........."
        os.popen('mount 10.10.201.110:/data/codes /mnt/server')
        print "mounting status server....."
        os.popen('mount 10.10.201.110:/ /mnt/web/')
    else:
        #mount code server and status server
        print "mounting code directory............."
        os.popen(r'net use l: \\10.10.1.1\codes')
        print "mounting status directory............"
        os.popen(r'net use s: \\10.10.201.110\web')
#end
    

def logfile_Write(log):
    #declare log folder name
    log_Folder = sys.argv[2]+'-'+sys.argv[1]
    #write to log file
    if OS_TYPE == 'linux' or OS_TYPE == 'linux2':
        #create log file
        log_File = open('/root/bios-FlashBackup.log','a')
        log_File.write(log)
        log_File.close()
        #check for previous log path if path does not exist we will create it
        if os.path.exists('/mnt/web/var/www/html/logs/'+log_Folder):
            print "log path exists!................."
        else:
            #make log directory
            os.mkdir('/mnt/web/var/www/html/logs/'+log_Folder)
        #copy log to folder
        os.popen('cp /root/bios-FlashBackup.log  /mnt/web/var/www/html/logs/'+log_Folder+'/')
    else:
        #create log file and write to it
        log_file = open('c:\\bios-FlashBackup.log','a')
        log_file.write(log)
        log_file.close()
        #check for previous log path if path does not exist we will create it
        if os.path.exists('s:\\logs\\'+log_Folder):
            print "log folder exists!..............."
        else:
            os.mkdir('s:\\logs\\'+log_Folder+'\\')
        #copy log to folder
        os.popen('copy c:\\bios-FlashBackup.log s:\\logs\\'+log_Folder+'\\')
#end


def status_Write(status):
    #writes to the status file
    if OS_TYPE == 'linux' or OS_TYPE == 'linux2':
        #open and write to status file
        open('/root/bios-FlashBACKUP-'+sys.argv[1]+'-'+sys.argv[2]+'.txt','a').write(status)
        status_f = '/root/bios-FlashBACKUP-'+sys.argv[1]+'-'+sys.argv[2]+'.txt'
        #create command line operations 
        cmdline_Complete = "cp %s /mnt/web/var/www/html/complete/ " % status_f
        cmdline_Status = "cp %s /mnt/web/var/www/html/status/ " % status_f
        if status.find("PASSED") >= 0 or status.find("FAILED") >= 0:
            os.popen(cmdline_Complete)
            os.popen('rm -rf .bashrc')
            print "exiting script........"
            time.sleep(5)
            sys.exit()
        else:
            os.popen(cmdline_Status)
        
    else:
        #we've determined this is windows open and write status to file
        open('c:\\bios-FlashBACKUP-'+sys.argv[1]+'-'+sys.argv[2]+'.txt','a').write(status)
        status_f = 'c:\\bios-FlashBACKUP-'+sys.argv[1]+'-'+sys.argv[2]+'.txt'
        cmdline_Complete = "copy %s s:\\complete\\" % status_f
        cmdline_Status = "copy %s s:\\status\\" % status_f
        if status.find("PASSED") >= 0 or status.find("FAILED") >= 0:
            os.popen(cmdline_Complete)
            print "exiting script........"
            time.sleep(5)
            sys.exit()
        else:
            os.popen(cmdline_Status)
    
#end

def bios_CheckFlash_Linux():
    #This Function checks to make sure the OS(LINUX) successfully flashed the bios by comparing two files
    #check for previous check file
    print "determining current level of bios.............."
    os.system('dmidecode | grep -i version | grep -i backup > /root/biosCheckBackup2.txt')
    time.sleep(3)
    #get current and previous biosM versions determined in check files
    bios_Previous = os.popen('cat /root/biosCheckBackup.txt').read()
    bios_Current  = os.popen('cat /root/biosCheckBackup2.txt').read()
    #compare the two files for a change
    if filecmp.cmp('/root/biosCheckBackup.txt','/root/biosCheckBackup2.txt'):
        print "bios Level is the same.......one sec..."
        time.sleep(3)
        #determine previous bios level and compare with the bios level applied at the beginning"
        if flash_Up in bios_Previous.lower():
            print "It seems as though you tried to flash the same version....."
            status = info+"Test is complete. \nPrevious Level: %s\nCurrent Level: %s\nThe user tried to flash the same level though the return code was still \
            0\nTEST PASSED" % (bios_Previous, bios_Current)
            status_Write(status)
        #script has determined that even though the bios level hasn't changed the current level differs from the version the user requested to be flashed
        else:
            print "We may have encountered a problem..........."
            status = info+"\nTest is complete. The return code for the flash was 0, however the bios level did not \
            change after reboot user tried to flash %s over %s\nTEST FAILED" % (flash_Up, bios_Current)
            status_Write(status)
    else:
        #script has determined that the flash was a success
        status = info+"\nTest is complete you may check the log file if necessary: Previous Level:\n%s\n \
        Current Level:\n%s\nTEST PASSED" % (bios_Previous, bios_Current)
        status_Write(status)
#end
    
    
    
def bios_CheckFlash_Windows():
    #This Function checks to make sure the OS(WINDOWS) successfully flashed the bios by comparing two files
    #check for previous check file
    print "determining current level of bios.............."
    os.system('dmidecode | find "Version" | find "Backup" > c:\\biosCheckBackup2.txt')
    time.sleep(3)
    #get current and previous biosM versions determined in check files
    bios_Previous = os.popen('type c:\\biosCheckBackup.txt').read()
    bios_Current  = os.popen('type c:\\biosCheckBackup2.txt').read()
    #compare the two files for a change
    if filecmp.cmp('c:\\biosCheckBackUp.txt','c:\\biosCheckBackUp2.txt'):
        print "bios Level is the same.......one sec..."
        time.sleep(3)
        #determine previos bios level and compare with the bios level sUpplied at the beginning"
        if flash_Up in bios_Previous.lower():
            print "It seems as though you tried to flash the same version....."
            status = info+"Test is complete. The user tried to flash the same \
            level though the return code was still 0\nTEST PASSED"
            status_Write(status)
        #script has determined that even though the bios level hasn't changed the current level differs from the version the user requested to be flashed
        else:
            print "We may have encountered a problem..........."
            status = info+"\nTest is complete. The return code for the flash was 0,\
            however the bios level did not \
            change after reboot user tried to flash %s over %s\nTEST FAILED" % (flash_Up, bios_Previous)
            status_Write(status)
    else:
        #script has determined that the flash was a success
        status = info+"\nTest is complete you may check the log file if necessary:\
        \nPrevious Level:\n%s\n \Current Level:\n%s\nTEST PASSED" % (bios_Previous, bios_Current)
        status_Write(status)
        
#end

def bios_Get_Code():
    #this grabs the appropriate code level from the server
        #send status that script started
        status = info+"\nTEST STARTED"
        status_Write(status)
        if OS_TYPE == 'linux' or OS_TYPE == 'linux2':
            return_Code, output = commands.getstatusoutput('cp /mnt/server/ibm_fw_uefi_'+flash_Up+'_linux_32-64.bin /root/')
            time.sleep(5)
            file_Check = "1 file"
            log = output
            print output
            logfile_Write(log)
            #check to be sure that file was copied from server......
            if return_Code == 0:
                print "file copied successfully....moving on"
                time.sleep(3)
            else:
                print "I'm sorry but trying to pull the file from the server failed.........exiting system"
                status = "Failed to grab the code from the server output of command sent was %s\n%s\nTEST FAILED" % (output, info)
                status_Write(status)
                log = output
                logfile_Write(log)
                time.sleep(5)
                print "exiting program.........."
                sys.exit()
        else:
            print "grabbing...code..please wait"
            os.chdir(r'l:\\')
            output = os.popen(r'copy ibm_fw_uefi_'+flash_Up+'_windows_32-64.exe c:\\').read()
            time.sleep(5)
            file_Check = "1 file"
            log = output
            print output
            os.chdir(r'c:\\')
            logfile_Write(log)
            #check to be sure that file was copied from server......
            if file_Check in log:
                print "file copied successfully....moving on"
                time.sleep(3)
            else:
                print "I'm sorry but trying to pull the file from the server failed.........exiting system"
                status = "Failed to grab the code from the server output of command sent was %s\n%s\nTEST FAILED" % (output, info)
                status_Write(status)
                log = output
                logfile_Write(log)
                time.sleep(5)
                print "exiting program.........."
                sys.exit()
#end
        
def bios_Flash_Windows():
#Attempts to flash the selected code in a windows environment
    #send status that script started
    status = info+"\nTEST STARTED"
    status_Write(status)
    #creates status file and opens with Read Write
    print "getting specified code from server..........\
    ibm_fw_bios/uefi_%s_windows_32-64.exe" % (flash_Up)
    #run get code function that grabs code via ftp from code server
    bios_Get_Code()
    print "trying to determine current bios code level"
    #use dmidecode to extract code level info and create text file
    os.popen('dmidecode | find "Version" | find "Backup" > c:\\biosCheckBackup.txt')
    #print dmidata
    print "Current bios level: "
    #print current bios level
    bios_Check = os.popen('type c:\\biosCheckUp.txt').read()
    print bios_Check
    time.sleep(2)
    #run flash command
    print "removing previous Uxlog files....."
    if os.path.exists('c:\\UXLOG\\'):
        os.system('del /F /Q c:\\UXLOG\\')
    else:
        print "no previous uxlog file was found...moving on"
    print "extracting flash package..."
    os.system('echo Y | ibm_fw_uefi_'+flash_Up+'_windows_32-64.exe -x c:\\ ')
    time.sleep(2)
    #find upd package
    upd_package = os.popen('dir /B /O | find ".upd"').read()
    #build command line
    cmdline = 'echo Y | %s --backup --package %s' % (iflash, upd_package.strip('\n'))
    #execute flash process
    print "Executing Flash.................."
    status = info+"\nExecuting Flash\nTEST STARTED"
    status_Write(status)
    output = os.popen(cmdline).read()
    print "checking return code.......please wait.."
    #check return code and status of commmand
    if "Firmware flashed successfully" in output:
        print "flash was a success!.............."
        #write to status flash was a success
        status = info+"flash passed successfully INFO:%s\n\nTEST RUNNING" % (output)
        status_Write(status)
        #write to log file
        log = output
        logfile_Write(log)
        time.sleep(5)
        #remove previous startup scripts
        print "removing previous startup script"
        os.system('del /Q /F "c:\Documents and Settings\Administrator\Start Menu\Programs\Startup\"FlashStart*.cmd')
        #create new startUp script
        print "editing startUp script"
        open('c:\\FlashStart.cmd','w').write('cd c:\\ \nstart /w c:\\bios-FlashBackup.py '+sys.argv[1]+' '+sys.argv[2]+' '+sys.argv[3]+'')
        #copy startUp script to startUp directory
        os.system('copy FlashStart.cmd "c:\\Documents and Settings\\Administrator\\Start Menu\\Programs\\Startup\"')
        time.sleep(3)
        #send status and reboot
        status = info+"rebooting....please be patient\nTEST RUNNING"
        status_Write(status)
        print "rebooting machine.............please wait"
        time.sleep(5)
        os.popen('shutdown -r -t 1')
        sys.exit()
    else:
        print "Flash failed"
        #write to log file
        log = output
        logfile_Write(log)
        time.sleep(5)
        #write to status file
        print "writing to status file..."
        status = "%s \nMachine failed to flash the specified code level return code status:%s \
        \nTEST FAILED" % (info, output)
        status_Write(status)
#end

def bios_Flash_Linux():
#This function attempts to flash the selected code level
    print "getting specified code from server..........\
    ibm_fw_uefi_%s_linux_*.bin/sh" % (flash_Up)
    #run get code function that grabs code via ftp from code server
    bios_Get_Code()
    print "trying to determine current bios code level"
    #use dmidecode to extract code level info and create text file
    os.popen('dmidecode | grep -i version | grep -i backup > /root/biosCheckBackup.txt')
    #print dmidata
    print "Current bios level: "
    #print current bios level
    bios_Check = os.system('cat /root/biosCheckUp.txt')
    print bios_Check
    #execute flash process
    print "Executing Flash.................."
    status = info+"\nExecuting Flash\nTEST RUNNING"
    status_Write(status)
    time.sleep(2)
    #extract package
    os.system('./ibm_fw_uefi_'+flash_Up+'_linux_32-64.bin -x /root/')
    #build commandline
    cmdline = "echo Y | ./%s --backup --package *uefi*.upd" % iflash
    #run flash command
    return_Code, output = commands.getstatusoutput(cmdline)
    #check return code and status of commmand
    str(return_Code)
    if return_Code == 0 and output.find("flashed successfully") >= 0:
        print "flash was a success!.............."
        #write to status flash was a success
        status = "%s flash passed successfully INFO:\n%s\nTEST RUNNING" % (info, output)
        status_Write(status)
        #write to log file
        log = output
        logfile_Write(log)
        time.sleep(5)
        #remove previous startUp scripts
        os.system('rm -rf /root/.bashrc')
        #create new startUp script
        print "editing startUp script"
        open('/root/.bashrc','w').write('python /root/bios-FlashBackup.py '+sys.argv[1]+' '+sys.argv[2]+' '+sys.argv[3]+'')
        time.sleep(3)
        #send status and reboot
        status = "%s \nmachine is rebooting....please be patient\nTEST RUNNING" % info
        status_Write(status)
        print "rebooting machine.............please wait"
        time.sleep(5)
        os.popen('reboot')
        sys.exit()
    else:
        print "Flash failed"
        #write to log file
        log = output
        logfile_Write(log)
        time.sleep(5)
        #write to status file
        print "writing to status file..."
        status = "%s Machine failed to flash the specified code level please check the logs for a \
        complete description for the error that occured error:%s\nTEST FAILED" % (info, output)
        status_Write(status)
        
#end
        
        
def operatingSys_Check():
    #checks to be sure that arguement for OS_Type was sUpplied
    if OS_TYPE == 'windows' or OS_TYPE == 'win32':
        #check if previous check file was created
        if os.path.exists('c:\\biosCheckBackup.txt'):
            print "Previous Flash completed successfully....determining whether bios code level changed"
            bios_CheckFlash_Windows()
        else:
            print "Your OS is Windows continuing to flash........"
            open('bios-FlashBackup-'+sys.argv[1]+'-'+sys.argv[2]+'.txt','a').write('TEST STARTED')
            bios_Flash_Windows()
    #checks of type for linux        
    elif OS_TYPE == 'linux' or OS_TYPE == 'linux2':
        #checks if previous check file was created
        if os.path.exists('/root/biosCheckBackup.txt'):
            print "Previous Flash completed successfully....determining whether bios code level changed"
            bios_CheckFlash_Linux()
        else:
            open('/root/bios-FlashBackup-'+sys.argv[1]+'-'+sys.argv[2]+'.txt','a').write('TEST STARTED')
            print "Your OS is linux continuing to flash......."
            bios_Flash_Linux()
    else:
        print "unable to determine system type"
        status = info+"\nUnable to determine system type script failed\nTEST FAILED"
        status_Write(status) 
#end


#global variables 
global IMMaddress
global OS_DIST
global info
global log
global flash_Up
global arch

#get architecture of OS

arch = platform.architecture()[0]

print "system has determined this is a %s operating system" % arch
if arch == '32bit': iflash = 'iflash'
else:iflash = 'iflash64'
#declare variables

IMMaddress   = sys.argv[1]
OS_DIST      = sys.argv[2]
variableSet  = sys.argv[3]

#assign new variables form args
flash_Up   = variableSet.lower().replace("bios=","")
if '@' in flash_Up: flash_Up.replace('@', "")
OS_TYPE = sys.platform

#generates test info so that we can use it later in status reports
info = "Current TIME: "+current_Time+"\nOS: "+sys.argv[2]+"\nIP address: "+sys.argv[1]

#mount server
mount_Server()
#kick off test
operatingSys_Check()



    
    
    
