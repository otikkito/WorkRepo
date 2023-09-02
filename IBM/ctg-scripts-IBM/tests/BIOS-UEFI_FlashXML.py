#! /usr/bin/env python

__author__="J. MARCOM"
__date__ ="$Sep 19, 2009 1:50:26 PM$"
import os
import sys
import platform
import filecmp
import shutil
import time


class FlashXML():
    
    from kickstart_script import mount_code_dir, status_write, reboot
    global var_set
    global check_file
    global mount_code_dir
    global status_write
    global reboot
    global var_set
    global code_set

    '''system arguements should be passed in the following manner
        uefi/bios=d6yt23a@301
        301 would be the level of uxlite that you would like to flash with
        '''
    var_set = sys.argv[3].split('@')
    code_set = var_set[0].split('=')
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
                status_write('Encountered an error\n%s\ncurrent level: %s\nTEST FAILED' % (self.code_level.lower(), cur_level.lower()))
                status_write('\nCode_levels did not change,the user tried to flash %s\nTEST FAILED' % self.code_level)
        else: status_write('\nTEST PASSED')
    #end

    def check_os_dist(self):
        '''this function checks to see what os distribution you are currently on
        note: linux only'''
        global dist
        distro_info = platform.linux_distribution()
        if 'suse' in distro_info[0].lower():
            dist = 'sles'+platform.linux_distribution()[1]
        elif 'red' in distro_info[0].lower():
            dist = 'rhel'+distro_info[1].split('.')[0]
        elif 'vmware' in distro_info[0].lower() or 'vmware' in  os.popen('cat /etc/issue').read():
            dist = 'vmware'+distro_info[1]
        else: dist = 'exe'
        if 'linux' in sys.platform: status_write('\ndetermined correct uxlite version to be: %s\n' % dist)
        return dist
    #end

    def grab_uxlite_package(self, dist):
        global uxlite_package
        '''this function simply grabs the necessary uxlite package based upon the current distro'''
        if 'linux' in sys.platform: path_ext = '/'
        else: path_ext = '\\'
        uxlite_package = 'uxspi'+self.tool+'.'+dist
        try: shutil.copy(mount_code_dir()+'uxliteTools'+path_ext+uxlite_package, self.root_dir)
        except OSError: status_write('\nFailed to grab %s from server\nTEST FAILED' % uxlite_package)
        return uxlite_package
    #end

    def get_legacy_code_prefix(self):
        '''this searches for the code specified to determine its suffix'''
        global flash_code
        mount_code_dir()
        status_write('\nSearching code dir...please be patient\n')
        if 'linux' in sys.platform: file_list = os.popen('ls /mnt/server/ | grep -i ibm | grep -i '+self.code_level+' | grep -i linux | grep -i xml').read().split()
        else: file_list = os.popen(r'dir /B /O l: | find "ibm" | find "'+self.code_level+'" | find "windows" | find "xml"').read().split()
        if len(file_list) == 0: status_write('\nCould not find code level on server\nTEST FAILED')
        else:
            flash_code = file_list[len(file_list)-1]
            status_write('\nFound match: %s\n' % flash_code)
            #self.grab_code(flash_code)
    #end

    def construct_code(self):
        global flash_code
        if 'uefi' in self.flash_type:
            if 'linux' in sys.platform: suffix = 'linux_32-64.xml'
            else: suffix = 'windows_32-64.xml'
            flash_code = 'ibm_fw_'+self.flash_type+'_'+self.code_level+'_'+suffix
        else: self.get_legacy_code_prefix()
        return flash_code
    #end

    def grab_code(self, flash_code):
        status_write('\ngrabbing %s\n' % flash_code)
        mount_code_dir()
        if 'linux' in sys.platform:
            if 'uefi' not in self.flash_type: cmd = 'cp /mnt/server/'+flash_code.replace('.xml','.*')+' '+self.root_dir
            else: cmd = 'cp /mnt/server/'+flash_code.replace('.xml','.*')+' '+self.root_dir
            return_code = os.system(cmd)
            if return_code == 0: pass
            else: status_write('\nFailed to copy %s from server\nTEST FAILED' % flash_code)
        else:
            try: shutil.copy(r''+mount_code_dir()+flash_code,self.root_dir)
            except IOError: status_write('\nFAILED To copy %s\nTEST FAILED' % flash_code)
            try: shutil.copy(r''+mount_code_dir()+flash_code.replace('xml','exe'),self.root_dir)
            except IOError: status_write('\nFAILED To copy %s\nTEST FAILED' % flash_code)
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

    def start_ipmi(self):
        '''this acts a a work-around so that the uxlite package can install successfully'''
        import commands
        import time
        status_write('\nstarting ipmi as work-around for uxlite package\n')
        return_code, output = commands.getstatusoutput('/etc/init.d/ipmi start')
        time.sleep(3)
        if return_code == 0: status_write('\nIPMI started continuing with flash:\n')
        else: status_write('\nIPMI failed to start....continuing anyway:\n')
        status_write('\nrunning ipmi command to be sure ipmi is working...\n')
        return_code, output = commands.getstatusoutput('ipmitool sensor')
        if return_code == 0: status_write('\nIPMI command issued successfully:\n')
        else: status_write('\nIPMI command failed....continuing anyway:\n')
    #end

    def flash_linux(self):
        '''this flashes the correct code level in a linux environment'''
        import commands
        import time
        import subprocess
        os.system('chmod 777 *')
        time.sleep(5)
        status_write('\nExecuting flash: %s\n' % flash_code)
        cmd = './'+uxlite_package+' update -s all -u -l '+flash_code.replace('.*','.xml')
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE, stdout=subprocess.PIPE, shell=True)
        p.wait()
        return_code = p.stderr.read()
        output = p.stdout.read()
        if 'successfully' in output.lower():
            status_write('\nFlash was a success, output: %s\nTEST RUNNING' % output)
            reboot()
        else: 
            status_write('\nFlash failed output: %s\nTEST FAILED' % output)
    #end

    def flash_windows(self):
        '''this flashes the correct code level in a windows environment'''
        if os.path.exists('c:\\UXLOG\\'): 
            os.system('del /F /Q c:\\UXLOG\\') #remove previous uxlog files
        try: os.system('del /F /Q c:\\IBM_Support\\')
        except Exception as e: status_write(str(e))
        '''because this is windows ugh :( we will have to try several times to flash the selected level'''
        if 'uefi' in self.flash_type:
            status_write('\nFlashing %s: \n' % flash_code)
            output = os.popen(uxlite_package+' update -s all -u -l '+flash_code).read()
            status_write('\nOutput of cmd sent: %s\n' % output)
        else:
            if os.path.isfile(self.root_dir+'sshcheck.txt'): os.chdir(self.root_dir)
            status_write('\nFlashing %s: \n' % flash_code)
            output = os.popen(uxlite_package+' update -s all -u -l '+flash_code).read()
            status_write('\nOutput of cmd sent: %s\n' % output)
        if self.check_uxlog_return()[1] == 'pass':
            status_write('\nSystem flashed successfully output: %s\nTEST RUNNING' % self.check_uxlog_return()[0])
            reboot()
        else: status_write('\nFlash Failed: output: %s\nTEST FAILED' % self.check_uxlog_return()[0])
        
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
        uxlite = (self.check_os_dist(),self.grab_uxlite_package(dist))
        if 'linux' in sys.platform: self.flash_linux()
        else: self.flash_windows()

    #end

    def __init__(self, flash_type=code_set[0].lower(),code_level=code_set[1], tool=var_set[1].split('=')[1]):
        import sys
        self.flash_type = flash_type
        self.code_level = code_level
        self.tool = tool
        if 'tool' not in sys.argv[3]: 
            status_write('\nPlease specify a tool version\nTEST FAILED')
            sys.exit()
        if 'linux' in sys.platform: self.root_dir = '/root/'
        else: self.root_dir = 'c:\\'
        self.check_file = self.root_dir+self.flash_type+'checkXML'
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
    FlashXML()
if __name__ == "__main__":
    main();
