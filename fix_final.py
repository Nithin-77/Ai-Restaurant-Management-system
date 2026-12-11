with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix lines 1326-1341 (0-indexed: 1325-1340)
# Current (lines 1326-1341):
# 1326: '  {payNotice && <p className="pay-panel-note">{payNotice}</p>}\n'
# 1327: '\n'
# 1328: '  <p className="pay-panel-note">\n'
# 1329: '  A bill is marked paid only when the payment provider\n'
# 1329: '  confirms it. Displaying a QR, scanning it, and a\n'
# 1330: '  guest saying they have paid all leave it UNPAID.\n'
# 1330: '</p>\n'
# 1331: '  )}\n'  <-- WRONG
# 1331: '  </div>\n'
# 1332: '  </div>\n'
# 1332: '  </div>\n'
# 1332: '  </div>\n'
# 1332: '  )}\n'  <-- WRONG
# 1332: '  </div>\n'
# 1332: '  );\n'
# 1332: '}\n'

# Replace lines 1326-1341 (indices 1325-1340) with correct version
new_lines = lines[:1325] + [
    '  {payNotice && (\n',
    '  <p className="pay-panel-note">{payNotice}</p>\n',
    '  )}\n',
    '\n',
    '  <p className="pay-panel-note">\n',
    '  A bill is marked paid only when the payment provider\n',
    '  confirms it. Displaying a QR, scanning it, and a\n',
    '  guest saying they have paid all leave it UNPAID.\n',
    '</p>\n',
    '\n',
    '  </>\n',
    '\n',
    '  </div>\n',
    '  </div>\n',
    '  </div>\n',
    '  </div>\n',
    '  ))}\n',
    '  </div>\n',
    '  );\n',
    '}\n',
    '\n',
    'export { PaymentsAndBills };\n',
    'export default Orders;\n'
]

with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print('Fixed ending')