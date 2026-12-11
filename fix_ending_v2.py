with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the ending structure
old = '''  {payNotice && <p className="pay-panel-note">{payNotice}</p>}

  <p className="pay-panel-note">
  A bill is marked paid only when the payment provider
  confirms it. Displaying a QR, scanning it, and a
  guest saying they have paid all leave it UNPAID.
  </p>
  )}
  </div>
  </div>
  </div>
  </div>
  )}
  </div>
  );
}'''

new = '''  {payNotice && (
  <p className="pay-panel-note">{payNotice}</p>
  )}

  <p className="pay-panel-note">
  A bill is marked paid only when the payment provider
  confirms it. Displaying a QR, scanning it, and a
  guest saying they have paid all leave it UNPAID.
  </p>

  </>

  </div>
  </div>
  </div>
  </div>
  ))}
  </div>
  );
}'''

with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace(old, new)

with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed ending structure')