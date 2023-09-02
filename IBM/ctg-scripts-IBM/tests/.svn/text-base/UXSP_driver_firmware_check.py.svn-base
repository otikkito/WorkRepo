__author__="Wil Coulbourn"
__date__ ="$Jun 21, 2010 2:30:25 PM$"

import commands
import glob
import os
import platform
import re
import sys
from kickstart_script import status_write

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

if ostype == 'linux' or ostype == 'vmware':
    uxsp_base_dir = '/uxsp'
elif ostype == 'windows':
    uxsp_base_dir = "c:\\uxsp"

for name in os.listdir(uxsp_base_dir):
    if os.path.isfile(name):
        pass
    else:
        if not name.startswith('elxocm'):
            uxsp_name = name
            uxsp_dir = uxsp_base_dir + os.path.sep + uxsp_name

# Get uxsp xml filename
uxsp_filename = glob.glob(uxsp_dir + os.path.sep + "ibm_utl_uxsp_" + \
uxsp_name + "*xml")
uxsp_filename = uxsp_filename[0]
xmlfile = open(uxsp_filename)

arch_type = platform.architecture()
if '32' in arch_type[0]:
    sys_arch_type = '1'
elif '64' in arch_type[0]:
    sys_arch_type = '2'
elif 'IA64' in arch_type[0]:
    sys_arch_type = '3'
else:
    sys_arch_type = '0'

if ostype == 'windows':
    os_typever = platform.platform(terse=True)
elif ostype == 'linux':
    os_typever = platform.dist()[0] + ' ' + platform.dist()[1]
elif ostype == 'vmware':
    vmware_release = open('/etc/vmware-release',r)
    os_typever = vmware_release.read()
    vmware_release.close()

if "2008" in os_typever:
    os_typever = '109'
elif "2003" in os_typever:
    os_typever = '103'
elif "redhat 6" in os_typever:
    os_typever = '208'
elif "redhat 5" in os_typever:
    os_typever = '203'
elif "redhat 4" in os_typever:
    os_typever = '202'
elif "redhat 3" in os_typever:
    os_typever = '201'
elif "SuSE 11" in os_typever:
    os_typever = '207'
elif "SuSE 10" in os_typever:
    os_typever = '206'
elif "SuSE 9" in os_typever:
    os_typever = '205'
elif "SuSE 8" in os_typever:
    os_typever = '204'
elif "ESX 4" in os_typever:
    os_typever = '401'
elif "ESX 3" in os_typever:
    os_typever = '302'
elif "ESX 2" in os_typever:
    os_typever = '301'
else:
    os_typever = 'Unknown'

# Initialize firmware and driver file list variables
fwlist = []
driverlist = []
fwcomp = []
drivercomp = []

# Run uxsp compare with -D and -F flags and compare to the created lists for
# differences. Output to local log file and Qtester log
uxsp_exe = glob.glob(uxsp_dir + os.path.sep + "uxspi*")
for uxsp_opt in ['-D','-F']:
    command = str(uxsp_exe[0]) + ' compare ' + uxsp_opt + ' --local=' + str(uxsp_dir)

    if ostype == 'linux' or ostype == 'vmware':
        compare_out = commands.getstatusoutput(command)
    elif ostype == 'windows':
        compare_out = os.popen(command)

    if ostype == 'linux' or ostype == 'vmware':
        output = compare_out[1].split('\n')
    elif ostype == 'windows':
        output2 = compare_out.read()
        output = output2.split('\n')

    for line in output:
        if 'Active Machine Type' in line:
            line2 = re.split('[:,()]',line)
            machine_type = line2[1].strip()
            uxsp_os_type = line2[3]

            if '32' in line2[4]:
                uxsp_arch_type = '1'
            elif 'IA64' in line2[4]:
                uxsp_arch_type = '3'
            elif '64' in line2[4]:
                uxsp_arch_type = '2'
            else:
                uxsp_arch_type = '0'

        if 'Update ID' in line:
            updatename = line.split(':')
            updatename = updatename[1].strip()
            if 'D' in uxsp_opt:
                drivercomp.append(updatename)
            elif 'F' in uxsp_opt:
                fwcomp.append(updatename)

if "2008" in uxsp_os_type:
    uxsp_os_typever = '109'
elif "2003" in uxsp_os_type:
    uxsp_os_typever = '103'
elif "redhat 6" in uxsp_os_type:
    uxsp_os_typever = '208'
elif "redhat 5" in uxsp_os_type:
    uxsp_os_typever = '203'
elif "redhat 4" in uxsp_os_type:
    uxsp_os_typever = '202'
elif "redhat 3" in uxsp_os_type:
    uxsp_os_typever = '201'
elif "SLES 11" in uxsp_os_type:
    uxsp_os_typever = '207'
elif "SLES 10" in uxsp_os_type:
    uxsp_os_typever = '206'
elif "SLES 9" in uxsp_os_type:
    uxsp_os_typever = '205'
elif "SLES 8" in uxsp_os_type:
    uxsp_os_typever = '204'
elif "ESX 4" in uxsp_os_type:
    uxsp_os_typever = '401'
elif "ESX 3" in uxsp_os_type:
    uxsp_os_typever = '302'
elif "ESX 2" in uxsp_os_type:
    uxsp_os_typever = '301'
else:
    uxsp_os_typever = 'Unknown'

# Check XMl file for driver and firware updates, then compare to output of
# UXSP to ensure that all updates appear as expected

for line in xmlfile:
    if '<SIMPLEREQ' in line:
        line2 = xmlfile.next()
        if 'CreateInstance' in line2:
        # This is a new driver/firmware element
            updatefile = ''
            type = ''
            poss_match = []
            while not '/SIMPLEREQ' in line2:
                line2 = xmlfile.next()
                if 'identificationCode"' in line2:
                    line2 = xmlfile.next()
                    line2a = re.split('[<>]',line2)
                    updatefile = line2a[2]
                elif 'type"' in line2:
                    line2 = xmlfile.next()
                    line2a = re.split('[<>]',line2)
                    type = line2a[2]
                elif 'orderedMachineTypeList' in line2:
                    line2 = xmlfile.next()
                    line2 = xmlfile.next()
                    counter = 1
                    while not '/VALUE.ARRAY' in line2:
                        if machine_type in line2:
                            line2a = re.split('[<>]',line2)
                            poss_match.append(counter)
                            print line2a
                        counter += 1
                        line2 = xmlfile.next()
                    print updatefile + " " + type + "\n"
                    print poss_match
                elif 'orderedOSList' in line2:
                    poss_match2 = []
                    line2 = xmlfile.next()
                    line2 = xmlfile.next()
                    counter = 1
                    while not '/VALUE.ARRAY' in line2:
                        if os_typever in line2:
                            line2a = re.split('[<>]',line2)
                            if counter in poss_match:
                                poss_match2.append(counter)
                        counter += 1
                        line2 = xmlfile.next()
                    print poss_match2
                    poss_match = poss_match2
                elif 'orderedOSArchitectureList' in line2:
                    poss_match2 = []
                    line2 = xmlfile.next()
                    line2 = xmlfile.next()
                    counter = 1
                    while not '/VALUE.ARRAY' in line2:
                        if sys_arch_type in line2:
                            line2a = re.split('[<>]',line2)
                            if counter in poss_match:
                                poss_match2.append(counter)
                        line2 = xmlfile.next()
                        counter += 1
            if type == '1' and len(poss_match2) > 0:
                fwlist.append(updatefile)
            elif type == '3' and len(poss_match2) > 0:
                driverlist.append(updatefile)
        else:
            pass

xmlfile.close()

# <name>diff = files in xml that are not in uxsp compare output
# <name>diff2 = files in uxsp compare out that are not in xml

fwdiff = list(set(fwlist) - set(fwcomp))
fwdiff2 = list(set(fwcomp) - set(fwlist))

driverdiff = list(set(driverlist) - set(drivercomp))
driverdiff2 = list(set(drivercomp) - set(driverlist))

log_file = uxsp_dir + os.path.sep + uxsp_name +"_uxsp_compare_discrepancies.txt"
log = open(log_file,"w")

if len(fwdiff) > 0 or len(fwdiff2) > 0 or len(driverdiff) > 0 or \
len(driverdiff2) > 0:
    status_write("\nThere are the following firmware/driver discrepancies.")
    log.write("\nThere are the following firmware/driver discrepancies.")
    if len(fwdiff) > 0:
        status_write("\nThese firmware updates are in the XML file but not" + \
        " in the uxsp compare output:")
        log.write("\nThese firmware updates are in the XML file but not" + \
        " in the uxsp compare output:")
        for f in fwdiff:
            status_write('\n' + f)
            log.write('\n' + f)
    if len(fwdiff2) > 0:
        status_write("\nThese firmware updates are in the uxsp compare output" + \
        " but not in the XML file:")
        log.write("\nThese firmware updates are in the uxsp compare output" + \
        " but not in the XML file:")
        for f in fwdiff2:
            status_write('\n' + f)
            log.write('\n' +f)
    if len(driverdiff) > 0:
        status_write("\nThese driver updates are in the XML file but not" + \
        " in the uxsp compare output:")
        log.write("\nThese driver updates are in the XML file but not" + \
        " in the uxsp compare output:")
        for f in driverdiff:
            status_write('\n' + f)
            log.write('\n' + f)
    if len(driverdiff2) > 0:
        status_write("\nThese driver updates are in the uxsp compare output" + \
        " but not in the XML file:")
        log.write("\nThese driver updates are in the uxsp compare output" + \
        " but not in the XML file:")
        for f in driverdiff2:
            status_write('\n' + f)
            log.write('\n' + f)
    status_write("\nTEST FAILED")
else:
    status_write("\nAll Drivers and Firmware match.")
    log.write("\nAll Drivers and Firmware match.")
    status_write("\nTEST PASSED")
