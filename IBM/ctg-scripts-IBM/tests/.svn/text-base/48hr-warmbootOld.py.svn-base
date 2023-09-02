#! /usr/bin/env python
#warmboot
#IBM WARMBOOT SCRIPT
#
#Created by J. Marcom
import filecmp, os, platform, re, sys, time, commands
from subprocess import Popen,PIPE

global current_time
global fname
global cwd
global os_type
global info

current_time = time.ctime()
__author__="J. Marcom"
__date__ ="$Jul 21, 2009 3:23:13 PM$"
#define constants
os_type = platform.system().lower()
print os_type
info = "Current TIME: "+current_time+"\nOS: "+sys.argv[2]+"\nIP address: "+sys.argv[1]
cwd = os.getcwd()
#define variables declared from sys arguements/
ip_Address  = sys.argv[1]
os_dist     = sys.argv[2]
#script_Time = sys.argv[3]

def __start_warmboot():
    #create statup file
    open('startup.txt','w').write('started')
    #check for os
    if os_type == 'linux' or os_type == 'linux2':
        __status_write('\nunmounting all') 
        os.system('umount -a')
        time.sleep(10)
        reboot_cmd = "reboot"
    else: reboot_cmd = "shutdown -r -t 1"
    for i in reversed(range(11)):
        print "Rebooting in %s" % i
        time.sleep(1)
    os.popen(reboot_cmd)
    sys.exit()
#end

def __edit_startup_file():
    #this function kicks off the warmboot process
    if os.path.exists('startup.txt'):
        __start_warmboot()
    else:
        print "editing startup files"
        if os_type == 'linux' or os_type == 'linux2':
            startup_script = "/root/.bashrc"
            script_cmd = 'sleep 180\npython 6hr-warmboot.py '+sys.argv[1]+' '+sys.argv[2]+''
        else:
            startup_script = "c:\\Documents and Settings\\Administrator\\Start Menu\\Programs\\Startup\warmboot-start.cmd"
            script_cmd = 'cd c:\\ \nstart /w 6hr-warmboot.py '+sys.argv[1]+' '+sys.argv[2]+''
        #write to startup script
        open(startup_script,'w').write(script_cmd)
#end

def __check_dmi_data():
    #check to see if this is the scripts' inital run
    if os.path.exists('initialdmi.txt'):
        if os_type == 'linux' or os_type == 'linux2':
            os.popen('dmidecode | grep -i -v table > currentdmi.txt')
        else:
            os.popen('dmidecode | find /V "Table" > currentdmi.txt')
        #compare initial and current dmi 
        if filecmp.cmp('initialdmi.txt','currentdmi.txt'):
            print "no dmi differences so far..moving on"
        else:
            print "Test has failed with dmi data change"
            dmi_error = os.popen('diff initialdmi.txt currentdmi.txt').read()
            status = "\n%s\nDMI ERROR:\n%s\nTEST FAILED" % (info, dmi_error)
            __status_write(status)
    else:
        print "getting dmi data...."
        if os_type == 'linux' or os_type == 'linux2':
            os.system('dmidecode | grep -i -v table > initialdmi.txt')
        else:
            os.system('dmidecode | find /V "Table" > initialdmi.txt')
#end

def __loop_counter():
    #this function serves as a counter:
    #check for previous loop
    if os.path.exists('loopCount.txt'):
        loop_counter = open('loopCount.txt','r').read()
        int(loop_counter)
        #get current sensor data
        #sensor_data_f = open('CurrentSensorData.txt','r').read()
        #write status
        status = "\n%s\nLoop Count: %s:TEST RUNNING" % (current_time,loop_counter)
        #write to status
        __status_write(status)
        open('loopCount.txt','w').write(str(int(loop_counter) + 1))
    else:
        #make loop file
        open('loopCount.txt','w').write('0')
#end

def __check_sensor_data(sensor_data_cpu,sensor_data_dimm,sensor_data_drive):
    #this function compares the previous data and current data and determines state of test
    #create lists of files and current variables to cycle through
    data_file  = ['SensorDataCpu.txt','SensorDataDimm.txt','SensorDataDrive.txt']
    x = 0
    while x < 3:
        #check to see if the contents in previous files are the same as the current
        if os.path.exists('Previous'+data_file[x]) and os.path.exists('Current'+data_file[x]):
            if filecmp.cmp('Previous'+data_file[x],'Current'+data_file[x]):
                print "no changes so far........."
                os.remove('Previous'+data_file[x])
                os.rename('Current'+data_file[x],'Previous'+data_file[x])
            else:
                print "cpu status changed test failed"
                cmdline = 'diff Previous'+data_file[x]+' Current'+data_file[x]
                #get differences between the files
                diff = os.popen(cmdline).read()
                #write to status file
                status = "\n%s\nstatus changed Diff:\n%s\nWARNING!" % (info, str(diff))
                __status_write(status)
        #rename to previous and get current values
        elif os.path.exists('Current'+data_file[x]):
            #rename .txt and continue
            os.rename('Current'+data_file[x],'Previous'+data_file[x])
        x = x + 1

def ipmiCmd(cmd):
    x =3
    while x > 0:
        ipmiCommand = Popen(cmd,stderr=PIPE,stdout=PIPE,shell=True)
        cmdOut, cmdError = ipmiCommand.communicate()
        ipmiCommand.wait()
        cmdReturn = ipmiCommand.returncode
        if cmdReturn == 0 or cmdReturn == 1:
            return cmdOut
        else:
            __status_write('IPMI command failed, will '\
                         +'retry %s more time. ' % str(x)\
                         +'Output: %s' % cmdError\
                         +'Return Code Value:%s' % str(cmdReturn))
        x-=1
    __status_write('Failed to get ipmi Data 3 times. \nTEST FAILED')
#end
        


def __get_sensor_data():
    #this function uses ipmitool inorder to get current sensor readings
    print "Checking sensor status for errors..please be patient"
    print "We will use IPMITOOL to get current SEL readings"
    print "getting ipmi data...please be patient"
    time.sleep(60)
    if os_type == 'linux' or os_type == 'linux2':
        os.system('/etc/init.d/ipmi start')
        sensor_data_cpu = ipmiCmd('ipmitool sdr | grep -i cpu')
        if "command failed" in sensor_data_cpu:
            "we're going to try starting ipmi again..."
            __ipmi_tool_install()
        sensor_data_dimm = ipmiCmd('ipmitool sdr | grep -i dimm')
        sensor_data_drive = ipmiCmd('ipmitool sdr | grep -i drive')
    else:
        sensor_data_cpu   = ipmiCmd('ipmiutil sensor | find /I "cpu"')
        sensor_data_dimm = ipmiCmd('ipmiutil sensor | find /I "dimm" | find /V "FRU"')
        sensor_data_drive = ipmiCmd('ipmiutil sensor | find /I "drive"')
    open('CurrentSensorDataCpu.txt','w').write(sensor_data_cpu)
    open('CurrentSensorDataDimm.txt','w').write(sensor_data_dimm)
    open('CurrentSensorDataDrive.txt','w').write(sensor_data_drive)

    #check sensor data:
    __check_sensor_data(sensor_data_cpu,sensor_data_dimm,sensor_data_drive)
    #start loop counter
    __loop_counter()

#end

def __status_write(status):
    #writes to the status file
    status_f = '6hr-warmbootOld-'+sys.argv[1]+'-'+sys.argv[2]+'.txt'
    open('6hr-warmbootOld-'+sys.argv[1]+'-'+sys.argv[2]+'.txt','a').writelines(status)
    if os_type == 'linux' or os_type == 'linux2':
        #create command line operations
        cmdline_Complete = "cp %s /mnt/web/var/www/html/complete/ " % status_f
        cmdline_Status = "cp %s /mnt/web/var/www/html/status/ " % status_f
    else:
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

def __check_time():
    #this function calculates whether the test has run for for then the alloted time
    #alloted time is determined by sys.argv[3]
    print "checking current time...."
    if os.path.exists('timeCheckEnd.txt'):
        endtimef       = open('timeCheckEnd.txt','r').read()
        currenttimef   = open('timeCheckCurrent.txt','r').read()
        pretimef       = open('pretime.txt','r').read()
        pre_time_val   = int(pretimef)
        cur_time_val   = int(currenttimef)
        end_time_val   = int(endtimef)
        #get current time value
        if int(time.strftime('%M')) < pre_time_val:
            boot_time = (60 + int(time.strftime('%M'))) - pre_time_val
        else:
            boot_time = int(time.strftime('%M')) - pre_time_val
        cur_time_val = cur_time_val + boot_time
        open('timeCheckCurrent.txt','w').write(str(cur_time_val))
        if cur_time_val >= end_time_val:
            print "test complete!"
            status = "\n%s\nTest is complete with no errors\nDMI OUTPUT:\n%s \
                        \nSensor data:\n%s\nTEST PASSED"
            __status_write(status)
        else:
            print "test is still running....."
            #write new time value
            open('timeCheckCurrent.txt','w').write(str(cur_time_val))
            open('pretime.txt','w').write(str(time.strftime('%M')))
    else:
        print "Determing when the test shall end.."
        #stop_time = (int(sys.argv[3]) * 60) + int(time.strftime('%M'))
        #new 48 hour time
        stop_time = 2880 + int(time.strftime('%M'))
        #create testend file
        open('timeCheckEnd.txt','w').write(str(stop_time))
        open('timeCheckCurrent.txt','w').write(time.strftime('%M'))
        open('pretime.txt','w').write(str(time.strftime('%M')))
        status = "\n%s\nTEST STARTED" % info
        __status_write(status)
        print "checking ipmi installation.."
        #move on to set up ipmi
        __ipmi_tool_install()
#end

def __mount_server():
    #manually mounting server instead of using urlretrieve or ftp because of environment
    if os_type == 'linux' or os_type == 'linux2':
        #check for previous code directory
        if os.path.exists('/mnt/web/'):
            print "Server "
        else:
            print "mounting status server"
            os.mkdir('/mnt/web/')
        #mount server so that we can send status of test
        print "mounting status server....."
        os.popen('mount 10.10.201.110:/ /mnt/web/')
    else:
        #mount code server and status server
        print "mounting status directory............"
        os.popen(r'net use s: \\10.10.201.110\web')
#end

def __ipmi_tool_install():
    #This function attempts to install ipmi for windows or check connection
    if os_type == 'linux' or os_type == 'linux2':
        x = 0
        while x < 20:
            time.sleep(20)
            print "starting ipmi"
            return_Code, output = commands.getstatusoutput('/etc/init.d/ipmi start')
            time.sleep(5)
            os.system('modprobe ipmi_msghandler | modprobe ipmi_devintf \
                    | modprobe ipmi_si type-kcs ports=0xca8')
            time.sleep(5)
            return_Code, output2 = commands.getstatusoutput('/etc/init.d/ipmi status')
            time.sleep(3)
            if "/dev/ipmi0 exists" in output2:
                print "getting ipmi data..."
                break
            else:
                if x > 19:
                    status = "\ncould not start ipmi interface tried multiple times\n%s\n \
                    TEST FAILED\n" % output
                    __status_write(status)
                    x = 5
                else:
                    status = "\ncould not start ipmi interface retrying..."
                    time.sleep(10)
                    __status_write(status)
                x = x + 1
        print "okay...ipmi seems to be working...moving on.."
    else:
        print "Detected windows operating system.\nSetting up IPMI..."
        if os.path.exists('loopCount.txt'):
            print "moving on..."
        else:
            print "Grabbing uxlite tools"
            time.sleep(3)
            os.popen(r'net use u: \\10.10.1.1\codes')
            try:
                os.system('copy u:\\ipmitools\\*.dll c:\\ ')
                os.system('copy u:\\ipmitools\\ipmiutil.exe c:\\')
                os.system('copy u:\\ipmitools\\sensor.cmd c:\\')
            except:
                status = "\n%s\nFailed to copy the necessary ipmi files to local directory \
                \nTEST FAILED" % info
                __status_write(status)
        #try:
            #os.system('Rundll32 ipmisetp.dll, AddTheDevice')
        #except:
            #status = "\n%s\ncould not start ipmi interface in windows \
                        #\nTEST FAILED" % info
            #__status_write(status)
#end

#Run functions
__mount_server()
__check_time()
__get_sensor_data()
__check_dmi_data()
__edit_startup_file()
__start_warmboot()






