#!/usr/bin/env python
# vim: ts=4 sts=4 sw=4 et si
"""
mailload.py - a program to simulate a mailserver-like workload
(C)2011 Red Hat, Inc.
Written by Wander Boessenkool <wander@redhat.com>
"""

import threading
import os
import shutil
import time
import sys
import random
import fcntl
from optparse import OptionParser

WORKDIR='/tmp/mailload'
SIZE=65536
RUNNING=True
READ=0
WRITTEN=0

MESSAGE=open('/dev/urandom', 'rb').read(SIZE)

VARLOCK = threading.Lock()

def lock(fd):
    fcntl.flock(f, fcntl.LOCK_EX)
def unlock(fd):
    fcntl.flock(f, fcntl.LOCK_UN)


def run_in_thread(fn):
    def run(*k, **kw):
        t = threading.Thread(target=fn, args=k, kwargs=kw)
        t.start()
    return run

def get_args():
    parser = OptionParser()
    parser.add_option('-n', '--numberofthreads', dest='threadsno',
                      help='Number of worker threads to start',
                      action='store', type='int', default=50)
    parser.add_option('-m', '--numberofmails', dest='mailsno',
                      help='Number of mail messages to simulate on disk',
                      action='store', type='int', default=10000)
    parser.add_option('-t', '--time', dest='time',
                      help='Total runtime',
                      action='store', type='int', default=30)
    parser.add_option('-k', '--keep', dest='keepdir',
                      help='Keep existing maildir',
                      action='store_true', default=False)
    return parser.parse_args()

class MailLoad(object):
    @run_in_thread
    def work(self, max_mail, readwrite=10):
        counter = 0
        global RUNNING
        global READ
        global WRITTEN
        while RUNNING:
            MSGFILENAME = os.path.join(WORKDIR, "mail%-06x" % random.randrange(0, max_mail)) 
            counter += 1
            if counter >= readwrite:
                counter = 0
                fd = open(MSGFILENAME, 'wb')
                fd.write(MESSAGE)
                fd.flush()
                fd.close()
                with VARLOCK:
                    WRITTEN += 1
            else:
                fd = open(MSGFILENAME, 'rb')
                fd.read()
                fd.close()
                with VARLOCK:
                    READ += 1

def remove_maildir(maildir):
    try:
        shutil.rmtree(maildir)
    except:
        pass

def create_maildir(maildir, number_of_mails):
    os.mkdir(maildir)
    sys.stderr.write('Creating maildir, this may take a while...\n')
    for i in xrange(number_of_mails):
        MSGFILENAME = os.path.join(maildir, "mail%-06x" % i) 
        MSGFILE = open(MSGFILENAME, 'wb')
        MSGFILE.write(MESSAGE)
        MSGFILE.flush()
        MSGFILE.close()
        if i % 1000 == 0:
            sys.stderr.write('Created %i messages\n' % i)

if __name__ == '__main__':
    options, args = get_args()

    if not options.keepdir:
        remove_maildir(WORKDIR)
        create_maildir(WORKDIR, options.mailsno)

    threads=[]
    for I in xrange(options.threadsno):
        threads.append(MailLoad())
    for thread in threads:
        thread.work(options.mailsno)
    sys.stderr.write('Started work, %s threads active\n' % threading.active_count())
    time.sleep(options.time)
    sys.stderr.write('Shutting down after %i seconds, %s message written, %s messages read\n' % (options.time, WRITTEN, READ))
    sys.stderr.write('Average %0.2f writes per second and %0.2f reads per second\n' % (WRITTEN / float(options.time), READ / float(options.time)))
    sys.stderr.write('That\'s an average of %0.2f transactions per second\n' % ( (READ + WRITTEN) / float(options.time)))
    RUNNING=False




