with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix: Add the missing closing bracket for the outer ternary
content = content.replace(
    ' )}\n\n  <div className="pay-attempt-actions">',
    ' )}\n  )}\n\n  <div className="pay-attempt-actions">'
)

with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed')