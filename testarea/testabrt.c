#include <stdio.h>
#include <unistd.h>


int main(){
	
	printf("The pid of this program is: %d\n",getpid());
	while(1){
	printf("Still running...\n");
	sleep(3);
	}
	return 0;
}	
