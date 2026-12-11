with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the ternary conditional - add : null before )}
# The pattern is: condition ? (jsx\n)}  ->  condition ? (jsx\n: null)}
import re

# Fix the first occurrence (line 1096 area)
content = content.replace(
    'isLegacyHeader(selectedHeader) ? (\n  <div className="legacy-notice">\n  <strong>Legacy Order</strong> — This order was created before the current order header system.\n  Status transitions and payment actions are not available for historical records.\n  </div>\n  )}',
    'isLegacyHeader(selectedHeader) ? (\n  <div className="legacy-notice">\n  <strong>Legacy Order</strong> — This order was created before the current order header system.\n  Status transitions and payment actions are not available for historical records.\n  </div>\n  : null)'
)

# Fix the closing brackets for both
# First one ends with )} at line 1101
content = content.replace(
    '  </div>\n  )}',
    '  </div>\n  : null)'
)

with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed')