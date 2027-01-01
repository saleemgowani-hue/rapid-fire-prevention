# Rapid Fire Prevention - Business Management Software

## Laptop par (offline)
1. Python 3.11+ install karein ("Add python.exe to PATH" par tick).
2. Zip extract karke `START_RAPID_FIRE.bat` par double click karein. Pehli baar internet chahiye; Desktop par icon ban jata hai.
3. Apna Admin login banayein. Data `data/rapid_fire.db` me rehta hai. Har hafte Backup menu lein.

## Online (Supabase + Streamlit Cloud)
1. Supabase > SQL Editor me `supabase_setup.sql` paste karke RUN karein.
2. Is folder ki files (fonts, .streamlit, .github sahit) GitHub repo me daalein. **Repo Private rakhein** (bank details aur signature andar hain). `data`, `venv`, `secrets.toml` upload na karein.
3. Streamlit Cloud me app banayein, main file `app.py`, Advanced settings > Secrets:

```
SUPABASE_URL = "https://PROJECT.supabase.co"
SUPABASE_KEY = "Supabase ki secret key (sb_secret_...)"
APP_PASSWORD = "pehle login ka password (6+ akshar)"
APP_ACTIVE = "yes"
```
4. Pehla login: ID `admin`, password APP_PASSWORD wala.
5. Payment na aaye to `APP_ACTIVE = "no"`: software band, data surakshit. `"yes"` se wapas chalu.
6. App ka link ban jaye to `keep_awake.py` me APP_URL badlein (app har 4 ghante jaagti rahegi).

## Shuru karne ka kram
Settings > Numbers & rules me aakhri bill, challan, certificate ke baad ka number bharein > Items & Stock me rate aur opening stock > Customers (purana baaki ho to opening balance) > kaam shuru.

## Roz ka kaam
Quotation / Proforma > Received Challan (maal aaya, spare extinguisher diya) > Delivery Challan > Invoice > Certificate > Due Date Tag > Payment > Due Reminders.
Koi bhi step chhod sakte hain, har document alag se bhi banta hai. PO No. aur PO Date optional hain.

## Training certificate
Invoice ya Certificate khol kar "Training certificate" dabayein, ya client ke kehne par Training Certificates menu se alag banayein. Letterhead ke number, pata aur usual text Settings > Company > Training certificate letterhead me badalte hain.

## Due date
Servicing 3 mahine, Refilling 12, HP testing 36, New supply 12. Settings > Due dates me mahine, kitne din pehle yaad dilana hai aur message badal sakte hain. Har document par tareekh alag se bhi badal sakti hai.

## Signature
Har employee ka apna login banayein (Settings > Users & signatures). Employee "My Signature" me safed kaagaz par kiye signature ki photo daale. Uski ID se bane har document par wahi signature aata hai. Signature backup file me nahi aata.

## Dhyan rakhein
- GST: abhi sirf PAN hai, isliye "Bill of Supply" banta hai. Settings me GSTIN bharte hi Tax Invoice ka option aata hai. GST rate, HSN aur kaun sa bill banana hai, CA se confirm karein.
- HP testing ki muddat sabhi type ke liye 36 mahine hai; CO2 ya kisi aur type ki alag ho to us document par tareekh badal dein.
- Naam aur pata English me likhein.

Software by SSG Softech Solution | 9993199719
