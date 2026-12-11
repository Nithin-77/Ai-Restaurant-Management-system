with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Revert to && syntax for the first ternary
content = content.replace(
    'isLegacyHeader(selectedHeader) ? (\n  <div className="legacy-notice">\n  <strong>Legacy Order</strong> — This order was created before the current order header system.\n  Status transitions and payment actions are not available for historical records.\n  </div>\n  : null)',
    'isLegacyHeader(selectedHeader) && (\n  <div className="legacy-notice">\n  <strong>Legacy Order</strong> — This order was created before the current order header system.\n  Status transitions and payment actions are not available for historical records.\n  </div>\n  )'
)

with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed')