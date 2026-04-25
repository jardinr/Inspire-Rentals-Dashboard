with open('Inspire_Rentals_Presentation.html', encoding='utf-8') as f:
    html = f.read()

print('Total DATA SLIDE:', html.count('DATA SLIDE'))
print('slide-liquidation:', html.count('slide-liquidation'))
