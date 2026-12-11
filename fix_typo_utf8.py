with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'rb') as f:
    content = f.read()
content = content.decode('utf-16-le')
content = content.replace('setView("bills": null)', 'setView("bills")')
with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'wb') as f:
    f.write(content.encode('utf-8'))
print('Done')