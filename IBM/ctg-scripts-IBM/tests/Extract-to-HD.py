import os.path
#! /usr/bin/env python

__author__="jeff"
__date__ ="$Sep 28, 2009 10:08:51 AM$"

'''This is a simple script that takes the specified code level and extracts
its contents to the root directory and make sure that new files are present
'''

import os
import sys
import platform
import shutil

class Extract_to_HD():

    from kickstart_script import mount_code_dir, status_write
    global var_set
    global get_code
    global status_write
    global mount_code_dir
    var_set = sys.argv[3].split('=')

    #def spellcheck_readme(self):
        #'''opens the readme file and checks contents'''
        #import xapian
        #status_write('\nChecking Readme for spelling errors')
        #if 'linux' in sys.platform: readme_file = open(self.root_dir+'readme.lin').read()
        #else: readme_file = open(self.root_dir+'readme.txt').read()
        #errors = xapian.Database.spellings_begin(readme_file)
        #if len(errors) == 0: status_write('\nNo spelling errors in readme and files extracted successfully, README file: %s\nTEST PASSED' % str(readme_file))
        #else: status_write('\nspelling error found in readme: \n%s \nfiles extracted successfully\nTEST FAILED' % str(errors))
    #end

    def check_for_readme(self):
        '''checks for readme and prints output from file'''
        if 'readme.lin' or 'readme.txt' in os.listdir(self.root_dir):
            #self.spellcheck_readme()
            if 'linux' in sys.platform: suffix = '.lin'
            else: suffix = '.win'
            status_write('\nREADME FILE:\n %s\nTEST PASSED' % str(open(self.root_dir+'readme'+suffix).read()))
        else: status_write('\nFAILED to Extract readme file\nTEST FAILED')
    #end

    def check_dir(self):
        '''checks cur directory list against newly extracted files returns new files back to status'''
        if os.path.isfile(self.root_dir+'pre_dir.txt'):
            open(self.root_dir+'cur_dir.txt','w').write(str(os.listdir(self.root_dir)))
            import filecmp
            if filecmp.cmp(self.root_dir+'pre_dir.txt',self.root_dir+'cur_dir.txt'):
                status_write('\nFailed to extract the contents of the file\nTEST FAILED')
            else:
                x = 0
                while x < len(os.listdir(self.root_dir)):
                    if os.listdir(self.root_dir)[x] in open(self.root_dir+'pre_dir.txt').read(): 
                        x = x + 1 
                        continue
                    elif 'dir' in os.listdir(self.root_dir)[x] or 'start' in os.listdir(self.root_dir)[x]:
                        x = x + 1
                        continue
                    else:
                        status_write('\nExtracted file %s' % str(os.listdir(self.root_dir)[x]))
                        x = x + 1
                        continue
                self.check_for_readme()
        else: open(self.root_dir+'pre_dir.txt','w').write(str(os.listdir(self.root_dir)))
    #end

    def extract_contents(self):
        '''extracts package to root dir'''
        status_write('\nExtracting contents of %s: \n' % self.code)
        self.check_dir()
        if 'linux' in sys.platform: 
            cmdline ='./'
            tac = '-x'
        else: 
            cmdline = ''
            tac = '-s -a -x'
        try: os.popen(cmdline+self.code+' '+tac+' '+self.root_dir)
        except (OSError, WindowsError): status_write('Failed to extract contents of: %s \nTEST FAILED' % self.code)
        self.check_dir()
    #end

    def get_suffix(self):
        '''simply determines the suffix to be used to grab specific code level'''
        if 'uefi' in self.flash_type and 'linux' in sys.platform: return 'bin'
        elif 'imm' in self.flash_type and 'linux' in sys.platform: return 'bin'
        elif 'dsa' in self.flash_type and 'linux' in sys.platform: return 'bin'
        elif 'linux' in sys.platform: return 'sh'
        else: return 'exe'
    #end

    def parse_code_dir(self):
        '''check code dir for any match with the following specifications and return
        pass or fail status'''
        global code
        mount_code_dir()
        status_write('\nTEST STARTED\nSearching code dir...\n')
        if 'linux' in sys.platform:
            cmd = 'ls /mnt/server/ | grep ibm | grep -i '+self.code_level+' | grep -i linux | grep -i '+self.get_suffix()
        else:
            cmd = cmd = 'dir l: | find "ibm" | find "'+self.code_level+'" | find "windows" | find "'+self.get_suffix()+'"'
        file_list = os.popen(cmd).read().split()
        if len(file_list) == 0: return 'fail'
        else: 
            self.code = str(file_list[len(file_list)-1])
            return 'pass'
    #end

    def get_code(self):
        '''if code match found copy to root dir'''
        if self.parse_code_dir() == 'pass':
            status_write('\nGrabbing %s: \n' % self.code)
            try: shutil.copy(mount_code_dir()+self.code, self.root_dir)
            except IOError: status_write('\nFailed to copy %s from server\nTEST FAILED' % self.code)
            self.extract_contents()
        else: status_write('\ncould not find a match for this code type: %s\nTEST FAILED' % self.code_level)
    #end


    def __init__(self,flash_type=var_set[0].lower(), code_level=var_set[1]):
        self.flash_type = flash_type
        self.code_level = code_level
        self.code = ''
        if 'linux' in sys.platform: self.root_dir = '/root/'
        else: self.root_dir = 'c:\\'
        self.get_code = get_code(self)
    #end




#end







def main():
    Extract_to_HD()
#end

if __name__ == "__main__":
    print main();
