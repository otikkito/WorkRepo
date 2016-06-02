#!/bin/bash

#this command prints the 1st,2nd, 3rd,... column of the ps -aux command
ps -aux | awk '{print $1 " " $2 " " $3 " " $4 " " $11}'
