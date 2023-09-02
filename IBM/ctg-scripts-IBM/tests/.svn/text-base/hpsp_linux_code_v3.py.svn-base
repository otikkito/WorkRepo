#!/usr/bin/env python
#this will attempt to grab code and install
#utilities 
#written by ken born hp/sp
import os
import sys
import re
import time
import urllib
import platform
import commands
from urllib import urlretrieve
from kickstart_script import status_write
from subprocess import PIPE,Popen

#defining log info
working_dir = os.popen('cd ~/ ; pwd').read().rstrip("\n")
wget_path = ('fvtwiki/tools/legacy')
time2 = time.ctime()

########################################
############start functions..###########
########################################

def cmdRunner(cmd):
    global cmdOut
    global cmdError
    global cmdOutput
    cmdOut = ''
    returnCmd = ''
    status_write('\n\nrunning command\n%s\n\n' %cmd)

    p = Popen(cmd,stdout=PIPE,stderr=PIPE,shell=True)
    p.wait()
    cmdError = p.stderr.read()
    cmdOutput = p.stdout.read()
    returnCmd = p.returncode

    if returnCmd == 0:
        #status_write('command failed here is the error\n%s\n' %cmdError)
        cmdOut = 'Pass'
    else:
        #status_write('command was a success!!\n%s' %cmdOutput)
        cmdOut = 'Fail'
#end

#function to perform regex searches
def regex_string(regex_dir):
    global regex_out
    var = os.getcwd()
    var2 = os.popen('ls').read()
    var3 = str(var2)
    var4 = re.findall(regex_dir, var3)
    var4 = str(var4)
    regex_out = var4
    regex_out = str(regex_out)
    regex_out = regex_out.strip('[]')
    regex_out = regex_out[1:-1]
 #end regex

#function to remove existing code if there
def remove_existing():
    if os.path.exists(working_dir +'/linux'):
        status_write('detected /linux removing.. ')
        os.system('rm -rf ' +working_dir +'/linux')
    if os.path.exists(working_dir +'/linux.tar.gz'):
        status_write('detected linux.tar.gz removing...')
        os.system('rm -rf ' +working_dir +'/linux.tar.gz')
    status_write('"\n####rpm -e asutest####\n"')

    cmdRunner('rpm -e asutest')
    if cmdOut == 'Fail':
        status_write('command failed\n%s\n%s' %(cmdError,cmdOutput))
    else: pass
    
    if system_arch == None:
        status_write('"\n\n#### rpm -e ibmusbasm ####\n\n"')
        cmdRunner('rpm -e ibmusbasm')
        if cmdOut == 'Fail':
            status_write('command failed\n%s\n%s' %(cmdError,cmdOutput))
        else: pass
    else:
        status_write('"\n####rpm -e ibmusbasm64####\n"')
        cmdRunner('rpm -e ibmusbasm64')
        if cmdOut == 'Fail':
            status_write('command failed\n%s\n%s' %(cmdError,cmdOutput))
        else: pass

    time.sleep(2)
    status_write('Finished removing old files and code....')
    time.sleep(2)

    
#function to determine what linux distro this is running on
def linux_distro():
    global linux_dist
    linux_dist = ""
    if sys_info4[0].lower().find("suse") >=0:
        if sys_info4[1].lower().find("11") >=0:
            linux_dist = "sles11"
        if sys_info4[1].lower().find("10") >=0:
            linux_dist = "sles10"
        if sys_info4[1].lower().find("9") >=0:
            linux_dist = "sles9"
                        
    elif sys_info4[0].lower().find("red") >=0:
            if sys_info4[1].lower().find("5.") >=0:
                linux_dist = "rhel5"
            elif sys_info4[1].lower().find("4") >=0:
                linux_dist = "rhel4"
            elif sys_info4[1].lower().find("3") >=0:
                linux_dist = "rhel3"
                        
    elif sys_info5.lower().find("vmware") >=0:
        if sys_info5.lower().find("4") >=0:
            linux_dist = "vmware4"
        elif sys_info5.lower().find("3.5") >=0:
            linux_dist = "vmware3.5"
        elif sys_info5.lower().find("3") >=0:
            linux_dist = "vmware3"
    else:
	status_write('linux is: ' +linux_dist)
        linux_dist = 'FAIL'
    return linux_dist

#function to grab code from server with wget
def grab_wget():
    os.chdir(working_dir)
    status = ('Next we will pull code from server \n')
    status_write(status)
    status_write('\n####grabbing code with wget####\n')
    cmdRunner('wget --progress=dot:giga ' +wget_path +'/linux.tar.gz')
    status_write('here is cmdout \n%s\n' %cmdOut)
    status_write('here is cmdOutput\n%s\n' %cmdOutput)
    status_write('here is cmdError\n%s\n' %cmdError)
    if cmdOut == 'Pass':
        status = ('Code grab was successful\n%s\n\n'%cmdOutput)
        status_write(status)
    
        status = ('#############starting extract############### \n\n')
        status_write(status)
        cmdRunner('tar zxvf linux.tar.gz')
        if cmdOut == 'Pass':
            status = ('code extract success \n\n')
            status_write(status)
        else:
            status = ('ERROR code extract a failure \nTEST FAILED')
            status_write(status)
    else:
        #status_write(cmdOut+' \n\n')
        status = ('\nERROR Code grab a failure, attempting by 2nd method....\n')
        status_write(status)
        grab_url()
        
#function to grab code with url_retrieve module
def grab_url():
    os.chdir(working_dir)
    status = ('\nNext we will pull code from server \n')
    status_write(status)
    urlretrieve('http://fvtwiki/tools/legacy/linux.tar.gz', 'linux.tar.gz')
    if os.path.exists(working_dir +'/linux.tar.gz'):
        status_write('File exists code grab is a success....')
    else:
        statsu_write('code grab failed..goodbye....\nTEST FAILED')
        
    status_write('Attempting to extract code\n')
    cmdRunner('tar zxvf linux.tar.gz')
    if cmdOut == 'Pass':
        status = ('code extract success \n')
        status_write(status)
    else:
        status = ('INFO code extract a failure \n TEST FAILED\n')
        status_write(status)
        print 'Code extract failed, see logs'
        exit()


#function to install asu
def asu_install():
    os.chdir(working_dir+'/linux/asu')
    status_write(os.getcwd())
    status_write('\n\nstarting asu install..\n\n')

    var = os.listdir(os.getcwd())
    status_write('\nhere is var\n\n%s' %var)
    var.sort()
    status_write('\nhere is var\n\n%s' %var)
    var = var[len(var)-1]
    status_write('\nhere is var\n\n%s' %var)
    os.chdir(var)
    status_write(os.getcwd()+'\n\n')

    if system_arch == None:
        status_write('x32 system...')
        status_write('Untarring asu....')
        
        cmdRunner('tar zxvf ibm*_i*.tgz')
        if cmdOut == 'Pass':
            status_write('untar was good\n%s\n'%cmdOutput)
            cmdRunner('cp asu* /usr/local/bin/')
            if cmdOut == 'Pass':
                status_write('copy to path was good..')
            else: status_write('copy to path failed\n%s\n%s\nTEST FAILED' %(cmdError,cmdOutput))
        else: status_write('untar and copy failed\nTEST FAILED')
    else:
        status_write('x64 system...')
        status_write('Untarring asu....')
        
        cmdRunner('tar zxvf ibm*_x*.tgz')
        if cmdOut == 'Pass':
            status_write('untar was a success\n%s\n' %cmdOutput)
            cmdRunner('cp asu* /usr/local/bin/')
            if cmdOut =='Pass':
                status_write('copy to path was a success..')
            else: status_write('copy to path failed\n%s\n%s\nTEST FAILED' %(cmdError,cmdOutput))
        else: status_write('untar failed\nTEST FAILED')

    time.sleep(1)
    os.chdir(working_dir+'/linux/asu_binaries')
    time.sleep(1)
    status = ('#############starting asu_automated install############### \n')
    status_write(status)
    retval, asu1 = commands.getstatusoutput('rpmbuild --rebuild asu*.rpm')
    if retval == 0:
        status_write('Finished building .src.rpm starting rpm install\n%s\n' %asu1)
    else:
        status_write('Command failed\nTEST FAILED')
        
    asu2 = re.findall('.usr.*asutest-\d..*rpm', asu1)
    asu2 = str(asu2)
    asu2 = asu2[2:-2]
    retval2, other = commands.getstatusoutput('rpm -ivh ' +asu2)
    if retval2 == 0:
        status_write('Finished installing rpm\n%s\n' %other)
    else:
        status = ('rpm install failed\nTEST FAILED')
    
    #finished installing ASU tool(s)
#function to for the installation of crash utilities
def crash_install():   ##NEED TO UPDATE THIS LATER!!!!!!!!
    os.chdir(working_dir+ '/linux/crash/')
    regex_dir = ".rash\d.*"
    regex_string(regex_dir)
    os.chdir(regex_out)
    status_write( 'Starting crash utility install..')
    time.sleep(1)
    os.system('echo "\n####untar crashlx####\n" >> ' +log_file)
    os.system('tar xvf crashlx2.2.tar >> ' +log_file +' 2>> ' +log_file)
    print 'Finished untarring...'
    os.system('echo "\n####chmod crash####\n" >> ' +log_file)
    os.system('chmod +x make* >> ' +log_file +' 2>> ' +log_file)
    status = ('INFO starting make crash... \n')
    status_write(status)
    print 'Starting make crash....'
    os.system('echo "\n####make crashlx output####\n" >> ' +log_file)
    os.system('./makecrashlx >> ' +log_file +' 2>> ' +log_file)
    retval, output = commands.getstatusoutput('./makecrashlx >> ' +log_file +' 2>> ' +log_file)
    if retval == 0:
        print 'makecrashlx was a success....'
    else:
        print 'Ending crash utility install, makecrashlx has failed..'
        print 'there is a x64 version that can be installed manually..'
        print 'please check log file...'
        print 'if this is a XEN drive you may have to install'
        print 'the other crash utlity manaully...'
    time.sleep(6)

#function for the installation of rsa2ddt
def rsa2ddt_install(): ##NEED TO UPDATE THIS LATER!!!!!!!!!!!!!
    os.chdir(working_dir+ '/linux/')
    regex_dir = "rsa.*"
    regex_string(regex_dir)
    os.chdir(regex_out)
    print 'Starting src.rpm build for RSA2DDT...'
    status = ('INFO #############starting rsa2ddt-src-rpm install###############\n\n')
    status_write(status)
    os.system('echo "\n####rpmbuild for rsa2ddt output####\n" >> ' +log_file)
    retval, rsa2ddt = commands.getstatusoutput('rpmbuild --rebuild rsa*.rpm  2>> ' +log_file)
    if retval ==0:
        print 'src.rpm build success...'
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
    else:
        status = ('ERROR src.rpm build bombed....\n')
        status_write(status)
        print 'src.rpm build failed check logs... '
        status = ('ERROR ' +rsa2ddt+ '\n')
        status_write(status)
        status = ('ERROR command failed.. \n')
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
        exit()
        
    rsa2ddt2 = re.findall('.usr.*sr.*rsa\d...-\d.*', rsa2ddt)
    rsa2ddt2 = str(rsa2ddt2)
    rsa2ddt2 = rsa2ddt2[1:-1]
    print 'Starting rpm install...'
    status = ('INFO #############starting rsa2ddt-rpm install###############\n')
    status_write(status)
    os.system('echo "\n####rpm -ivh output for rsa2ddy####\n" >> ' +log_file)
    retval, rsa_install = commands.getstatusoutput('rpm -ivh ' +rsa2ddt2 + '>> ' +log_file +' 2>> ' +log_file)
    if retval == 0:
        print 'rsa2ddt rpm install a success..'
        status = ('INFO rsa2ddt rpm install is a success\n')
        status_write(status)
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
    else:
        print 'rsa2ddt install failed, check logs'
        print 'here is the output of the command..'
        print rsa_install
        status = ('ERROR rsa2ddt install failed...\n')
        status_write(status)
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
        exit()
    #end install of rsa2ddt

#function to install sp_dd
def spdd_install():
    os.chdir(working_dir +'/linux/sp_device_drivers/hlp251a/')
    status = ('#############starting sp_dd install###############\n\n')
    status_write(status)
    cmdRunner('tar zxvf ibm*.tgz')
    if cmdOut =='Pass':
        status_write('sp_dd untar a success...\n%s\n' %cmdOutput)
    else:
        status_write('untar failed..\n%s\n%s\nTEST FAILED' %(cmdOutput,cmdError))
        
    cmdRunner('bash install.sh --update')
    if cmdOut == 'Pass':
        status_write('sp_dd install a success...\n%s' %cmdOutput)
    else:
        status_write('sp_dd install failed..\n%s\n%s\nTEST FAILED' %(cmdError, cmdOutput))
#end sp_dd install
   
#functions for installing deps....
#install rsa2ddt for vmware4
def rsa2ddt_install_deps_vmware4():  ##NEED TO UPDATE THIS LATER!!!!!!!!!!!!!
    os.chdir(working_dir+ '/linux/misc/deps/vmware4/')
    status_write('#############starting rsa2ddt-vmware4 install###############\n')
    rsa2ddt = os.popen('rpm -ivh VMW*rsa*.rpm >> ' +log_file +' 2>> ' +log_file).read()
    print rsa2ddt
    
    if rsa2ddt == 0:
        print 'rsa2ddt install a success..'
        status = ('INFO rsa2ddt install is a success\n')
        status_write(status)
    else:
        print 'rsa2ddt install failed, check logs'
        status = ('ERROR Rsa2ddt install bombed...\n')
        status_write(status)
    #end install of rsa2ddt
    
    
#function to install asu for vmware4
def asu_install_deps_vmware4():
    os.chdir(working_dir+ '/linux/misc/deps/vmware4/')
    status = ('#############starting asutest_vmware4 install###############\n')
    status_write(status)
    cmdRunner('rpm -ivh VMW*asutest*.x86*.rpm')
    if cmdOut == 'Pass':
        status_write('isntall on vmware4 was a success')
    else:
        status_write('installation failed\n%s\n%s\nTEST FAILED' %(cmdError,cmdOutput))
    #finished installing ASU tool(s)
    
#slang install deps
def slang_install():
    if linux_dist == ('vmware3.5'):
         os.chdir(working_dir+ '/linux/misc/deps/vmware35/')
         status = ('#############starting slang_dep_vmware35 install###############\n')
         status_write(status)
         cmdRunner('rpm -ivh slang*.rpm')
         if cmdOut == 'Pass':
             status_write('slang install was a success')
         else:
               status_write('installation failed\n%s\n%s\nTEST FAILED' %(cmdError,cmdOutput))
    else:
        if linux_dist == ('sles11'):
         os.chdir(working_dir+ '/linux/misc/deps/sles11/')
         status = ('#############starting sland_deps_sles11 install###############\n')
         status_write(status)
         cmdRunner('rpm -ivh slang*.rpm')
         if slang_install == 0:
             status_write('sland install was a success...')
        else:
            status_write('installation failed\n%s\n%s\nTEST FAILED' %(cmdError,cmdOutput))
             
#end install slang_install

########################################
############..end functions..###########
########################################
#starting to log system info and create var's
sys_info1 = os.popen('vpddecode').read().rstrip("\n")
sys_info2 = os.popen('vpddecode | grep "BIOS B"').read().rstrip("\n")
sys_info3 = os.popen('uname -a').read().rstrip("\n")
system_arch = re.search('x86_64', sys_info3)
sys_info5 = os.popen('cat /etc/issue').read()
sys_info4 = platform.dist()
sys_info4 = str(sys_info4)
sys_info4 = sys_info4.split(",")
linux_dist = linux_distro()
linux_dist = str(linux_dist)
status_write(linux_dist)

#remove data if already ran and recreate/create logs
#remove_existing()

status = (working_dir+ '\n')
status_write(status)
status = ('DEBUG ' +sys_info1+ '\n')
status_write(status)
status = ('DEBUG ' +sys_info2+ '\n')
status_write(status)
status = ('DEBUG ' +sys_info3+ '\n')
status_write(status)
sys_info4 = str(sys_info4)
status = ('DEBUG ' +sys_info4+ '\n')
status_write(status)
os.chdir(working_dir)
status_write('current working dir...\n\n'+(os.getcwd()))


if linux_dist == ('FAIL'):
    status_write(linux_dist)
    status_write('This linux distro was not detected and is therefore not supported...\nGoodbye.....\nTEST FAILED')

if linux_dist == ('sles11', 'sles9', 'vmware3.5', 'vmware4'):
    
    if linux_dist == ('vmware4'):
        status_write('linux distro is ' +linux_dist)
        status_write('distro requires deps....')
        grab_url()
        asu_install()
        asu_install_deps_vmware4()
        #rsa2ddt_install_deps_vmware4()
        #crash_install()
        spdd_install()
        status = ('\r\nTEST PASSED')
        status_write(status)

    else:
        if linux_dist == ('vmware3.5'):
            status_write('linux distro is ' +linux_dist)
            status_write('distro requires deps...')
            grab_url()
            slang_install()
            asu_install()
            #crash_install()
            #rsa2ddt_install()
            spdd_install()
            status = ('\r\nTEST PASSED')
            status_write(status)
            
else:
    if linux_dist == ('sles11'):
        status_write('linux distro is ' +linux_dist)
        status_write('distro requires deps....')
        grab_wget()
        slang_install()
        asu_install()
        #crash_install()
        #rsa2ddt_install()
        spdd_install()
        status_write('\nTEST PASSED')
    else:
        if linux_dist == ('sles9'):
            status_write('linux distro is ' +linux_dist)
            status =  ('sles9 is a special case...'\
            'please the following string: $MODPROBE '
            'in /etc/hotplug/usb.rc'
            'with : modprobe'
            'after the tools have been installed'
            'you will not be able to "talk" to the'
            'RSA until the machine has been reset after the change')
            status_write(status)
            grab_wget()
            asu_install()
            #crash_install()
            #rsa2ddt_install()
            spdd_install()
            status = ('\r\nTEST PASSED')
            status_write(status)
            
if linux_dist != ('sles11', 'sles9', 'vmware3.5', 'vmware4'):
    status_write('\nlinux distro is\n' +linux_dist)
    status_write('\ndistro does not need deps..\n')
    grab_wget()
    asu_install()
    #crash_install()
    #rsa2ddt_install()
    spdd_install()
    status=('TEST PASSED')
    status_write(status)