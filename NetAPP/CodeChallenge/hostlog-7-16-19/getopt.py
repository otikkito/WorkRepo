#!/cygdrive/c/Users/kito/AppData/Local/Programs/Python/Python37/python

#getopt examples: https://www.programcreek.com/python/example/121/getopt.getopt
#command line arguments: https://www.tutorialspoint.com/python/python_command_line_arguments
#another example: https://pymotw.com/2/getopt/
import getopt
import sys

argv = sys.argv[1:]
try:
    opts, args = getopt.getopt(argv, 'hm:d', ['help', 'my_file='])
    print(opts)
    print(args)
except getopt.GetoptError:
    #Print a message or do something useful
    print('Something went wrong!')
    sys.exit(2)