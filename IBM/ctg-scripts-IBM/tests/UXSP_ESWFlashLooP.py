#! timeout 10080minutes
# Timeout is set to 1 week

__author__="Wil Coulbourn"
__date__ ="$Jun 29, 2010 11:04:26 AM$"

import commands
import glob
import os
import platform
import shutil
import socket
import sys
from kickstart_script import status_write
from kickstart_script import reboot

def check_file(file, localfile):
    try:
        if not os.path.exists(file):
            return False
        if not os.path.exists(localfile):
            return False
        if (os.path.getsize(localfile) !=  os.path.getsize(file)):
            return False
        return True
    except IOError:
        return False # or True, whatever your default is

# Check the os type
if 'ESX' in platform.release():
    ostype = 'vmware'
else:
    if 'linux' in sys.platform:
        ostype = 'linux'
    elif 'win' in sys.platform:
        ostype = 'windows'
    else:
        status_write("\nUndetermined OS type")
        status_write("\nTEST FAILED")
        sys.exit(0)

if ostype == 'linux' or ostype == 'vmware':
    uxsp_base_dir = '/uxsp'
    log_dir = '/var/log/IBM_Support'
    mountpoint = '/opt/uxsp'
    outlog_base = '/opt/uxsp/log_files'
elif ostype == 'windows':
    uxsp_base_dir = "C:\\uxsp"
    log_dir = 'C:\\IBM_Support'
    mountpoint = 'U:'
    outlog_base = 'U:\\log_files'

# Set UXSP directory
for name in os.listdir(uxsp_base_dir):
    if os.path.isfile(name):
        pass
    else:
        if not name.startswith('elxocm'):
            uxsp_name = name
            uxsp_dir = uxsp_base_dir + os.path.sep + uxsp_name

if os.path.ismount(mountpoint): pass
else:
    status_write("\nMounting uxsp drive")
    if ostype == 'linux' or ostype == 'vmware':
        try: os.popen("mount //10.10.1.8/uxsp /opt/uxsp -o \
        user=uxsp,pass=uxsp")
        except OSError:
            status_write("\nCannot find log base share drive: " + mountpoint)
            status_write("\nCheck to see if directory is mounted.")
            status_write('\nTEST FAILED')
    else:
        try: os.system('net use U: \\\\10.10.1.8\\uxsp uxsp /USER:uxsp')
        except OSError:
            status_write("\nCannot find log base share drive: " + mountpoint)
            status_write("\nCheck to see if directory is mounted.")
            status_write('\nTEST FAILED')

if os.path.isdir(outlog_base + os.path.sep + 'conf'):
    pass
else:
    try: os.mkdir(outlog_base + os.path.sep + 'conf')
    except OSError: print 'Cannot create directory: ' + outlog_base + \
    os.path.sep + 'conf'

# Set null values for variables
loopmax = ''
log_dirname = ''
loopcount = 0
error_flag = 0
# Evaluate command line option and assign machine type
scriptargs = sys.argv[3].split(',')
for args in scriptargs:
    argsvalue = args.split('=')
    if "loopmax" in args:
        loopmax = argsvalue[1]
    elif "log_directory" in args:
        log_dirname = argsvalue[1]
    elif "machine_name" in args:
        machine_name = argsvalue[1]

eswflash_conf_file = outlog_base + os.path.sep + 'conf' + os.path.sep + \
'eswflash_conf_' + machine_name

if os.path.isfile(eswflash_conf_file):
    if os.path.getsize(eswflash_conf_file) >= 1:
        eswflash_conf = open(eswflash_conf_file,'r+')
        for line in eswflash_conf:
            info = line.split(":")
            info[1] = info[1].strip()
            if 'loopcount' in line:
                loopcount = int(info[1])
            if 'loopmax' in line:
                loopmax = info[1]
            if 'log_dirname' in line:
                log_dirname = info[1]
            if 'machine_name' in line:
                machine_name = info[1]
            if 'error_flag' in line:
                error_flag = int(info[1])
        eswflash_conf.close()

if len(loopmax) > 0:
    loopmax = int(loopmax)
else:
    loopmax = -1

if loopcount > 0:
    pass
else:
    loopcount = 0

if len(log_dirname) > 0:
    pass
else:
    log_dirname = 'ESWFlash_' + machine_name
outlog_dir = outlog_base + os.path.sep + log_dirname

if os.path.isdir(outlog_dir):
    pass
else:
    try: os.mkdir(outlog_dir)
    except OSError:
        status_write('Cannot create directory: ' + remote_basepath)
        status_write("\nTEST FAILED")
        
#TESTTEST
status_write('\nloopcount: ' + str(loopcount))

# Main looping mechanism
while loopmax == -1 or loopcount < loopmax:
    loopcount += 1
    uxsp_exe = glob.glob(uxsp_dir + os.path.sep + 'uxspi*')
    flash_list = []
    flash_filename = glob.glob(uxsp_dir + os.path.sep + "*fw_bmc_*xml")
    if len(flash_filename) > 0:
        flash_pieces = flash_filename[0].split(os.path.sep)
        flash_list.append(flash_pieces[-1][:-4])
    flash_filename = glob.glob(uxsp_dir + os.path.sep + "brcm_fw*xml")
    if len(flash_filename) > 0:
        flash_pieces = flash_filename[0].split(os.path.sep)
        flash_list.append(flash_pieces[-1][:-4])
    flash_filename = glob.glob(uxsp_dir + os.path.sep + "*fw_bios_*xml")
    if len(flash_filename) > 0:
        flash_pieces = flash_filename[0].split(os.path.sep)
        flash_list.append(flash_pieces[-1][:-4])
    flash_filename = glob.glob(uxsp_dir + os.path.sep + "*fw_rsa*xml")
    if len(flash_filename) > 0:
        flash_pieces = flash_filename[0].split(os.path.sep)
        flash_list.append(flash_pieces[-1][:-4])
    flash_filename = glob.glob(uxsp_dir + os.path.sep + "*fw_uefi_*xml")
    if len(flash_filename) > 0:
        flash_pieces = flash_filename[0].split(os.path.sep)
        flash_list.append(flash_pieces[-1][:-4])
    flash_filename = glob.glob(uxsp_dir + os.path.sep + "*fw_dsa_*xml")
    if len(flash_filename) > 0:
        flash_pieces = flash_filename[0].split(os.path.sep)
        flash_list.append(flash_pieces[-1][:-4])
    flash_filename = glob.glob(uxsp_dir + os.path.sep + "*fw_diag_*xml")
    if len(flash_filename) > 0:
        flash_pieces = flash_filename[0].split(os.path.sep)
        flash_list.append(flash_pieces[-1][:-4])
    flash_filename = glob.glob(uxsp_dir + os.path.sep + "*fw_imm_*xml")
    if len(flash_filename) > 0:
        flash_pieces = flash_filename[0].split(os.path.sep)
        flash_list.append(flash_pieces[-1][:-4])
    flash_filename = glob.glob(uxsp_dir + os.path.sep + "*fw_fpga*xml")
    if len(flash_filename) > 0:
        flash_pieces = flash_filename[0].split(os.path.sep)
        flash_list.append(flash_pieces[-1][:-4])

    file_list = ' -i '

    for files in flash_list:
        file_list = file_list + files + ','

    file_list = file_list[:-1]

    command = str(uxsp_exe[0]) + ' update -u -s all --nouxsp '\
    ' -o all --local=' + str(uxsp_dir) + file_list

    # Run UXSP flash command
    os.system(command)

    # Find most recent log file
    if ostype == 'linux' or ostype == 'vmware':
        command = 'ls -tr ' + log_dir + '| tail -n 1'
        uxsp_log_filename = commands.getstatusoutput(command)
        uxsp_log_file = open(log_dir + os.path.sep + uxsp_log_filename[1],'r')
    elif ostype == 'windows':
        command = 'dir /O-D /B "' + log_dir + os.path.sep + 'UXSPI*log"'
        uxsp_log_file_list = os.popen(command)
        uxsp_log_filename = uxsp_log_file_list.read()
        uxsp_log_filename = uxsp_log_filename.split('\n')
        uxsp_log_file = open(log_dir + os.path.sep + uxsp_log_filename[0],'r')

    status_write("\nWriting abbreviated log file")
    uxsp_log_out = open(outlog_dir + os.path.sep + "Log_file_" + \
    str(loopcount),'w')

    errors_found = 0
    error_messages = ''
    for line in uxsp_log_file:
        if "=====================================" in line:
            for line2 in uxsp_log_file:
                if not "Tranferring image" in line2 and not \
                "Updating firmware" in line2 and not "Erasing block" in line2 \
                and "Programming block" not in line2:
                    uxsp_log_out.write(line2)

                    if "unsuccessful" in line2.lower() or "fail" in line2.lower() \
                    or "not success" in line2.lower():
                        error_messages = error_messages + "\n" + line2
                        errors_found = 1
                    if "completed with return code: " in line2.lower() and \
                    line2.endswith(': 0'):
                        error_messages = error_messages + "\n" + line2
                        errors_found = 1

    if errors_found == 1:
        status_write("\nAny Errors found are listed here:")
        status_write(error_messages)
        error_flag = 1
    else:
        status_write("\nNo Errors found in this iteration.")

    status_write("\nCompleted abbreviated log file")

    status_write("\nWriting copy of full log file")

    log_file_list = [d for d in os.listdir(log_dir) if \
    os.path.isfile(log_dir + os.path.sep + d)]
    for f in log_file_list:
        if f.startswith('UXSPI') and f.endswith('log'):
            srcfile = os.path.join(log_dir, f)
            destfile = os.path.join(outlog_dir, f)
            while (check_file(srcfile, destfile) is False):
                try:
                    shutil.copy2(srcfile, destfile)
                except IOError:
                    pass

    status_write("\nCompleted copy of full log file")
    uxsp_log_file.close()
    uxsp_log_out.close()
    eswflash_conf = open(eswflash_conf_file,'w')
    eswflash_conf.write("loopcount: " + str(loopcount) + '\n')
    eswflash_conf.write("loopmax: " + str(loopmax) + '\n')
    eswflash_conf.write("log_dirname: " + log_dirname + '\n')
    eswflash_conf.write("error_flag: " + str(error_flag) + '\n')
    eswflash_conf.close()
    status_write("\nRebooting system.")
    reboot()

os.remove(eswflash_conf_file)
if error_flag == 0:
    status_write("\nTEST PASSED")
else:
    status_write("\nErrors detected.")
    status_write("\nTEST FAILED")
