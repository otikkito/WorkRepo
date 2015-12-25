#!/bin/expect -f


#ssh into the server machine
spawn ssh root@192.168.122.42
expect "password: "
send "ibm\r"
expect "$ "
send "ps -ef | grep ssh\r"
expect "$ "
send "exit\r"
