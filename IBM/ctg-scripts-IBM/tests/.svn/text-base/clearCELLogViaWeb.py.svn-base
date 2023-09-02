from selenium import selenium
from kickstart_script import status_write
import unittest, time, re, sys
#TEST FAILED
class Untitled(unittest.TestCase):
    def setUp(self):
        self.verificationErrors = []
        self.selenium = selenium("localhost", 4444, "*firefox", "http://"+sys.argv[1].split('-')[0])
	status_write('\nStarting SELENIUM')
        self.selenium.start()
    
    def test_untitled(self):
        sel = self.selenium
        status_write('\nAttempting login')
        sel.open("/private/userlogin.ssi")
        sel.select_frame("userlogin_body")
        status_write('\nsupplying username: USERID')
        sel.type("loginid", "USERID")
        status_write('\nusing password: PASSW0RD')
        sel.type("pw", "PASSW0RD")
        sel.click("//input[@name='login']")
        sel.wait_for_page_to_load("30000")
        status_write('\nselecting continue button')
        sel.click("BUTTON1")
        sel.wait_for_page_to_load("30000")
        status_write('\nchoosing EVENT LOG link')
        sel.click("//table[6]/tbody/tr/td[3]/a/font")
        sel.wait_for_page_to_load("30000")
        sel.select_frame("relative=up")
        sel.select_frame("data_frame")
        sel.select_frame("log_frame")
        status_write('\nfound log frame')
        status_write('\nInput value="Clear log"')
        sel.click("//input[@value='Clear Log']")
        status_write('\nSearching for confirmation box...')
        self.failUnless(re.search(r"^Are you sure you want to clear the Event Log[\s\S]$", sel.get_confirmation()))
        status_write('\nfound and accepted')
        status_write('\nAttempting logoff...')
        try:sel.open("/private/logoff")
        except Exception as e: status_write("\nCouldn't log off...REASON:%s" % str(e))
    	status_write('\nTEST PASSED')
    def tearDown(self):
        self.selenium.stop()
        self.assertEqual([], self.verificationErrors)

if __name__ == "__main__":
    unittest.main()
