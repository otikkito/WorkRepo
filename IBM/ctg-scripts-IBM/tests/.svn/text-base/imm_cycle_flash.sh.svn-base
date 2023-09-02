#!/bin/sh
# written by: Brian Harris <brianh@us.ibm.com>
# last updated: 12/26/2009 13:40

echo ""
echo "This script will cycle through any IMM & UEFI code updates residing in the"
echo "current directory. Check summary.txt for pass/fail on each loop and"
echo "errors.txt for any failures."
echo ""
echo "How many loops of each update to perform?"

read PASSES

l="0"
now=$(date +"%m%d%y%k%M%S")

set -o pipefail

##color output support##
TXT_BOLD=$(tput bold)
TXT_RED=$(tput setaf 1)
TXT_GREEN=$(tput setaf 2)
TXT_YLW=$(tput setaf 3)
TXT_GREEN=$(tput setaf 4)
TXT_PURPLE=$(tput setaf 5)
TXT_CYAN=$(tput setaf 6)
TXT_WHITE=$(tput setaf 7)
TXT_RESET=$(tput sgr0)



FILES_LOGS=$(ls ./*.txt 2> /dev/null | wc -l)

	if [ "$FILES_LOGS" -ne "0" ]; then
		for o in *.txt; do
		mv $o $o.$now
		done
	fi

while [ $l -lt $PASSES ]; do
	
FILES_IMM=$(ls ./*imm*.bin 2> /dev/null | wc -l)

	if [ "$FILES_IMM" -ne "0" ]; then

		for x in *imm*.bin; do

	current=$(date +"%D %T")
	imm_ver=$(ipmitool -H 169.254.95.118 -U USERID -P PASSW0RD raw 0x2E 0x00 0xD0 0x51 0x00|xxd -r -p|cut -c7-13) 
	uefi_ver=$(dmidecode -s bios-version|cut -c3-16)
	dsa_ver=$(dmidecode | grep 'DSA' | cut -c49-55)
		
		echo "--LOOP $l--(IMM flash)--$current--" >> details.txt
		echo "" >> details.txt
		echo "UEFI: $uefi_ver IMM: $imm_ver DSA: $dsa_ver" >> details.txt
		echo "" >> details.txt
		echo "Currently flashing: $x" >> details.txt
		
		echo "" >> details.txt
		echo "Currently flashing: ${TXT_BOLD} $x. ${TXT_RESET} Please wait..."
		echo ""
		./$x -s 2>&1 | tee output.log

			if [ "$?" -ne "0" ]; then
			echo "${TXT_RED}FAILED! ${TXT_RESET} on loop $l flashing ${TXT_BOLD} $x ${TXT_RESET}"
			echo "FAILED! on loop $l flashing $x" >> summary.txt
			echo "Error detected. Here is the full output:" >> details.txt
			echo "----------------------------------------" >> details.txt
			cat output.log >> details.txt
			echo "----------------------------------------" >> details.txt
			echo "" >> details.txt
			else
			echo ""
			echo "${TXT_GREEN}SUCCESS! ${TXT_RESET}on loop $l flashing ${TXT_BOLD} $x ${TXT_RESET}"
			echo ""
			echo "SUCCESS! on loop $l flashing $x" >> summary.txt
			echo "Flash successful!" >> details.txt
			echo "" >> details.txt
			fi
	
		echo ""
		echo "Sleeping for 360 seconds. Press Ctrl-C to abort this script."
		echo ""
			sleep 360
			done
	fi

FILES_UPD=$(ls ./*.upd 2> /dev/null | wc -l)

	if [ "$FILES_UPD" -ne "0" ]; then

		for x in *.upd; do

	current=$(date +"%D %T")
	imm_ver=$(ipmitool -H 169.254.95.118 -U USERID -P PASSW0RD raw 0x2E 0x00 0xD0 0x51 0x00|xxd -r -p|cut -c7-13) 
	uefi_ver=$(dmidecode -s bios-version|cut -c3-16)
	dsa_ver=$(dmidecode | grep 'DSA' | cut -c49-55)
		
		echo "--LOOP $l--(IMM flash)--$current--" >> details.txt
		echo "" >> details.txt
		echo "UEFI: $uefi_ver IMM: $imm_ver DSA: $dsa_ver" >> details.txt
		echo "" >> details.txt
		echo "Currently flashing: $x" >> details.txt
		
		echo "" >> details.txt
		echo "Currently flashing: ${TXT_BOLD} $x. ${TXT_RESET} Please wait..."
		echo ""
		./iflash --unattended --package $x 2>&1 | tee output.log

			if [ "$?" -ne "0" ]; then
			echo "${TXT_RED}FAILED! ${TXT_RESET} on loop $l flashing ${TXT_BOLD} $x ${TXT_RESET}"
			echo "FAILED! on loop $l flashing $x" >> summary.txt
			echo "Error detected. Here is the full output:" >> details.txt
			echo "----------------------------------------" >> details.txt
			cat output.log >> details.txt
			echo "----------------------------------------" >> details.txt
			echo "" >> details.txt
			else
			echo ""
			echo "${TXT_GREEN}SUCCESS! ${TXT_RESET}on loop $l flashing ${TXT_BOLD} $x ${TXT_RESET}"
			echo ""
			echo "SUCCESS! on loop $l flashing $x" >> summary.txt
			echo "Flash successful!" >> details.txt
			echo "" >> details.txt
			fi
	
	FILES_48Z=$(ls ./*48z*.upd 2> /dev/null | wc -l)

	if [ "$FILES_48Z" -ne "0" ]; then
		echo ""
		echo "Sleeping for 1200 seconds. Press Ctrl-C to abort this script."
		echo ""
			sleep 1200
	else
		echo ""
		echo "Sleeping for 360 seconds. Press Ctrl-C to abort this script."
		echo ""
			sleep 360
	fi
	done
	fi	
	
FILES_UEFI=$(ls ./*uefi*.bin 2> /dev/null | wc -l)

	if [ "$FILES_UEFI" -ne "0" ]; then

		for x in *uefi*.bin; do

	current=$(date +"%D %T")
	imm_ver=$(ipmitool -H 169.254.95.118 -U USERID -P PASSW0RD raw 0x2E 0x00 0xD0 0x51 0x00|xxd -r -p|cut -c7-13) 
	uefi_ver=$(dmidecode -s bios-version|cut -c3-16)
	dsa_ver=$(dmidecode | grep 'DSA' | cut -c49-55)

		echo "--LOOP $l--(UEFI flash)--$current--" >> details.txt
		echo "" >> details.txt
		echo "UEFI: $uefi_ver IMM: $imm_ver DSA: $dsa_ver" >> details.txt
		echo "" >> details.txt
		echo "Currently flashing: $x" >> details.txt
		
		echo "" >> details.txt
		echo "Currently flashing: ${TXT_BOLD} $x. ${TXT_RESET} Please wait..."
		echo ""
		./$x -s 2>&1 | tee output.log

			if [ "$?" -ne "0" ]; then
			echo "${TXT_RED}FAILED! ${TXT_RESET} on loop $l flashing ${TXT_BOLD} $x ${TXT_RESET}"
			echo "FAILED! on loop $l flashing $x" >> summary.txt
			echo "Error detected. Here is the full output:" >> details.txt
			echo "----------------------------------------" >> details.txt
			cat output.log >> details.txt
			echo "----------------------------------------" >> details.txt
			echo "" >> details.txt
			else
			echo ""
			echo "${TXT_GREEN}SUCCESS! ${TXT_RESET}on loop $l flashing ${TXT_BOLD} $x ${TXT_RESET}"
			echo ""
			echo "SUCCESS! on loop $l flashing $x" >> summary.txt
			echo "Flash successful!" >> details.txt
			echo "" >> details.txt
			fi
		done
	fi
	
FILES_DSA=$(ls ./*dsa*.bin 2> /dev/null | wc -l)

	if [ "$FILES_DSA" -ne "0" ]; then

		for x in *dsa*.bin; do

	current=$(date +"%D %T")
	imm_ver=$(ipmitool -H 169.254.95.118 -U USERID -P PASSW0RD raw 0x2E 0x00 0xD0 0x51 0x00|xxd -r -p|cut -c7-13) 
	uefi_ver=$(dmidecode -s bios-version|cut -c3-16)
	dsa_ver=$(dmidecode | grep 'DSA' | cut -c49-55)

		echo "--LOOP $l--(DSA flash)--$current--" >> details.txt
		echo "" >> details.txt
		echo "UEFI: $uefi_ver IMM: $imm_ver DSA: $dsa_ver" >> details.txt
		echo "" >> details.txt
		echo "Currently flashing: $x" >> details.txt
		
		echo "" >> details.txt
		echo "Currently flashing: ${TXT_BOLD} $x. ${TXT_RESET} Please wait..."
		echo ""
		./$x -s 2>&1 | tee output.log

			if [ "$?" -ne "0" ]; then
			echo "${TXT_RED}FAILED! ${TXT_RESET} on loop $l flashing ${TXT_BOLD} $x ${TXT_RESET}"
			echo "FAILED! on loop $l flashing $x" >> summary.txt
			echo "Error detected. Here is the full output:" >> details.txt
			echo "----------------------------------------" >> details.txt
			cat output.log >> details.txt
			echo "----------------------------------------" >> details.txt
			echo "" >> details.txt
			else
			echo ""
			echo "${TXT_GREEN}SUCCESS! ${TXT_RESET}on loop $l flashing ${TXT_BOLD} $x ${TXT_RESET}"
			echo ""
			echo "SUCCESS! on loop $l flashing $x" >> summary.txt
			echo "Flash successful!" >> details.txt
			echo "" >> details.txt
			fi
		done
	fi
	
l=$[$l+1]

done