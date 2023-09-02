#!/usr/bin/python

# To change this template, choose Tools | Templates
# and open the template in the editor.

__author__="Wil Coulbourn"
__date__ ="$Jun 18, 2010 3:28:37 PM$"

# Extracts information from the uxsp XML files and checks the package contents
# to ensure a complete package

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

# Initialize file list and counter variables
bincount = 0
chgcount = 0
execount = 0
tgzcount = 0
xmlcount = 0
binfiles = []
chgfiles = []
exefiles = []
tgzfiles = []
xmlfiles = []

xmlfile = open(uxsp_filename)

for line in xmlfile:
    if '.bin' in line or '.chg' in line or '.exe' in line or \
    '.tgz' in line or '.xml' in line:
        line2 = re.split('[<>]',line)
        if line2[2].endswith('bin'):
            if not line2[2] in binfiles:
                binfiles.append(line2[2])
                bincount += 1
        elif line2[2].endswith('chg'):
            if not line2[2] in chgfiles:
                chgfiles.append(line2[2])
                chgcount += 1
        elif line2[2].endswith('exe'):
            if not line2[2] in exefiles:
                exefiles.append(line2[2])
                execount += 1
        elif line2[2].endswith('tgz'):
            if not line2[2] in tgzfiles:
                tgzfiles.append(line2[2])
                tgzcount += 1
        elif line2[2].endswith('xml'):
            if not line2[2] in xmlfiles:
                xmlfiles.append(line2[2])
                xmlcount += 1

# Initialize the list and counter variables
bincountdir = 0
chgcountdir = 0
execountdir = 0
tgzcountdir = 0
xmlcountdir = 0
binfilesdir = []
chgfilesdir = []
exefilesdir = []
tgzfilesdir = []
xmlfilesdir = []

for file in os.listdir(uxsp_dir):
    if '.bin' in file or '.chg' in file or '.exe' in file or \
    '.tgz' in file or '.xml' in file:
        if not file.startswith('uxspi') and not file.startswith(uxsp_name):
            if file.endswith('bin'):
                if not file in binfilesdir:
                    binfilesdir.append(file)
                    bincountdir += 1
            elif file.endswith('chg'):
                if not file in chgfilesdir:
                    chgfilesdir.append(file)
                    chgcountdir += 1
            elif file.endswith('exe'):
                if not file in exefilesdir:
                    exefilesdir.append(file)
                    execountdir += 1
            elif file.endswith('tgz'):
                if not file in tgzfilesdir:
                    tgzfilesdir.append(file)
                    tgzcountdir += 1
            elif file.endswith('xml'):
                if not file in xmlfilesdir:
                    xmlfilesdir.append(file)
                    xmlcountdir += 1


# <name>diff = files in directory that are not in xml
# <name>diff2 = files in xml that are not in directory

binfilesdiff = list(set(binfilesdir) - set(binfiles))
binfilesdiff2 = list(set(binfiles) - set(binfilesdir))
chgfilesdiff = list(set(chgfilesdir) - set(chgfiles))
chgfilesdiff2 = list(set(chgfiles) - set(chgfilesdir))
exefilesdiff = list(set(exefilesdir) - set(exefiles))
exefilesdiff2 = list(set(exefiles) - set(exefilesdir))
tgzfilesdiff = list(set(tgzfilesdir) - set(tgzfiles))
tgzfilesdiff2 = list(set(tgzfiles) - set(tgzfilesdir))
xmlfilesdiff = list(set(xmlfilesdir) - set(xmlfiles))
xmlfilesdiff2 = list(set(xmlfiles) - set(xmlfilesdir))

log_file = uxsp_dir + os.path.sep + uxsp_name +"_file_discrepancies.txt"
log = open(log_file,"w")
file_discrep = 0

if len(binfilesdiff) > 0:
    status_write("\nBinary Files in directory but not UXSP XML:")
    log.write("\nBinary Files in directory but not UXSP XML:")
    for n in binfilesdiff:
        status_write("\n    " + n)
        log.write("\n    " + n)
        file_discrep = 1
if len(binfilesdiff2) > 0:
    status_write("\nBinary Files in UXSP XML but not in directory:")
    log.write("\nBinary Files in UXSP XML but not in directory:")
    for n in binfilesdiff2:
        status_write("\n    " + n)
        log.write("\n    " + n)
        file_discrep = 1

if len(chgfilesdiff) > 0:
    status_write("\nCHG Files in directory but not UXSP XML:")
    log.write("\nCHG Files in directory but not UXSP XML:")
    for n in chgfilesdiff:
        status_write("\n    " + n)
        log.write("\n    " + n)
        file_discrep = 1
if len(chgfilesdiff2) > 0:
    status_write("\nCHG Files in UXSP XML but not in directory:")
    log.write("\nCHG Files in UXSP XML but not in directory:")
    for n in chgfilesdiff2:
        status_write("\n    " + n)
        log.write("\n    " + n)
        file_discrep = 1

if len(exefilesdiff) > 0:
    status_write("\nApplication Files in directory but not UXSP XML:")
    log.write("\nApplication Files in directory but not UXSP XML:")
    for n in exefilesdiff:
        status_write("\n    " + n)
        log.write("\n    " + n)
        file_discrep = 1
if len(exefilesdiff2) > 0:
    status_write("\nApplication Files in UXSP XML but not in directory:")
    log.write("\nApplication Files in UXSP XML but not in directory:")
    for n in exefilesdiff2:
        status_write("\n    " + n)
        log.write("\n    " + n)
        file_discrep = 1

if len(tgzfilesdiff) > 0:
    status_write("\nCompressed Files in directory but not UXSP XML:")
    log.write("\nCompressed Files in directory but not UXSP XML:")
    for n in tgzfilesdiff:
        status_write("\n    " + n)
        log.write("\n   " + n)
        file_discrep = 1
if len(tgzfilesdiff2) > 0:
    status_write("\nCompressed Files in UXSP XML but not in directory:")
    log.write("\nCompressed Files in UXSP XML but not in directory:")
    for n in tgzfilesdiff2:
        status_write("\n    " + n)
        log.write("\n    " + n)
        file_discrep = 1

if len(xmlfilesdiff) > 0:
    status_write("\nXML Files in directory but not UXSP XML:")
    log.write("\nXML Files in directory but not UXSP XML:")
    for n in xmlfilesdiff:
        status_write("\n    " + n)
        log.write("\n    " + n)
        file_discrep = 1
if len(xmlfilesdiff2) > 0:
    status_write("\nXML Files in UXSP XML but not in directory:")
    log.write("\nXML Files in UXSP XML but not in directory:")
    for n in xmlfilesdiff2:
        status_write("\n    " + n)
        log.write("\n    " + n)
        file_discrep = 1

log.close()
xmlfile.close()
if file_discrep == 1:
    status_write("\nFile discrepancies exist between directory and UXSP XML file.")
    status_write("\nTEST FAILED")
else:
    status_write("\nTEST PASSED")