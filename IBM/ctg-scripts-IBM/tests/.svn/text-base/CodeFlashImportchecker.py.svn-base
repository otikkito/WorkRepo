__author__="k. born"
__date__ ="18mar11"
''' the purpose of this file is to check the import functionality of FlashImports'''
from kickstart_script import status_write,reboot,mount_code_dir
import os
import sys
#PREREQ=FlashImports.py
#PREREQ=testPrereq.py
#TEST PASSED
#TEST FAILED
status_write('\nWe passed %s as the prerq' %'FlashImports.py')
status_write('\nChecking for prereq:')

if 'lin' in sys.platform:
    rPath = '/root/'
else:
    rPath = 'c:\\'
   

tmplist = os.listdir(rPath)
for item in tmplist:
    if 'FlashImports.py' not in item:
        #status_write('\nWe did not find the prereq:   {%s}' %item)
        pass
    else:
        status_write('\nWe did find the prereq:  {%s}' %item)
        try:
            import FlashImports
            #from FlashImports import  *
            
                        
            status_write('\nWe have imported FlashImports as:  from FlashImports import *\nTesting:\n')

            #===================================================================
            # status_write('\nRunning:    {%s}' %('getWel'))
            # getwelreturn = FlashImports.getWEL('169.254.95.118')
            # #getwelreturn = getWEL('169.254.95.118')
            # status_write('\nOutput:\n%s' %str(getwelreturn))
            # 
            # status_write('\nRunning:    {%s}' %('clearWel'))
            # clearwelreturn = FlashImports.clearWEL('169.254.95.118')
            # #clearwelreturn = clearWEL('169.254.95.118')
            # status_write('\nOutput:\n%s' %str(clearwelreturn))
            # 
            # status_write('\nRunning:    {%s}' %('getVpd'))
            # getvpdreturn = FlashImports.getVpd('169.254.95.118')
            # #getvpdreturn = getVpd('169.254.95.118')
            # status_write('\nOutput:    {%s}' %str(getvpdreturn))
            # 
            #===================================================================
#            status_write('\nRunning:    {%s}' %('processVpd'))
#            processvpdreturn = FlashImports.processVpd(vpdDataInfo)
#            status_write('\nRunning:    {%s}' %str(processvpdreturn))
            
#            status_write('\nRunning:    {%s}' %('getffdcoob'))
#            getffdcoobreturn = FlashImports.getFFDCOOB('10.10.78.105')
#            status_write('\nRunning:    {%s}' %str(getffdcoobreturn))
            
            status_write('\nRunning:    {%s}' %('mountWikiTools'))
            mountwikitoolsreturn = FlashImports.mountWikiTools()
            #mountwikitoolsreturn = mountWikiTools()
            if 'pass' in mountwikitoolsreturn:
                wikitoolspath = mountwikitoolsreturn.split('#')[1]
            status_write('\nOutput:    {%s}' %str(mountwikitoolsreturn))
            
            status_write('\nRunning:    {%s}' %('mountwikiCodes'))
            mountwikicodesreturn = FlashImports.mountWikiCodes()
            if 'pass' in mountwikicodesreturn:
                wikicodespath = mountwikicodesreturn.split('#')[1]
            #mountwikicodesreturn = mountWikiCodes()
            status_write('\nOutput:    {%s}' %str(mountwikicodesreturn))
            
            #status_write('\nTEST PASSED')
        except Exception as e:  status_write('\nImports failed:\n%s\nTEST FAILED' %str(e))

'''at this point both of the wiki mounts should be up, attempt to grab asu'''
status_write('\nThe wikiToolsPath is:  {%s}' %wikitoolspath)
status_write('\nThe wikiCodesPath is:  {%s}' %wikicodespath)

status_write('\nTEST PASSED')