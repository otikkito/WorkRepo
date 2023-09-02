#! /usr/bin/env python

__author__="J. MARCOM"
__date__ ="$Sep 19, 2009 1:50:26 PM$"
import os
import sys
import platform
import filecmp
import shutil
import time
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
        if 'linux' in sys.platform: dmi_cmd = 'dmidecode | grep -i version | grep - > '
        else: dmi_cmd = self.root_dir+'dmidecode | find "Version" | find "-" > '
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
        if len(cur_level) == 0: status_write('\nfailed to retrieve dmi data after flash\IMM Hosed?\nTEST FAILED')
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
                status_write('Encountered an error:\n%s\ncurrent level: %s\nTEST FAILED' % (self.code_level.lower(), cur_level.lower()))
                status_write('\nCode_levels did not change,the user tried to flash %s\nTEST FAILED' % self.code_level)
        else: status_write('\nTEST PASSED')
    #end

    def get_legacy_code_prefix(self):
        '''this searches for the code specified to determine its suffix'''
        global flash_code
        mount_code_dir()
        status_write('\nSearching code dir for '+self.code_level+'...please be patient\n')
        if 'linux' in sys.platform: file_list = os.popen('ls /mnt/server/ | grep -i ibm | grep -i '+self.code_level+' | grep -i linux | grep -i sh').read().split()
        else: file_list = os.popen(r'dir /B /O l: | find "ibm" | find "'+self.code_level+'" | find "windows" | find "exe"').read().split()
        if len(file_list) == 0: status_write('\nCould not find code level on server\nTEST FAILED')
        else:
            flash_code = file_list[len(file_list)-1]
            status_write('\nFound match: %s\n' % flash_code)
            #self.grab_code(flash_code)
    #end
    
    def construct_code(self):
        global flash_code
        if 'uefi' in self.flash_type:
            if 'linux' in sys.platform: suffix = 'linux_32-64.bin'
            else: suffix = 'windows_32-64.exe'
            flash_code = 'ibm_fw_'+self.flash_type+'_'+self.code_level+'_'+suffix
        else: self.get_legacy_code_prefix()
        return flash_code
    #end

    def grab_code(self, flash_code):
        status_write('\ngrabbing %s\n' % flash_code)
        try: shutil.copy(mount_code_dir()+flash_code,self.root_dir)
        except IOError: status_write('\nFailed to copy %s from server\nTEST FAILED' % flash_code)
        if flash_code in os.listdir(self.root_dir): status_write('\nCode found in root directory\n')
        time.sleep(5)
    #end

    def check_uxlog_return(self):
        '''checks the uxlog file for status on current flash note: windows only'''
        try: return_Code = open('c:\\UXLOG\\UX.LOG','r').read()
        except IOError:
            try: 
                return_Code = open('c:\\IBM_Support\\UX.LOG','r').readlines()
                return_Code = return_Code[len(return_Code)-2]
            except Exception as e:
                status_write('\nCould not check return '\
                +'code REASON:\n%s\nTEST FAILED' % str(e))
        if "ReturnCode=0" in return_Code: return return_Code , 'pass'
        else: return return_Code , 'failed'
        
    #end

    def flash_linux(self):
        '''this flashes the correct code level in a linux environment'''
        import commands
        os.system('chmod 777 *')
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
        if os.path.exists('c:\\UXLOG\\'): 
            os.system('del /F /Q c:\\UXLOG\\') #remove previous uxlog files
        #try: os.system('del /F /Q c:\\IBM_Support\\')
        #except Exception as e: status_write(str(e))
        '''because this is windows ugh :( we will have to try several times to flash the selected level'''
        if 'uefi' in self.flash_type:
            status_write('\nFlashing %s:\n' % flash_code)
            output = os.popen(self.root_dir+flash_code+' -s').read()
            status_write('\nOutput of cmd sent: %s\n' % output)
        else:
            if os.path.isfile(self.root_dir+'sshcheck.txt'): os.chdir(self.root_dir)
            status_write('\nFlashing %s: \n' % flash_code)
            output = os.popen(flash_code+' -s -a -s').read()
            status_write('\nOutput of cmd sent: %s\n' % output)
        if self.check_uxlog_return()[1] == 'pass':
            status_write('\nSystem flashed successfully output: %s\nTEST RUNNING' % self.check_uxlog_return()[0])
            reboot()
        else: status_write('\nSystem failed to flash output: %s\nTEST FAILED' % self.check_uxlog_return()[0])
        
    #end

    def check_machine_type(self):
        '''this function checks to see whether the code level to flash is meant for defiant/valiant
        flash through ssh is not supported thus a reboot is required'''
        if 'bios' in self.flash_type:
            if 'linux' not in sys.platform and '32bit' not in platform.architecture()[0] and '2k3' in sys.argv[2]:
                if os.path.isfile(self.root_dir+'sshcheck.txt'): pass
                else:
                    status_write('\nSystem has detected that this flash will not be supported through ssh\n')
                    open(self.root_dir+'sshcheck.txt','w').write('flash type was determined to be defiant or valiant rebooting...')
                    #status_write('\nSystem will need to reboot soon...please be patient\n')
                    reboot()
                    sys.exit()
            else: pass
        else: pass

    #end

    def run(self):
        '''mounts the code directory and starts flash process'''
        status_write('\nTEST STARTED\n')
        self.check_machine_type()
        start = (self.construct_code(),self.get_dmi(),self.grab_code(flash_code))
        if 'linux' in sys.platform: self.flash_linux()
        else: self.flash_windows()

    #end

    def __init__(self, flash_type=var_set[0].lower(),code_level=var_set[1]):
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
