with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix all && in JSX context
# 1. const paymentAttemptsContent = !isLegacyHeader(selectedHeader) && billPayments ? (
content = content.replace(
    'const paymentAttemptsContent = !isLegacyHeader(selectedHeader) && billPayments ? (',
    'const paymentAttemptsContent = !isLegacyHeader(selectedHeader) ? billPayments ? ('
)

# 2. {isLegacyHeader(selectedHeader) && (
content = content.replace(
    '{isLegacyHeader(selectedHeader) && (',
    '{isLegacyHeader(selectedHeader) ? ('
)

# 3. {!isLegacyHeader(selectedHeader) && (
content = content.replace(
    '{!isLegacyHeader(selectedHeader) && (',
    '{!isLegacyHeader(selectedHeader) ? ('
)

# 4. {simEnabled && payment.status !== "SUCCESS" && (
content = content.replace(
    '{simEnabled && payment.status !== "SUCCESS" && (',
    '{simEnabled && payment.status !== "SUCCESS" ? ('
)

# 5. {payment.status === "PENDING" && payment.request?.upi_uri && (
content = content.replace(
    '{payment.status === "PENDING" && payment.request?.upi_uri && (',
    '{payment.status === "PENDING" && payment.request?.upi_uri ? ('
)

# 6. {payment.status === "PENDING" && (
content = content.replace(
    '{payment.status === "PENDING" && (',
    '{payment.status === "PENDING" ? ('
)

# 7. {simEnabled && payment.status !== "SUCCESS" && ( (second occurrence)
# Already handled

# 7. {payment.status === "PENDING" && ( (second occurrence)
# Already handled

# Now fix the closing brackets for ternary expressions
# For {condition ? (jsx)} the closing should be : null)}
# But we need to be careful - only for the ones we converted

# Fix closing brackets for the converted ternaries
# Pattern: )} -> : null)} for the specific converted ternaries

# For the paymentAttemptsContent ternary: )} -> : null)}
content = content.replace(
    'billPayments.payments.length === 0 ? (\n      <p className="pay-panel-note">\n        No payment has been requested for this bill yet.\n      </p>\n    ) : (\n      <div className="pay-attempts">',
    'billPayments.payments.length === 0 ? (\n      <p className="pay-panel-note">\n        No payment has been requested for this bill yet.\n      </p>\n      : null) : (\n      <div className="pay-attempts">'
)

# Fix the closing of the outer ternary for paymentAttemptsContent
content = content.replace(
    '        )}\n      </div>\n    )\n  ) : null;',
    '        : null)}\n      </div>\n    : null)\n  : null;'
)

with open(r'C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main\frontend\src\Orders.jsx', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed all && in JSX context')