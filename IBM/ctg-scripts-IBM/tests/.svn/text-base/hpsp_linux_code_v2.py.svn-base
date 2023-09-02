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
global status_write
#defining log info
working_dir = os.popen('cd ~/ ; pwd').read().rstrip("\n")
wget_path = ('hp-rhel-1/software')
script_dir = (working_dir +"/script_logs")
log_file = script_dir+ "/logfile.txt"
time2 = time.ctime()

########################################
############start functions..###########
########################################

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
    if os.path.exists(script_dir):
        print 'script dir exists rebuilding......'
        print script_dir
        os.system('rm -rf '+script_dir)
        os.mkdir(script_dir)

    else:
        print script_dir+ ' does not exist creating..'
        os.mkdir(script_dir)

    
    if os.path.exists(log_file):
        print 'log files exist.. rebuilding'
        print log_file
        os.system('rm -rf '+log_file)
        os.system('touch '+log_file)
    else:
        print log_file+ ' does not exist creating..'
        os.system('touch '+log_file)
       
        
    if os.path.exists(working_dir +'/linux'):
        print 'detected /linux removing.. '
        os.system('rm -rf ' +working_dir +'/linux')
    if os.path.exists(working_dir +'/linux.tar.gz'):
        print 'detected linux.tar.gz removing...'
        os.system('rm -rf ' +working_dir +'/linux.tar.gz')
    os.system('echo "\n####rpm -e asutest####\n" >> ' +log_file)
    os.system('rpm -e asutest >> ' +log_file+ ' 2>> ' +log_file)
    os.system('echo "\n####rpm -e rsa2ddt####\n" >> ' +log_file)
    os.system('rpm -e rsa2ddt >> ' +log_file+ ' 2>> ' +log_file)
    
    if system_arch == None:
        os.system('echo -e "\n\n#### rpm -e ibmusbasm ####\n\n" >> ' +log_file)
        os.system('echo "\n####rpm -e ibmusbasm####\n" >> ' +log_file)
        os.system('rpm -e ibmusbasm >> ' +log_file+ ' 2>> ' +log_file)
    else:
        os.system('echo "\n####rpm -e ibmusbasm64####\n" >> ' +log_file)
        os.system('rpm -e ibmusbasm64 >> ' +log_file+ ' 2>> ' +log_file)
    

    time.sleep(2)
    print 'Finished removing old files and code....'
    time.sleep(2)
    print 'Finished creating log file...'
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
	print 'linux is: ' +linux_dist
        linux_dist = 'FAIL'
    return linux_dist

#function to grab code from server with wget
def grab_wget():
    os.chdir(working_dir)
    status = ('INFO Next we will pull code from server \n')
    log_status(status)
    status_write(status)
    print 'Attempting to grab code'
    os.system('echo "\n####grabbing code with wget####\n" >> ' +log_file)
    get_code=os.system('wget --progress=dot:giga ' +wget_path +'/linux.tar.gz >> ' +log_file +' 2>> ' +log_file)
    if get_code == 0:
        status = ('INFO Code grab was successful \n')
        log_status(status)
        status_write(status)
        print 'Code grab was successful!'
    
        print 'Attempting to extract code'    
        status = ('INFO #############starting extract############### \n')
        log_status(status)
        status_write(status)
        os.system('echo "\n####untarring linux.tar.gz####\n" >> ' +log_file)
        code_extract = os.system('tar zxvf linux.tar.gz >> ' +log_file +' 2>> ' +log_file)
        if code_extract == 0:
            status = ('INFO code extract success \n')
            log_status(status)
            status_write(status)
            print 'Code extract a success'
        else:
            status = ('ERROR code extract a failure \n TEST FAILED')
            log_status(status)
            status_write(status)
            print 'Code extract failed, see logs'
            exit()
    else:
        status = ('ERROR Code grab a failure \n')
        log(status)
        status_write(status)
        print 'Code grab a failure, please see logs at:' +log_file
        print 'attempting a different method...'
        grab_url()
        
#function to grab code with url_retrieve module
def grab_url():
    os.chdir(working_dir)
    status = ('INFO Next we will pull code from server \n')
    log_status(status)
    status_write(status)
    print 'Attempting to grab code'
    urlretrieve('http://hp-rhel-1/software/linux.tar.gz', 'linux.tar.gz')
    print os.system('ls') # test and remove... 
    if os.path.exists(working_dir +'/linux.tar.gz'):
        print 'File exists code grab is a success....'
    else:
        print 'code grab failed..goodbye..see logs..'
        status = ('TEST FAILED')
        log_status(status)
        status_write(status)
        exit()    
    print 'Code grab was successful..'
    status = ('INFO code grab was a success... \n')
    log_status(status)
    status_write(status)
    print 'Attempting to extract code'  
    os.system('echo "\n####untar linux.tar.gz from url-grab####\n" >> ' +log_file)  
    code_extract = os.system('tar zxvf linux.tar.gz >> ' +log_file +' 2>> ' +log_file)
    if code_extract == 0:
        status = ('INFO code extract success \n')
        log_status(status)
        status_write(status)
        print 'Code extract a success'
    else:
        status = ('INFO code extract a failure \n TEST FAILED\n')
        log_status(status)
        status_write(status)
        print 'Code extract failed, see logs'
        exit()


#function to install asu
def asu_install():
    os.chdir(working_dir+'/linux/asu')
    print(os.getcwd())
    regex_dir = "\d\d."
    regex_string(regex_dir)
    os.chdir(regex_out)

    if system_arch == None:
        print 'x32 system...'
        print 'Untarring asu....'
        status = ('INFO #############starting asu untar############### \n')
        log_status(status)
        status_write(status)
        os.system('echo "\n####untar asu####\n" >> ' +log_file)
        os.system('tar zxvf *_i*.tgz >> ' +log_file +' 2>> ' +log_file)
        os.system('cp asu* /usr/local/bin/')
    else:
        print 'x64 system...'
        print 'Untarring asu....'
        os.system('echo "\n####untar asu####\n" >> ' +log_file)
        os.system('tar zxvf *_x*.tgz >> ' +log_file +' 2>> ' +log_file)
        os.system('cp asu* /usr/local/bin/')

    time.sleep(1)
    os.chdir(working_dir+'/linux/asu')
    regex_dir = "asu.*bin.*"
    regex_string(regex_dir)
    os.chdir(regex_out)
    time.sleep(1)
    print 'Starting rpmbuild on .src.rpm for ASU_automated'
    status = ('INFO #############starting asu_automated install############### \n')
    log_status(status)
    status_write(status)
    os.system('echo "\n####rpmbuild sr.rpm for asu####\n" >> ' +log_file)
    retval, asu1 = commands.getstatusoutput('rpmbuild --rebuild asu*.rpm 2>> ' +log_file)
    if retval == 0:
        print 'Finished building .src.rpm starting rpm install'
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
    else:
        print 'Command failed, see logs..'
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
        exit()
        
    asu2 = re.findall('.usr.*asutest-\d..*rpm', asu1)
    asu2 = str(asu2)
    asu2 = asu2[2:-2]
    os.system('echo "\n####rpm -ivh output for asu####\n" >> ' +log_file)
    retval2, other = commands.getstatusoutput('rpm -ivh ' +asu2 +'>> ' +log_file +' 2>> ' +log_file)
    if retval2 == 0:
        print 'Finished installing rpm'
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
        status = ('DEBUG ' +other+ '\n')
        log_status(status)
        status_write(status)
    else:
        print 'Command failed, see logs..'
        status = ('ERROR command bombed.. \n')
        log_status(status)
        status_write(status)
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
        exit()
    
    #finished installing ASU tool(s)
#function to for the installation of crash utilities
def crash_install():
    os.chdir(working_dir+ '/linux/crash/')
    regex_dir = ".rash\d.*"
    regex_string(regex_dir)
    os.chdir(regex_out)
    print 'Starting crash utility install..'
    status = ('INFO #############starting crash install############### \n')
    log_status(status)
    status_write(status)
    time.sleep(1)
    os.system('echo "\n####untar crashlx####\n" >> ' +log_file)
    os.system('tar xvf crashlx2.2.tar >> ' +log_file +' 2>> ' +log_file)
    print 'Finished untarring...'
    os.system('echo "\n####chmod crash####\n" >> ' +log_file)
    os.system('chmod +x make* >> ' +log_file +' 2>> ' +log_file)
    status = ('INFO starting make crash... \n')
    log_status(status)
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
def rsa2ddt_install():
    os.chdir(working_dir+ '/linux/')
    regex_dir = "rsa.*"
    regex_string(regex_dir)
    os.chdir(regex_out)
    print 'Starting src.rpm build for RSA2DDT...'
    status = ('INFO #############starting rsa2ddt-src-rpm install###############\n\n')
    log_status(status)
    status_write(status)
    os.system('echo "\n####rpmbuild for rsa2ddt output####\n" >> ' +log_file)
    retval, rsa2ddt = commands.getstatusoutput('rpmbuild --rebuild rsa*.rpm  2>> ' +log_file)
    if retval ==0:
        print 'src.rpm build success...'
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
    else:
        status = ('ERROR src.rpm build bombed....\n')
        log_status(status)
        status_write(status)
        print 'src.rpm build failed check logs... '
        status = ('ERROR ' +rsa2ddt+ '\n')
        log_status(status)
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
    log_status(status)
    status_write(status)
    os.system('echo "\n####rpm -ivh output for rsa2ddy####\n" >> ' +log_file)
    retval, rsa_install = commands.getstatusoutput('rpm -ivh ' +rsa2ddt2 + '>> ' +log_file +' 2>> ' +log_file)
    if retval == 0:
        print 'rsa2ddt rpm install a success..'
        status = ('INFO rsa2ddt rpm install is a success\n')
        log_status(status)
        status_write(status)
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
    else:
        print 'rsa2ddt install failed, check logs'
        print 'here is the output of the command..'
        print rsa_install
        status = ('ERROR rsa2ddt install failed...\n')
        log_status(status)
        status_write(status)
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
        exit()
    #end install of rsa2ddt

#function to install sp_dd
def spdd_install():
    os.chdir(working_dir +'/linux')
    regex_dir = ".*device*.*"
    regex_string(regex_dir)
    os.chdir(regex_out)
    regex_dir = ".*hlp.*"
    regex_string(regex_dir)
    os.chdir(regex_out)
    status = ('INFO #############starting sp_dd install###############\n\n')
    log_status(status)
    status_write(status)
    print 'Starting sp_dd install...'
    os.system('echo "\n####untar sp_dd####\n" >> ' +log_file)
    retval, spdd_tar = commands.getstatusoutput('tar zxvf ibm*.tgz >> ' +log_file +' 2>> ' +log_file)
    if retval ==0:
        print 'sp_dd untar a success...'
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
    else:
        print 'sp_dd untar failed...'
        print 'here is the output from the command...:'
        print spdd_tar
        status = ('ERROR sp_dd untar failed....\n')
        log_status(status)
        status_write(status)
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
        exit()
    os.system('echo "\n####installation of sp_dd output####\n" >> ' +log_file)
    retval, spdd_install = commands.getstatusoutput('bash install.sh --update >> ' +log_file +' 2>> ' +log_file)
    if retval ==0:
        print 'sp_dd install a success...'
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
    else:
        print 'sp_dd install failed...'
        print 'here is the output from the command...:'
        print spdd_install
        status = ('ERROR sp_dd install failed....\n')
        log_status(status)
        status_write(status)
        retval = str(retval)
        #f.write('DEBUG ' +retval+ '\n')
        exit()
#end sp_dd install
   
#functions for installing deps....
#install rsa2ddt for vmware4
def rsa2ddt_install_deps_vmware4():
    os.chdir(working_dir+ '/linux/misc/deps/vmware4/')
    status = ('INFO #############starting rsa2ddt-vmware4 install###############\n')
    log_status(status)
    status_write(status)
    print 'Starting vmware4 install for rsa2ddt...'
    os.system('echo "\n####rpm -ivh vmware asu####\n" >> ' +log_file)
    rsa2ddt = os.popen('rpm -ivh VMW*rsa*.rpm >> ' +log_file +' 2>> ' +log_file).read()
    print rsa2ddt
    
    if rsa2ddt == 0:
        print 'rsa2ddt install a success..'
        status = ('INFO rsa2ddt install is a success\n')
        log_status(status)
        status_write(status)
    else:
        print 'rsa2ddt install failed, check logs'
        status = ('ERROR Rsa2ddt install bombed...\n')
        log_status(status)
        status_write(status)
    #end install of rsa2ddt
    
    
#function to install asu for vmware4
def asu_install_deps_vmware4():
    os.chdir(working_dir+'/linux/misc')
    regex_dir = "\d\d."
    regex_string(regex_dir)
    os.chdir(regex_out)

    print 'x64 system...'
    print 'untarring....'
    os.system('echo "\n####untarr asu####\n" >> ' +log_file)
    os.system('tar zxvf *_x*.tgz >> ' +log_file +' 2>> ' +log_file)
    time.sleep(1)
    #finished asu, starting asu_test
    os.chdir(working_dir+ '/linux/misc/deps/vmware4/')
    status = ('INFO #############starting asutest_vmware4 install###############\n')
    log_status(status)
    status_write(status)
    print 'Starting install of rsa2ddt for vmware4...'
    os.system('echo "\n####rpm -ivh vmware_su####\n" >> ' +log_file)
    asutest_vmawre = os.popen('rpm -ivh VMW*asutest*.x86*.rpm >> ' +log_file +' 2>> ' +log_file)
        
    if asutest_vmware == 0:
        print 'asutest_vmware install a success..'
        status = ('INFO asutest_vmware install is a success\n')
        log_status(status)
        status_write(status)
    else:
        print 'asutest_vmware install failed, check logs'
        status = ('ERROR sutest_vmware install bombed...\n')
        log_status(status)
        status_write(status)
    #finished installing ASU tool(s)
    
#slang install deps
def slang_install():
    if linux_dist == ('vmware3.5'):
         os.chdir(working_dir+ '/linux/misc/deps/vmware35/')
         status = ('INFO #############starting slang_dep_vmware35 install###############\n')
         log_status(status)
         status_write(status)
         print 'Starting slang install...'
         os.system('echo "\n####rpm -ich slang####\n" >> ' +log_file)
         slang_install = os.popen('rpm -ivh slang*.rpm >> ' +log_file +' 2>> ' +log_file).read()
         if slang_install == 0:
             print 'slang_install install a success..'
             status = ('INFO slang_install install is a success \n')
             log_status(status)
             status_write(status)
         else:
                print 'slang_install install failed, check logs'
                status = ('ERROR slang_install install bombed...\n')
                log_status(status)
                status_write(status)
    else:
        if linux_dist == ('sles11'):
         os.chdir(working_dir+ '/linux/misc/deps/sles11/')
         status = ('INFO #############starting sland_deps_sles11 install###############\n')
         log_status(status)
         status_write(status)
         print 'Starting slang install...'
         os.system('echo "\n####rpm -ivh slang####\n" >> ' +log_file)
         slang_install = os.popen('rpm -ivh slang*.rpm >> ' +log_file +' 2>> ' +log_file).read()
         if slang_install == 0:
             print 'slang_install install a success..'
             status = ('INFO slang_install install is a success\n')
             log_status(status)
             status_write(status)
        else:
             print 'slang_install install failed, check logs'
             status = ('ERROR slang_install install bombed...\n')
             log_status(status)
             status_write(status)
#end install slang_install
def exit():
    retval, output = commands.getstatusoutput('umount /media/nfs3')
    if retval == 0:
        print 'unmout success'
    else:
        print 'umount failed, here is why: ' +output
        print 'please unmount manually...'
    print 'Script is now exiting.. goodbye.....'
    sys.exit()

#function to setup log(s)
def log_setup():
    #logging var(s)
    global web_name
    global web_name2
    global web_logger
    global web_log
    global web_log2
    web_name = (sys.argv[1] + sys.argv[2])
    web_name2 = (sys.argv[0] + sys.argv[1] + sys.argv[2] + '.txt')
    web_name2 = web_name2.strip('/root/')
    web_name2 = (web_name2.strip('.py'))
    web_logger = ('/media/nfs3/')
    
    if os.path.exists(web_logger):
        print ' '
    else:
        os.mkdir('/media/nfs3')
    
    print 'web_name is \n' +web_name
    print 'web_name2 is \n' +web_name2
    print 'web_logger is \n' +web_logger
    
    os.system('umount /media/nfs3 >> ' + log_file +' 2>>' + log_file)
    os.system('mount 10.10.201.136:/mnt/data/script_data/ /media/nfs3  >>' + log_file +' 2>>' + log_file)
    
    web_log2 = ('logs/')
    web_log = (web_logger +web_name2)
    
    if os.path.exists(web_logger+web_log2+web_name):
        print(web_logger+ web_log2+ web_name + '\nthis is already here, continuing')
    else:
        os.mkdir(web_logger+web_log2 +web_name)
    
    return web_name, web_name2, web_logger, web_log, web_log2

#function to write status to log
def log_status(status):

    if status.lower().find("fail") >=0 or status.lower().find("error") >=0 or  status.lower().find("pass") >=0:
        #if fail or error is found then script exits and writes complete
        #log to server
        weblog = open(web_log, 'a')
        weblog.write(time2+'\n'+status+'\n')
        weblog.close()
        print 'moving logs to server....'
        time.sleep(2)
       
        retval, output = commands.getstatusoutput('mv -f ' +web_log+ ' ' + web_logger+web_log2+web_name)
        if retval == 0:
            print 'move of \n' +web_log+ 'to \n' +web_logger+web_log2+web_name+ '\nwas a success...'
        else:
            print 'move of \n' +web_log+ 'to \n' +web_logger+web_log2+web_name+ '\nwas a fail\n here is why:...\n'+output
        
        
        retval, output = commands.getstatusoutput('mv -f ' +log_file+ ' ' +web_logger+web_log2+web_name)
        if retval == 0:
            print 'move of ' +log_file+ 'to \n' +web_logger+web_log2+web_name+ '\nwas a success...'
        else:
            print 'move of ' +log_file+ 'to \n' +web_logger+web_log2+web_name+ '\nwas a fail\nhere is why:...\n'+output

        exit()
    else:
        weblog = open(web_log, 'a')
        weblog.write(time2 + '' +status + '\nTEST RUNNING\n\n')
        weblog.close()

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
print linux_distro

#remove data if already ran and recreate/create logs
remove_existing()
log_setup()

status = ('DEBUG System information..\n')
log_status(status)
status_write(status)
status = ('DEBUG ' +working_dir+ '\n')
log_status(status)
status_write(status)
status = ('DEBUG ' +sys_info1+ '\n')
log_status(status)
status_write(status)
status = ('DEBUG ' +sys_info2+ '\n')
log_status(status)
status_write(status)
status = ('DEBUG ' +sys_info3+ '\n')
log_status(status)
status_write(status)
sys_info4 = str(sys_info4)
status = ('DEBUG ' +sys_info4+ '\n')
log_status(status)
status_write(status)
#os.system('clear')
os.chdir(working_dir)
print 'current working dir... '+(os.getcwd())


if linux_dist == ('FAIL'):
    print linux_dist
    print 'This linux distro was not detected and is not supported...\nGoodbye.....'
    sys.exit()

if linux_dist == ('sles11', 'sles9', 'vmware3.5', 'vmware4'):
    
    if linux_dist == ('vmware4'):
        print 'linux distro is ' +linux_dist
        print 'distro requires deps....'
        grab_url()
        asu_install_deps_vmware4()
        rsa2ddt_install_deps_vmware4()
        crash_install()
        spdd_install()
        status = ('\r\nTEST PASSED')
        log_status(status)
        status_write(status)
        exit()
    else:
        if linux_dist == ('vmware3.5'):
            print 'linux distro is ' +linux_dist
            print 'distro requires deps...'
            grab_url()
            slang_install()
            asu_install()
            crash_install()
            rsa2ddt_install()
            spdd_install()
            status = ('\r\nTEST PASSED')
            status_write(status)
            log_status(status)
            exit()
else:
    if linux_dist == ('sles11'):
        print 'linux distro is ' +linux_dist
        print 'distro requires deps....'
        time.sleep(5)
        grab_wget()
        slang_install()
        asu_install()
        crash_install()
        rsa2ddt_install()
        spdd_install()
        log_info = ('TEST PASSED')
        log_status(log_info)
        status_write(log_info)
        exit()
    else:
        if linux_dist == ('sles9'):
            print 'linux distro is ' +linux_dist
            print 'sles9 is a special case...'
            print 'please the following string: $MODPROBE '
            print 'in /etc/hotplug/usb.rc'
            print 'with : modprobe'
            print 'after the tools have been installed'
            print 'you will not be able to "talk" to the'
            print 'RSA until the machine has been reset after the change'
            grab_wget()
            asu_install()
            crash_install()
            rsa2ddt_install()
            spdd_install()
            status = ('\r\nTEST PASSED')
            log_status(status)
            status_write(status)
            exit()
            
if linux_dist != ('sles11', 'sles9', 'vmware3.5', 'vmware4'):
    print 'linux distro is ' +linux_dist
    print 'distro does not need deps..'
    time.sleep(3)
    grab_wget()
    asu_install()
    crash_install()
    rsa2ddt_install()
    spdd_install()
    status=('TEST PASSED')
    log_status(status)
    status_write(status)
    exit()




sys.exit()
