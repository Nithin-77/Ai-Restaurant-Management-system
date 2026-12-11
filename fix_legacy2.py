with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the ternary syntax - use ternary instead of &&
content = content.replace(
    '{!isLegacyHeader(selectedHeader) && (',
    '{!isLegacyHeader(selectedHeader) ? ('
)

# Fix the closing for this conditional
content = content.replace(
    ' )}\n}\n\n  <div className="pay-attempt-actions">',
    ' : null)}\n\n  <div className="pay-attempt-actions">'
)

with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed')