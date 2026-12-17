with open('app/db/seed_data.py', 'r', encoding='utf-8') as f:
    content = f.read()

email_replacements = {
    'sophia.chen@example.com': 'aarav.sharma@example.com',
    'marcus.vance@example.com': 'ananya.patel@example.com',
    'david.oconnor@example.com': 'priya.shah@example.com',
    'elena.rostova@example.com': 'rohan.mehta@example.com',
    'amina.mansoor@example.com': 'arjun.verma@example.com',
    'julian.thorne@example.com': 'kavya.desai@example.com',
    'chloe.deschanel@example.com': 'aditya.gupta@example.com',
    'vikram.patel@example.com': 'neha.joshi@example.com',
    'liam.gallagher@example.com': 'ishaan.rao@example.com',
    'ananya.sharma@example.com': 'sneha.iyer@example.com',
    'mateo.fernandez@example.com': 'vivaan.malhotra@example.com',
    'harper.lee@example.com': 'aditi.kapoor@example.com',
    'zainab.tariq@example.com': 'rahul.nair@example.com',
    'oliver.hansen@example.com': 'meera.kulkarni@example.com',
    'priya.nair@example.com': 'karan.shah@example.com',
    'lucas.dubois@example.com': 'pooja.mishra@example.com',
    'maya.lin@example.com': 'siddharth.jain@example.com',
    'noah.takahashi@example.com': 'tanvi.trivedi@example.com',
    'carlos.mendoza@example.com': 'riya.choudhary@example.com',
    'fatima.zahra@example.com': 'dhruv.agarwal@example.com'
}

for old, new in email_replacements.items():
    content = content.replace(f'"{old}"', f'"{new}"')

content = content.replace('"assigned_to": "Alex Morgan"', '"assigned_to": "Ananya Mehta"')
content = content.replace('"assigned_to": "Elena Rostova"', '"assigned_to": "Priya Shah"')
content = content.replace('Chicago regional distribution center', 'Bhiwandi logistics hub')
content = content.replace('Chicago', 'Bhiwandi')
content = content.replace('Stripe gateway', 'UPI gateway')
content = content.replace('Copenhagen depot', 'Bhiwandi warehouse')
content = content.replace('Issued $30 store credit', 'Issued ₹2,500 store credit')

with open('app/db/seed_data.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('seed_data.py updated successfully')
