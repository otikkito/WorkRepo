#!/usr/bin/python

# Script to setup environment vairables immediately after OS install.
# The script also mounts the Ghostserver/uxsp share to the and copies the latest
# version of the approriate UXSP file ot a known location.

__author__="Wil Coulbourn"
__date__ ="$May 21, 2010 2:09:48 PM$"

import glob
import platform
import os
import shutil
import sys
from kickstart_script import status_write
# one more import below based on system type

# Set blank values for the arguments
machine_type = ''
use_archive = ''
uxlite_ver = ''

# Evaluate command line option and assign machine type
scriptargs = sys.argv[3].split(',')
for args in scriptargs:
    argsvalue = args.split('=')
    if "machine_type" in args:
        machine_type = argsvalue[1]
    elif "archive" in args:
        use_archive = argsvalue[1][:1]
    elif "uxlite" in args:
        uxlite_ver = argsvalue[1]

# Check uxlite_ver variable (if entered to ensure it's a number.
# if exists and not numeric fail
if len(uxlite_ver) > 0:
    try: float(uxlite_ver)
    except:
        status_write("\nuxlite_ver is not numeric.")
        status_write("\nTEST FAILED")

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

# Find out what type of OS this machine has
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

# Import pexpect if linux
if ostype == 'linux':
    import pexpect

# Mount share drive
if ostype == 'linux' or ostype == 'vmware':
    # Linux based system
    # Set directories and mount remote logs share
    mountpoint = '/opt/uxsp'

    if os.path.isdir(mountpoint): pass
    else:
        try: os.mkdir(mountpoint)
        except OSError: status_write('\nCannot create directory ' + mountpoint + \
        '\nTEST FAILED')

    if os.path.ismount(mountpoint): pass
    else:
        try: os.popen("mount //10.10.1.8/uxsp /opt/uxsp -o \
        user=uxsp,pass=uxsp")
        except OSError: status_write('\nCould not mount remote log directory ' + \
        mountpoint + '\nTEST FAILED')

    # Write mount info permanently to fstab
    fs = open("/etc/fstab","r")
    if 'uxsp' in fs.read():
        fs.close()
    else:
        fs.close()
        mountline = '\\\\10.10.1.8/uxsp     /opt/uxsp       cifs    user=uxsp,' + \
        'pass=uxsp  0 0\n'
        fs = open("/etc/fstab","a")
        fs.write(mountline)
        fs.close()
elif ostype == 'windows':
    # Windows based system
    # Set directories and mount uxsp share
    
    mountpoint = 'U:'

    if os.path.ismount(mountpoint): pass
    else:
        status_write("\nMounting uxsp drive")
        try: os.system('net use U: \\\\10.10.1.8\\uxsp uxsp /USER:uxsp')
        except OSError: status_write('Could not mount UXSP share drive. \nTEST FAILED')

# Set environment variables
if ostype == 'linux' or ostype == 'vmware':
    environ = open("/etc/environment","r")
    if "DSA_LOGLEVEL" in environ.read():
        environ.close()
    else:
        environ.close()
        environ = open("/etc/environment","a")
        if not (environ.write("DSA_LOGLEVEL=4\n")): pass
        else:
            status_write("Could not add DSA_LOGLEVEL environment variable \nTEST FAILED")
        if not (environ.write("UXSPI_CLEAN_INVFILE=1\n")): pass
        else:
            status_write("Could not add UXSPI_CLEAN_INVFILE environment variable \nTEST FAILED")
        environ.close()
elif ostype == 'windows':
    try: os.system('net use R: \\\\10.10.201.58\\data /PERSISTENT:NO')
    except OSError: status_write('Could not mount data share drive.\nTEST FAILED')
    if not os.system('R:/WilCoulbourn/setenv.exe -m DSA_LOGLEVEL 4'): pass
    else:
        status_write("Could not create DSA environment variable\nTEST FAILED")
    if not os.system('R:/WilCoulbourn/setenv.exe -m UXSPI_CLEAN_INVFILE 1'): pass
    else:
        status_write("Could not create UXSPI environment variable\nTEST FAILED")
    os.popen(r'''net use R: /d''')

# Find latest version of UXSPLite
uxsplite_main_dir = mountpoint + os.path.sep + 'uxlite'
if len(uxlite_ver ) > 0:
    uxsplite_ver = 'uxlite' + uxlite_ver
else:
    directory_list = [d for d in os.listdir(uxsplite_main_dir) if os.path.isdir(uxsplite_main_dir + \
    os.path.sep + d)]
    if (len(directory_list) > 0 ):
        max_num = 0
        for d in directory_list:
            if d.startswith('uxlite'):
                if float(d[6:]) > float(max_num):
                    max_num = d[6:]
                    uxsplite_ver = d

uxsplite_dir = os.path.join(uxsplite_main_dir, uxsplite_ver)

# Copy correct USXP and latest UXSPLite to local directory

if ostype == 'windows':
    uxsp_base_dir = 'C:\\uxsp\\'
    if os.path.isdir(uxsp_base_dir):
        shutil.rmtree(uxsp_base_dir,1)
    try: os.mkdir(uxsp_base_dir)
    except OSError: status_write('\nCannot create directory ' + uxsp_base_dir + \
    '\nTEST FAILED')

    if use_archive == 'Y':
        uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
        os.path.sep + 'archive' + os.path.sep + '*win*' + os.path.sep)
    else:
        uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
        os.path.sep +'*win*' + os.path.sep)
 
    if uxsp_dir:
        pass
    else:
        status_write('\nNo pertinent OS in UXSP directory.')
        status_write('\nTEST FAILED')
        exit(0)
    uxsplite_path = glob.glob(uxsplite_dir + os.path.sep + '*.exe')
    uxsplite_filename = uxsplite_path[0].split(os.path.sep)
    uxsplite_filename = uxsplite_filename[-1]

    uxsp_orig_path = glob.glob(uxsp_dir[0])
    uxsp_dest_dirname = uxsp_orig_path[0].split(os.path.sep)
    uxsp_dest_dirname = uxsp_dest_dirname[-2]
    uxsp_dest_dir = os.path.join(uxsp_base_dir,uxsp_dest_dirname)

    uxsp_dest_dir = os.path.join(uxsp_base_dir,uxsp_dest_dirname)

    try: os.mkdir(uxsp_dest_dir)
    except OSError: status_write('\nCannot create directory ' + uxsp_dest_dir + \
    '\nTEST FAILED')

    status_write("\nMain copy starting")
    for root, dirs, files in os.walk(uxsp_dir[0]):
        for f in files:
            srcfile = os.path.join(root, f)
            destfile = os.path.join(uxsp_dest_dir, f)
            while (check_file(srcfile, destfile) is False):
                try:
                    shutil.copy2(srcfile, uxsp_dest_dir)
                except IOError:
                    pass
    status_write("\nMain copy complete")

    status_write("\nUXlite copy starting")

    destfile = os.path.join(uxsp_dest_dir,uxsplite_filename)

    while (check_file(uxsplite_path[0], destfile) is False):
        try:
            shutil.copy2(uxsplite_path[0], uxsp_dest_dir)
        except IOError:
            pass
    status_write("\nUXlite copy complete")

elif ostype == 'vmware':
    uxsp_base_dir = '/uxsp'
    if os.path.isdir(uxsp_base_dir):
        shutil.rmtree(uxsp_base_dir,1)
    try: os.mkdir(uxsp_base_dir)
    except OSError: status_write('Cannot create directory ' + uxsp_base_dir + \
    '\nTEST FAILED')

    if use_archive == 'Y':
        uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
        os.path.sep + +'archive' + os.path.sep + \
        '*[Vv][Ii][Rr][Tt][Uu][Aa][Ll]*' + os.path.sep)
    else:
        uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
        os.path.sep + '*[Vv][Ii][Rr][Tt][Uu][Aa][Ll]*' + os.path.sep)


elif ostype == 'linux':
    uxsp_base_dir = '/uxsp'
    if os.path.isdir(uxsp_base_dir):
        shutil.rmtree(uxsp_base_dir,1)
    try: os.mkdir(uxsp_base_dir)
    except OSError: status_write('\nCannot create directory ' + uxsp_base_dir + \
    '\nTEST FAILED')
    linux_dist = platform.dist()
    if linux_dist[0] == 'redhat':
        if linux_dist[1].startswith('3'):
            if use_archive == 'Y':
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + 'archive' + os.path.sep + '*[Rr][Hh][Ee][Ll]*3*' + os.path.sep)
            else:
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + '*[Rr][Hh][Ee][Ll]*3*' + os.path.sep)
            uxsplite_path = glob.glob(uxsplite_dir + os.path.sep + '*[Rr][Hh][Ee][Ll]*3*')
            os_ver = 'rhel3'
        elif linux_dist[1].startswith('4'):
            if use_archive == 'Y':
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + 'archive' + os.path.sep + '*[Rr][Hh][Ee][Ll]*4*' + os.path.sep)
            else:
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + '*[Rr][Hh][Ee][Ll]*4*' + os.path.sep)
            uxsplite_path = glob.glob(uxsplite_dir + os.path.sep + '*[Rr][Hh][Ee][Ll]*4')
            os_ver = 'rhel4'
        elif linux_dist[1].startswith('5'):
            if use_archive == 'Y':
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + 'archive' + os.path.sep + '*[Rr][Hh][Ee][Ll]*5*' + os.path.sep)
            else:
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + '*[Rr][Hh][Ee][Ll]*5*' + os.path.sep)
            uxsplite_path = glob.glob(uxsplite_dir + os.path.sep + '*[Rr][Hh][Ee][Ll]*5*')
            os_ver = 'rhel5'
        elif linux_dist[1].startswith('6'):
            if use_archive == 'Y':
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + 'archive' + os.path.sep + '*[Rr][Hh][Ee][Ll]*6*' + os.path.sep)
            else:
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + '*[Rr][Hh][Ee][Ll]*6*' + os.path.sep)
            uxsplite_path = glob.glob(uxsplite_dir + os.path.sep + '*[Rr][Hh][Ee][Ll]*6*')
            os_ver = 'rhel6'
    if linux_dist[0] == 'SuSE':
        if linux_dist[1].startswith('8'):
            if use_archive == 'Y':
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + 'archive' + os.path.sep + '*[Ss][Ll][Ee][Ss]*8*' + os.path.sep)
            else:
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + '*[Ss][Ll][Ee][Ss]*8*' + os.path.sep)
            uxsplite_path = glob.glob(uxsplite_dir + os.path.sep + '*[Ss][Ll][Ee][Ss]*8*')
            os_ver = 'sles8'
        elif linux_dist[1].startswith('9'):
            if use_archive == 'Y':
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + 'archive' + os.path.sep + '*[Ss][Ll][Ee][Ss]*9*' + os.path.sep)
            else:
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + '*[Ss][Ll][Ee][Ss]*9*' + os.path.sep)
            uxsplite_path = glob.glob(uxsplite_dir + os.path.sep + '*[Ss][Ll][Ee][Ss]*9*')
            os_ver = 'sles9'
        elif linux_dist[1].startswith('10'):
            if use_archive == 'Y':
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + 'archive' + os.path.sep + '*[Ss][Ll][Ee][Ss]*10*' + os.path.sep)
            else:
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + '*[Ss][Ll][Ee][Ss]*10*' + os.path.sep)
            uxsplite_path = glob.glob(uxsplite_dir + os.path.sep + '*[Ss][Ll][Ee][Ss]*10*')
            os_ver = 'sles10'
        elif linux_dist[1].startswith('11'):
            if use_archive == 'Y':
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + 'archive' + os.path.sep + '*[Ss][Ll][Ee][Ss]*11*' + os.path.sep)
            else:
                uxsp_dir = glob.glob(mountpoint + os.path.sep + machine_type + \
                os.path.sep + '*[Ss][Ll][Ee][Ss]*11*' + os.path.sep)
            uxsplite_path = glob.glob(uxsplite_dir + os.path.sep + '*[Ss][Ll][Ee][Ss]*11*')
            os_ver = 'sles11'

if ostype == 'linux' or ostype == 'vmware':
    if uxsp_dir:
        pass
    else:
        status_write('\nNo pertinent OS in UXSP directory.')
        status_write('\nTEST FAILED')
        exit(0)
    uxsp_orig_path = glob.glob(uxsp_dir[0])
    uxsp_dest_dirname = uxsp_orig_path[0].split(os.path.sep)
    uxsp_dest_dirname = uxsp_dest_dirname[-2]
    uxsp_dest_dir = os.path.join(uxsp_base_dir,uxsp_dest_dirname)
    
    try: os.mkdir(uxsp_dest_dir)
    except OSError: status_write('\nCannot create directory ' + uxsp_dest_dir + \
    '\nTEST FAILED')

if ostype == 'linux':
    uxsplite_path = glob.glob(uxsplite_path[0])
    uxsplite_filename = uxsplite_path[0].split(os.path.sep)
    uxsplite_filename = uxsplite_filename[-1]
    
    status_write("\nMain copy starting")
    for root, dirs, files in os.walk(uxsp_dir[0]):
        for f in files:
            srcfile = os.path.join(root, f)
            destfile = os.path.join(uxsp_dest_dir, f)
            while (check_file(srcfile, destfile) is False):
                try:
                    shutil.copy2(srcfile, uxsp_dest_dir)
                except IOError:
                    pass
    status_write("\nCopy main complete")
    
    status_write("\nUXSPLite copy starting")
    destfile = os.path.join(uxsp_dest_dir, uxsplite_filename)

    while (check_file(uxsplite_path[0], destfile) is False):
        try:
            shutil.copy2(uxsplite_path[0], uxsp_dest_dir)
        except IOError:
            pass
    status_write("\nUXSPlite copy complete")

if ostype == 'vmware':

    linux_dist = platform.dist()
    if linux_dist[1].startswith('3'):
        uxsplite_path = glob.glob(uxsplite_dir + os.path.sep + '*[Rr][Hh][Ee][Ll]*3*')
    elif linux_dist[1].startswith('5'):
        uxsplite_path = glob.glob(uxsplite_dir + os.path.sep + '*[Rr][Hh][Ee][Ll]*5*')

    uxsplite_path = glob.glob(uxsplite_path[0])
    uxsplite_filename = uxsplite_path[0].split(os.path.sep)
    uxsplite_filename = uxsplite_filename[-1]
    
    status_write("\nMain copy starting")
    for root, dirs, files in os.walk(uxsp_dir[0]):
        for f in files:
            srcfile = os.path.join(root, f)
            destfile = os.path.join(uxsp_dest_dir, f)
            while (check_file(srcfile, destfile) is False):
                try:
                    shutil.copy2(srcfile, uxsp_dest_dir)
                except IOError:
                    pass
    status_write("\nMain copy complete")

    status_write("\nUXSPLite copy starting")
    destfile = os.path.join(uxsp_dest_dir, uxsplite_filename)
    while (check_file(uxsplite_path[0], destfile) is False):
        try:
            shutil.copy2(uxsplite_path[0], uxsp_dest_dir)
        except IOError:
            pass
    status_write("\nUXSPlite copy complete")

# Copy and install EmulexOneConnect
status_write("\nBegin Emulex OneConnect install")
emul_base = mountpoint + os.path.sep + "Other" + os.path.sep + \
"EmulexOneConnectKits"
if ostype == 'linux':
    # Linux based systems
    if os_ver == 'sles11':
        emul_file = glob.glob(emul_base + os.path.sep + 'linux' + os.path.sep + '*sles11*')
    else:
        emul_file = glob.glob(emul_base + os.path.sep + 'linux' + os.path.sep + '*sles10*')

elif ostype == 'vmware':
    # VMWare based systems
    emul_file = glob.glob(emul_base + os.path.sep + 'vmware' + os.path.sep + '*')
else:
    # Windows based systems
    emul_file = glob.glob(emul_base + os.path.sep + 'windows' + os.path.sep + '*')

# Get filename for Emulex OneConnect Kit
emul_filename = emul_file[0].split(os.path.sep)
emul_filename = emul_filename[-1]
destfile = os.path.join(uxsp_base_dir,emul_filename)

while (check_file(emul_file[0], destfile) is False):
    try:
        shutil.copy2(emul_file[0],uxsp_base_dir)
    except IOError:
        pass

if emul_filename.endswith('tar') or emul_filename.endswith ('tgz'):
    # Linux based systems
    command = 'cd ' + uxsp_base_dir + '; tar -xzf ' + emul_filename
    if not (os.system(command)):
        if ostype == 'linux':
            command = "cd " + uxsp_base_dir + os.path.sep + emul_filename[:-8] +\
            ';' + uxsp_base_dir + os.path.sep + emul_filename[:-8] + \
            os.path.sep + 'install.sh'
            emul_install = pexpect.spawn('/bin/bash',['-c',command],timeout=60)
            emul_install.expect("Enter the number '1' or '2' or '3'")
            emul_install.sendline('3')
            emul_install.expect("Enter the letter 'y' or 'n'")
            emul_install.sendline('y')
            emul_install.expect("Enter the letter 'y' if yes, or 'n' if no")
            emul_install.sendline('n')
            success_state = 0
    else:
        success_state = 1
elif emul_filename.endswith('.rpm'):
    # VMWare based systems
    command = 'rpm -U --replacepkgs ' + uxsp_base_dir + os.path.sep + \
    emul_filename
    if not os.system(command):
        success_state = 0
    else:
        success_state = 1

elif emul_filename.endswith('.exe'):
    # Windows based systems
    command = uxsp_base_dir + emul_filename + " /q"

    if not os.system(command):
        success_state = 0
    else:
        success_state = 1
else:
    status_write('\nCould not install Emulex OneConnect. File is located at:')
    status_write(uxsp_base_dir)
    success_state = 1

if success_state == 0:
    status_write('\nEmulex One Kit Successfully installed')
    status_write('\nTEST PASSED')
else:
    status_write('\nEmulex One Kit failed to install properly')
    status_write('\nTEST FAILED')
