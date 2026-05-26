import time
local_time=time.localtime()
utc_time=time.gmtime()
print('local_time:',local_time);
print('utc_time',utc_time);
print("\n current time(ctime):",time.ctime())
print("current utc (gmtime):",time.gmtime())
dt=input('enter date-time (dd-mm-yyyy hh-mm-ss):')
parsed = time.strptime(dt, "%d-%m-%Y %H:%M:%S")

format1 = time.strftime("%d/%m/%Y %H:%M:%S", parsed)
format2 = time.strftime("%A, %B %d, %Y %I:%M:%S %p", parsed)

print("\nFormatted 1:", format1)
print("Formatted 2:", format2)