#!/usr/bin/python

__author__="Wil Coulbourn"
__date__ ="$Jun 1, 2010 2:31:18 PM$"

# This script runs a series of tests covering upgrading UXSP.
# First is a "compare" function toshow what currently is installed
# Second an upgrade using uxsp is done with the flag "-s all"
# after the script completes a reboot is done and another compare function
# happens.
#
# Assumption: the UXSPEnvironmentSetup.py script needs to have been run
# prior to this script to ensure the executables are in place.

import commands
import glob
import os
import platform
import re
import sys
from kickstart_script import status_write
from kickstart_script import reboot

def try_int(s):
    "Convert to integer if possible."
    try: return int(s)
    except: return s

def natsort_key(s):
    "Used internally to get a tuple by which s is sorted."
    return map(try_int, re.findall(r'(\d+|\D+)', s))

def natural_cmp(a, b):
    "Natural string comparison, case sensitive."
    return cmp(natsort_key(a), natsort_key(b))

# Find out what type of OS this machine has
if 'ESX' in platform.release():
    ostype = 'vmware'
    uxsp_base_dir = '/uxsp'
    log_dir = '/var/log/IBM_Support'
else:
    if 'linux' in sys.platform:
        ostype = 'linux'
        uxsp_base_dir = '/uxsp'
        log_dir = '/var/log/IBM_Support'
    elif 'win' in sys.platform:
        ostype = 'windows'
        uxsp_base_dir = 'c:\\uxsp'
        log_dir = 'C:\\IBM_Support'

for name in os.listdir(uxsp_base_dir):
    if os.path.isfile(name):
        pass
    else:
        if not name.startswith('elxocm'):
            uxsp_name = name
            uxsp_dir = uxsp_base_dir + os.path.sep + uxsp_name

update_conf_file = log_dir + os.path.sep + 'uxspupgrade_conf'
if os.path.isdir(log_dir):
    pass
else:
    try: os.mkdir(log_dir)
    except OSError: status_write("\nCannot create log directory")

if os.path.isfile(update_conf_file):
    if os.path.getsize(update_conf_file) > 1:
        update_conf = open(update_conf_file,'r+')
        for line in update_conf:
            info = line.split(":")
            info[1] = info[1].strip()
            if 'iteration' in line:
                iteration_num = int(info[1])
            if 'success' in line:
                success_value = int(info[1])
    else:
        iteration_num = 1
        success_value = 0
else:
    iteration_num = 1
    success_value = 0

status_write("\nStarting upgrade.")
# Run uxsp compare to see what updates are available
uxsp_exe = glob.glob(uxsp_dir + os.path.sep + 'uxspi*')
uxsp_options = ""

while iteration_num <= 3:
    if iteration_num == 2:
        command = str(uxsp_exe[0]) + ' update -u ' + str(uxsp_options) + \
        ' -o all -s all --local=' + str(uxsp_dir)
    else:
        command = str(uxsp_exe[0]) + ' compare --local=' + str(uxsp_dir)

    if ostype == 'linux' or ostype == 'vmware':
        output_compare = commands.getstatusoutput(command)
    elif ostype == 'windows':
        output_compare = os.popen(command)

    compare_filename = str(log_dir) + os.path.sep + 'CompareOutput_'
    if iteration_num == 1:
        compare_filename = compare_filename + "compare_preupgrade"
    elif iteration_num == 2:
        compare_filename = compare_filename + "upgrade"
    elif iteration_num == 3:
        compare_filename = compare_filename + "compare_postupgrade"

    uxsp_output = open(compare_filename, "w")
    if ostype == 'linux' or ostype == 'vmware':
        uxsp_output.write(output_compare[1])
    elif ostype == 'windows':
        uxsp_output.write(output_compare.read())
    uxsp_output.close()

    upgrade_output = open(str(log_dir) + '/UpgradeLog_S_option', "a")

    if iteration_num == 1:
        upgrade_output.write("+------------------------+")
        upgrade_output.write("\n| Test using -s all Flag |")
        upgrade_output.write("\n+------------------------+")
        status_write("\n++Test using -s all Flag++")
        upgrade_output.write("\n+------------------------+")
        upgrade_output.write("\n| Pre Upgrade Compare    |")
        upgrade_output.write("\n+------------------------+")
    elif iteration_num == 2:
        upgrade_output.write("\n+-------------+")
        upgrade_output.write("\n|UXSP Upgrade |")
        upgrade_output.write("\n+-------------+\n")
        status_write("\n++Upgrade Complete++")
    elif iteration_num == 3:
        upgrade_output.write("\n+------------------------+")
        upgrade_output.write("\n| Post Reboot Compare    |")
        upgrade_output.write("\n+------------------------+")
        status_write("\n++Post Reboot Compare++")

    compare_file = open(compare_filename,"r")
    copy_status = 0
    failure = 0
    for line in compare_file.readlines():
        if iteration_num == 2:
            if 'Copying update files to temporary' in line:
                copy_status = 1
            if 'Finished applying selected' in line:
                copy_status = 2

            if (line.startswith('(') or line.startswith('.(')) and \
            copy_status == 1:
                upgrade_output.write("\n" + line)
                status_write("\n" + line)

            if copy_status == 2:
                if failure == 1:
                    failure = 0
                    upgrade_output.write(line)
                    status_write(line)
                if 'Error Code' in line:
                    upgrade_output.write(line)
                    status_write(line)
                    success_value = 1
                if 'Name:' in line:
                    line_elem = line.split(':')
                    software = line_elem[1].strip()
                    upgrade_output.write("\n\nSoftware: " + software + "\n")
                    status_write("\n\nSoftware: " + software + "\n")
                if 'New Version' in line:
                    line_item = line.split(':')
                    new_version = line_item[1]
                    new_version = new_version.strip()
                    upgrade_output.write(line)
                    status_write(line)
                if 'Status:' in line:
                    line_item = line.split(':')
                    install_status = line_item[1]
                    install_status = install_status.strip()
                    upgrade_output.write(line)
                    status_write(line)
                    if 'did not succeed' in line:
                        failure = 1
                if 'UXSPI_' in line:
                    line_elem = line.split()
                    for elem in line_elem:
                        if elem.startswith('UXSPI_'):
                            upgrade_output.write("\nLog File: " + elem)
                            status_write("\nLog File: " + elem)
        else:
            if 'Error Code' in line:
                upgrade_output.write(line)
                success_value = 1
            if ') [' in line:
                line_elem = line.split(']')
                software = line_elem[1].strip()
                upgrade_output.write("\n\nSoftware: " + software + "\n")
                if iteration_num == 3:
                    status_write("\n\nSoftware: " + software + "\n")
            if 'New Version' in line:
                line_item = line.split(':')
                new_version = line_item[1]
                new_version = new_version.strip()
                upgrade_output.write(line)
                if iteration_num == 3:
                    status_write(line)
            if 'Update ' in line and ':' in line:
                line_item = line.split(':')
                update_id = line_item[1]
                update_id = update_id.strip()
                upgrade_output.write(line)
                if iteration_num == 3:
                    status_write(line)
            if 'Status:' in line:
                line_item = line.split(':')
                install_status = line_item[1]
                install_status = install_status.strip()
                upgrade_output.write(line)
                if iteration_num == 3:
                    status_write(line)
            if 'Installed Version' in line:
                line_item = line.split(':')
                installed_version = line_item[1]
                installed_version = installed_version.strip()
                upgrade_output.write(line)
                if iteration_num == 3:
                    status_write(line)
                if new_version == installed_version:
                    pass
                elif installed_version == "Undetected" and (iteration_num == 1 or \
                iteration_num == 3):
                    upgrade_output.write("***Hardware Not Detected***")
                    if iteration_num == 3:
                        status_write("***Hardware Not Deteced***")
                else:
                    version_check = natural_cmp(new_version, installed_version)
                    if version_check > 0:
                        if iteration_num == 1:
                            upgrade_output.write("***Needs to be Upgraded***")
                        else:
                            upgrade_output.write("***Upgrade unsuccessful***")
                            if iteration_num == 3:
                                status_write("***Upgrade unsuccessful***")
                            success_value = 1

    if iteration_num <= 3:
        iteration_num += 1

    update_conf = open(update_conf_file,'w')
    update_conf.write("iteration: " + str(iteration_num) + '\n')
    update_conf.write("success: " + str(success_value) + '\n')
    update_conf.close()
    upgrade_output.close()
    #compare_file.close()
    if iteration_num == 3:
        reboot()

os.remove(update_conf_file)
if success_value == 1 and iteration_num > 3:
    status_write("\nTEST FAILED")
elif iteration_num >3:
    status_write("\nTEST PASSED")
