with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace from "{selectedHeader.payment_status !== "paid" && (" to the end of the component
old = '''  {selectedHeader.payment_status !== "paid" && (

 <div className="pay-attempt-actions">
 <button
 className="action-btn"
 disabled={payBusy}
 onClick={() =>
 runAdminAction("Payment request", () =>
 createPaymentRequest(selectedHeader.id),
 )
 }
 >
 Request payment / show QR
 </button>
</div>
  )}


  {payNotice && (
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

new = '''  {selectedHeader.payment_status !== "paid" && (

 <div className="pay-attempt-actions">
 <button
 className="action-btn"
 disabled={payBusy}
 onClick={() =>
 runAdminAction("Payment request", () =>
 createPaymentRequest(selectedHeader.id),
 )
 }
 >
 Request payment / show QR
 </button>
</div>
  )}


  {payNotice && (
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