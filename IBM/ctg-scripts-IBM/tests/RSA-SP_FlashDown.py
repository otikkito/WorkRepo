import os.path
#! /usr/bin/env python

__author__="J. MARCOM"
__date__ ="$Sep 19, 2009 1:50:26 PM$"
import os
import sys
import platform
import filecmp
import shutil

class FlashDown():
    
    from kickstart_script import mount_code_dir, status_write, reboot
    global var_set
    global check_file
    global mount_code_dir
    global status_write
    global reboot

    var_set = sys.argv[3].split('=')

    def get_dmi(self):
        '''gets dmidata to determine current and previous levels'''
        status_write('\ngetting current dmi data...please be patient\n')
        if os.path.isfile(self.check_file+'.txt'): current_num_file = '2'
        else: current_num_file = ''
        if 'linux' in sys.platform: dmi_cmd = 'dmidecode | grep -i supervisor | grep - > '
        else: dmi_cmd = self.root_dir+'dmidecode | find "Supervisor" | find "-" > '
        dmi_file_write = dmi_cmd+self.check_file+current_num_file+'.txt'
        os.popen(dmi_file_write)
    #end

    def read_dmi(self):
        '''this reads the available levels provided by dmidecode in the repective files'''
        global prev_level
        global cur_level
        prev_level = open(self.check_file+'.txt').read()
        cur_level = open(self.check_file+'2.txt').read()
        #check to be sure that file has data
        if len(cur_level) == 0: status_write('\nfailed to retrieve dmi data after flash?\nTEST FAILED')
        return prev_level, cur_level
    #end
    
    def check_level(self):
        '''compares the two files created from using dmidecode before/after flash occured
        and based on whether they are the same return pass or failed'''
        status_write('\nPrevious level: %s\nCurrent Level: %s\n' % (prev_level,cur_level))
        if filecmp.cmp(self.check_file+'.txt',self.check_file+'2.txt'):
            if self.code_level.lower() in cur_level.lower():
                status_write('\nUser tried to flash the same code level return code was still 0\nTEST PASSED')
            else:
                status_write('encountered an error\n%s\ncurrent level: %s\nTEST FAILED' % (self.code_level.lower(), cur_level.lower()))
                status_write('\nCode_levels did not change,the user tried to flash %s\nTEST FAILED' % self.code_level)
        else: status_write('\nTEST PASSED')
    #end

    
    def get_latest_rsa_driver(self):
        '''parse code dir for latest rsa driver'''
        global rsa_driver
        status_write('\nSearching code dir for latest rsa driver...please be patient\n')
        if '32bit' in platform.architecture()[0]: arch = 'i386'
        else: arch = 'x86-64'
        if 'linux' in sys.platform: file_list = os.popen('ls /mnt/server/ | grep -i ibm | grep -i rsa | grep -i hlp | grep -i linux | grep -i tgz').read().split()
        else: file_list = os.popen('dir l: /B /O | find "ibm" | find "rsa"  | find "hlp" | find "winsrvr" | find "'+arch+'" | find "exe"').read().split()
        if len(file_list) == 0: status_write('\nCould not find rsa driver on server\nTEST FAILED')
        else:
            rsa_driver = file_list[len(file_list)-1]
            status_write('\nFound match: %s\n' % rsa_driver)
            shutil.copy(mount_code_dir()+rsa_driver, self.root_dir)
            self.install_rsa_driver()
            #self.grab_code(flash_code)
    #end

    def determine_rpm(self):
        '''this determines the correct rpm to install based on the linux distribution'''
        import re
        if '32bit' in platform.architecture()[0]: arch = 'i686'
        else: arch = 'x86_64'
        if 'suse' in platform.linux_distribution()[0].lower(): dist = 'sles'
        else: dist = 'rhel'
        version = platform.linux_distribution()[1].rstrip('.z')
        dist = dist+version.strip(version[6:]).strip('.')
        status_write('\nDetermined linux distribution to be: %s\n' % dist)
        rpm_list = os.popen('ls '+self.root_dir+'/RPMS/ | grep -i '+dist+' | grep -i '+arch).read().split()
        if len(rpm_list) == 0: status_write('\nCould not determine correct rpm to use\nTEST FAILED')
        else: rpm = rpm_list[len(rpm_list)-1]
        status_write('\nUsing %s package as device driver...\n' % rpm)
        return rpm
    
    #end

    def install_rsa_driver(self):
        '''installs driver so that it can be flashed'''
        import commands
        status_write('\nExtracting rsa driver package\n')
        if 'linux' in sys.platform:
            return_code, output = commands.getstatusoutput('tar zxvf '+self.root_dir+rsa_driver)
            if return_code == 0: status_write('\nExtracted package successfully')
            else: status_write('\nFailed to extract package output:%s\nTEST FAILED' % output)
            return_code, output = commands.getstatusoutput('rpm -ivh '+self.root_dir+'RPMS/'+self.determine_rpm())
            if return_code == 0: status_write('\nInstalled package successfully output: %s\n' % output)
            elif 'already installed' in output: status_write('\noutput: %s' % output)
            else: status_write('\nFailed to install device driver output: %s\nTEST FAILED' % output)
        else: os.popen(self.root_dir+rsa_driver+' -s -a -s')
    #end

    
    def search_code_dir(self):
        '''this simply searches for the latest version of a newly contructed code type and returns the value'''
        global flash_code
        mount_code_dir()
        status_write('\nSearching code dir...please be patient\n')
        if 'linux' in sys.platform: file_list = os.popen('ls /mnt/server/ | grep -i ibm | grep -i '+self.code_level+' | grep -i linux | grep -i sh').read().split()
        else: file_list = os.popen('dir /B /O l: | find "ibm" | find "'+self.code_level+'" | find "windows" | find "exe"').read().split()
        if len(file_list) == 0: status_write('\nCould not find code level on server\nTEST FAILED')
        else:
            flash_code = file_list[len(file_list)-1]
            status_write('\nFound match: %s\n' % flash_code)
            #self.grab_code(flash_code)
    #end

    def grab_code(self, flash_code):
        status_write('\ngrabbing %s\n' % flash_code)
        try: shutil.copy(mount_code_dir()+flash_code,self.root_dir)
        except IOError: status_write('\nFailed to copy %s from server\nTEST FAILED' % flash_code)
    #end

    def check_uxlog_return(self):
        '''checks the uxlog file for status on current flash note: windows only'''
        try: return_Code = open('c:\\UXLOG\\UX.LOG','r').read()
        except IOError: status_write('\nCould not check return code uxlog file not found\nTEST FAILED')
        if "ReturnCode=0" in return_Code: return return_Code , 'pass'
        else: return return_Code , 'failed'
        
    #end

    def flash_linux(self):
        '''this flashes the correct code level in a linux environment'''
        import commands
        self.get_latest_rsa_driver()
        status_write('\nFlashing %s: \n' % flash_code)
        return_code, output = commands.getstatusoutput('./'+flash_code+' -s')
        if return_code == 0:
            status_write('\nFlash was a success, output: %s\nTEST RUNNING' % output)
            reboot()
        else:
            status_write('\nFlash failed, Output: %s\nTEST FAILED' % output)
    #end

    def flash_windows(self):
        '''this flashes the correct code level in a windows environment'''
        import time
        self.get_latest_rsa_driver()
        status_write('\nwaiting to start flash...please be patient\n')
        time.sleep(30)
        if os.path.exists('c:\\UXLOG\\'): os.system('del /F /Q c:\\UXLOG\\') #remove previous uxlog files
        status_write('\nFlashing %s\n' % flash_code)
        output = os.popen(self.root_dir+flash_code+' -s -a -s').read()
        status_write('\nOutput of cmd sent: %s\n' % output)
        if self.check_uxlog_return()[1] == 'pass':
            status_write('\nSystem flashed successfully output: %s\nTEST RUNNING' % self.check_uxlog_return()[0])
            reboot()
        else: status_write('\nSystem failed to flash output: %s\nTEST FAILED' % self.check_uxlog_return()[0])
        
    #end

    def run(self):
        '''mounts the code directory and starts flash process'''
        status_write('\nTEST STARTED\n')
        start = (self.search_code_dir(),self.get_dmi(),self.grab_code(flash_code))
        if 'linux' in sys.platform: self.flash_linux()
        else: self.flash_windows()

    #end

    def __init__(self, flash_type='rsa',code_level=var_set[1]):
        import sys
        self.flash_type = flash_type
        self.code_level = code_level
        if 'linux' in sys.platform: self.root_dir = '/root/'
        else: self.root_dir = 'c:\\'
        self.check_file = self.root_dir+self.flash_type+'checkDown'
        '''start test'''
        self.check_file = check_file(self)
    #end


    def check_file(self):
        '''this function checks to see whether a previous flash was initiated
        if so, then checks to be sure that the level changed successfully
        '''
        if os.path.isfile(self.check_file+'.txt'):
            self.get_dmi()
            self.read_dmi()
            self.check_level()
        else: self.run()

    '''start test'''
    
    
def main():
    FlashDown()
if __name__ == "__main__":
    main();
