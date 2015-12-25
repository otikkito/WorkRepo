#!/usr/bin/env python

# getattachments
# version 1.1
# Maintainer: None (if you want the job, just edit this line and commit!)

# Example usage:
#   getattachments 00365354 00353463
#
# Usage in a directory that starts with the target case number:
#   getattachments

# Configure first (shared with addattachments):
# echo -e '[strata]\nusername=RHNLOGIN\npassword=RHNPASS\nhost=api.access.redhat.com' > ~/.config/strata.cfg

# 2011.10.25:
#   Taking over as maintainer
# 2011.09.12:
#   Removed Pierre as maintainer now that he no longer works for RH. Lee Yarwood <lyarwood@redhat.com>
# 2011.04.26:
#   cwd / no args logic added by Anna Wiggins <awiggins@redhat.com>
# 2012.05.12:
#   added handling of the obsolete flag - don't download obsolete flags <fdewaley@redhat.com>
# 2012.11.12:
#   updated an exception to get a better error message - thanks Bryn <fdewaley@redhat.com>
# 2012.12.03:
#   Changed script behavior so it downloads attachments and save to the filename.ext_YYYYMMDDHHMMSS
#   to support attachments with the same name (see case 00742036 for an example). Vasyl Kaigorodov <vkaigoro@redhat.com>
# 2013.10.16 - Pablo Iranzo Gomez (Pablo.Iranzo@redhat.com)
#   Changed command from wget to curl and try to make it more pep8 compliant Pablo Iranzo (Pablo.Iranzo@redhat.com)
# 2013.11.22 - Pablo Iranzo Gomez (Pablo.Iranzo@redhat.com)
#   As the change in Customer Portal made yesterday, the date returned for
#   attachments mtime was no longer a date but a number, modified that part
# 2013.11.28 - Pablo Iranzo Gomez (Pablo.Iranzo@redhat.com)
#   Add -d option to automatically create folder with ticket number and title and download attachments within
# 2013.11.29 - Michele Casaburo (mcasaburo@redhat.com)
#   changed unique names generation for attachments. The mtime is now put between the
#   filename and the eventual extension
# 2013.12.02 - Pablo Iranzo (Pablo.Iranzo@redhat.com)
#   change typo for deprecated attachments
# 2014.01.07 - Anil Shashikumar Belur (abelur@redhat.com)
#   convert the time from UTC format to more human readable date & time string
# 2014.01.07 - Anil Shashikumar Belur (abelur@redhat.com)
#   include the --exclude{s}-file option, for avoiding download of rpm's or unwanted files. 
# 

# TODO:
# - shell script to recursively walk a folder and download all attachments for each case (for updating latest data)
# - Add account name to folder
# - Chdir into that created folder
# - exclude some files based on input regex. ex: -e *.rpms should exclude download of all the rpms on the case


import json
import re
import getopt
import ConfigParser
import pdb 
import datetime

# should disappear with urlgrabber
import httplib
import string
import base64
import subprocess

from os import path, getcwd, utime, chdir, makedirs
#from urlgrabber.grabber import URLGrabber
from sys import stderr, argv, exit
from urllib import quote

cfg = ConfigParser.ConfigParser()
cfg.read(path.expanduser('/var/www/sitetools/.config/strata.cfg')) #Hardcode in config location

#grabber = URLGrabber()
sosreport_re = re.compile('^sosreport-')


def option(name, encode=True):
    try:
        opt = cfg.get('strata', name)
    except Exception:
        raise Error('Please review your config (see source code)')
    else:
        if encode:
            opt = quote(opt)
        return opt


def get_ticket_cwd():
    ticket = path.split(getcwd())[1]
    ticket = ticket[0:8]
    if re.match(r'\d{8}', ticket):
        return ticket
    else:
        print('no arguments given and current directory does not start with a ticket number')
        exit(1)


def authenticate(conn):
    encd = string.strip(base64.encodestring(option('username', False) + ':' + option('password', False)))
    conn.putheader('Authorization', 'Basic ' + encd)


def print_attachment(attachment):
    print("    - file: '%s'\n      url: '%s'" % (attachment[0], attachment[1]))


def process_attachments(attachments, files_requested, ex_files):
    downloads = []
    already_downloaded = []

    for attachment in attachments:
        if sosreport_re.search(attachment[0]):
            attachment_uniq_name0 = attachment_uniq_name = attachment[0]
        else:
            # put the date in front of the file to avoid having to rename gzip files to use them
            attachment_uniq_name0 = re.sub('[- :]', '', "%s" % attachment[2]) + "_" + "%s" % attachment[0]
#            filename, fileext = path.splitext("%s" % attachment[0])
            filename = re.sub('\.tar\.bz2$|\.tar\.[gx]z$|\.[^.]*$', '', "%s" % attachment[0])
            fileext = re.sub('^' + filename, '', "%s" % attachment[0])
            # convert the time from UTC format to more human readable date & time string
	    timestamp = datetime.datetime.fromtimestamp(int(attachment[2]/1000)).strftime('_%Y-%m-%d-%H:%M:%S') 
            attachment_uniq_name = filename + "_" + re.sub('[- :]', '', "%s" % timestamp) + fileext
            #attachment_uniq_name = filename + "_" + re.sub('[- :]', '', "%s" % attachment[2]) + fileext
        # path.exists(attachment[0]) added for compatibility with previous version \
        # which used attachment[0] as a destination filename
        if path.exists(attachment_uniq_name) or path.exists(attachment_uniq_name0) or path.exists(attachment[0]):
            already_downloaded.append(attachment)
        else:
            attachment += (attachment_uniq_name,)
            downloads.append(attachment)

    if files_requested:
        # check if the file(s) requested exist in the ticket
        available_files = [a[0] for a in attachments]
        missing_files = [f for f in files_requested if f not in available_files]
        if missing_files:
            print("  files not available in the ticket:")
            for m in missing_files:
                print("    - file: %s" % m)

    if ex_files:
	# check if the file(s) are to be excluded in the ticket
        available_files = [a[0] for a in attachments]
        exclude_files = [f for f in ex_files if f in available_files]
	if exclude_files:
            print("  files excluded for download in the ticket:")
            for e in exclude_files:
                print("    - file: %s" % e)
        files_requested = [f for f in available_files if f not in exclude_files]   

    if len(already_downloaded) and files_requested:
        l = [a for a in already_downloaded if a[0] in files_requested]
        print("  already downloaded[1]:")
        map(print_attachment, l)
    elif len(already_downloaded):
        print("  already downloaded[2]:")
        map(print_attachment, already_downloaded)

    if len(downloads) and files_requested:
        l = [a for a in downloads if a[0] in files_requested]
        print("  to download:")
        map(print_attachment, l)
        map(download, l)
    elif len(downloads):
        print("  to download:")
        map(print_attachment, downloads)
        map(download, downloads)
    else:
        print("  everything is already downloaded:")


def download(attachment):
    # uri = re.sub(r'(https?://)', r"\1%s@" % (option('username')+':'+option('password')), attachment[1])
    # grabber.urlgrab(uri, attachment[0])
    subprocess.call(
        ['curl', '-s', '-u', option('username', False) + ':' + option('password', False), '-o', attachment[3],
         attachment[1]])

    # mtime now provided directly from the API in a new format

    mtime = int(attachment[2] / 1000)

    #mtime = time.strptime("%s" % int(attachment[2]/1000), "%Y-%m-%d %H:%M:%S")
    #mtime = int(str(time.mktime(mtime))[:10])
    #time.localtime(int(attachment[2]/1000))
    # utime(file, (atime, mtime)) -> use the mtime for both

    utime(attachment[3], (mtime, mtime))


def getTicketTitle(ticket):
    conn = httplib.HTTPSConnection(option('host', False))
    conn.putrequest('GET', '/rs/cases/' + str(ticket))
    conn.putheader('Accept', 'application/json')
    authenticate(conn)
    conn.endheaders()
    r = conn.getresponse()

    if r.status != 200:
        print >> stderr, '  failed getting attachments list: \'' + str(r.status) + " (" + r.reason + ")'"
        return 1

    else:
        contents = json.loads(r.read())
        #Return Ticket title with strange chars replaced to "-"
        return contents['summary'].replace(" ", "-").replace("/","-")


def getattachments(ticket, files_requested, ex_files):
    print('ticket %s:' % ticket)
    conn = httplib.HTTPSConnection(option('host', False))
    conn.putrequest('GET', '/rs/cases/' + str(ticket) + '/attachments')
    conn.putheader('Accept', 'application/json')
    authenticate(conn)
    conn.endheaders()
    r = conn.getresponse()

    if r.status != 200:
        print >> stderr, '  failed getting attachments list: \'' + str(r.status) + " (" + r.reason + ")'"
        return 1

    else:
        contents = json.loads(r.read())

        try:
            length = len(contents['attachment'])

        except KeyError:
            print('  no attachments.')
            return

        attachments = []

        for file in contents['attachment']:
            if not file['deprecated']:
                attachments.append(
                    (file['file_name'].encode('utf-8'), file['uri'].encode('utf-8'), file['last_modified_date']))
            else:
                print("skipping " + file['file_name'] + " as it was marked deprecated")

        process_attachments(attachments, files_requested, ex_files)


def usage():
    my_name = argv[0]
    print("Usage: %s [-h | --help | -f {FILENAME} | --file={FILENAME} | --files={FILENAME} | -d ] [{TICKET}]" % my_name)
    print()
    print("-h | --help    Show this message.")
    print("-d             Create folder for ticket and download attachments within")
    print("-f {FILENAME}  Only download FILENAME, option can be repeated and accepts a komma seperated list,")
    print("{TICKET}       Optional ticket number, uses the first numbers of $PWD if not given.")
    print()
    print("Examples:")
    print("$ %s 00123456" % my_name)
    print("$ %s -f sosreport.tar.gz" % my_name)
    print("$ %s --files=sosreport-hostA.tar.gz,sosreport-hostB.tar.gz 00123456" % my_name)
    print("$ %s --exclude-files=kernel-2.6.32-358.23.2.el6.x86_86.rpm,bfa-firmware-2.6.32-358.23.2.el6.x86_86.rpm 00123456" % my_name)
    print("$ %s -e *.rpm 00123456" % my_name)
    print()


if __name__ == '__main__':
    files = []
    exfiles = []

    try:
        opts, args = getopt.getopt(argv[1:], "hf:d:e:", ["help", "file=", "files=", "exclude-file=", "exclude-files="])
    except getopt.GetoptError as err:
        print(str(err))
        usage()
        exit(2)

    for o, a in opts:
        if o in ("-h", "--help"):
            usage()
            exit()
        elif o in ("-f", "--file", "--files"):
            files = files + a.split(",")
        elif o in ("-e", "--exclude-file", "--exclude-files"):
            exfiles = files + a.split(",")
        elif o in "-d":
            newpath = "/var/www/cases/%s" % a
            if not path.exists(newpath):
                makedirs(newpath)
            chdir(newpath)
            ticket = path.split(getcwd())[1]
            ticket = ticket[0:8]
        else:
            assert False, "unhandled option"

    if not args:
        args = [get_ticket_cwd()]

    if not args:
        usage()
        exit(1)

    for ticket in args:
        getattachments(ticket, files, exfiles)
