with open(r'C:\temp\orders_working.jsx', 'rb') as f:
    content = f.read()
content = content.decode('utf-16-le')

# Find the component function
import re
for m in re.finditer(r'function Orders|const Orders\s*=', content):
    idx = m.start()
    # Write to file instead of printing
    with open(r'C:\temp\component_start.txt', 'w', encoding='utf-8') as f:
        f.write(content[:idx+500])
    print('Written to file')
    break