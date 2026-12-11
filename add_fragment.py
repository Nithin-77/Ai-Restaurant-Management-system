with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Add the missing fragment wrapper
content = content.replace(
    '{!isLegacyHeader(selectedHeader) && (\n  <div className="detail-section admin-pay-section">',
    '{!isLegacyHeader(selectedHeader) && (\n  <>\n  <div className="detail-section admin-pay-section">'
)

with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'w', encoding='utf-8') as f:
    f.write(content)

print('Added missing fragment wrapper')