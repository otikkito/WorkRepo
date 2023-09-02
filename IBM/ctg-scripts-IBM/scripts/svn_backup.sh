#!/bin/bash

## This file backs up svn to the backup server

mount 10.10.254.253:/backups /mnt/backups

svnadmin hotcopy /svn /mnt/backups/qtester/svn/
svnadmin dump /svn | gzip > /mnt/backups/qtester/svn/svn_backup.gz
umount /mnt/backups

exit 0
