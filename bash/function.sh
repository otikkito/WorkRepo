#!/bin/bash

function quit {
	exit
}
function hello { 
	echo hello!
}
function e {
	echo $1
}

hello 
e hi
e wtfisgoing on
quit
echo foo
