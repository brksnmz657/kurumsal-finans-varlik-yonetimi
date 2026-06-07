import requests

def canli_kurlari_getir():
    """
    Ücretsiz bir API kullanarak USD ve EUR kurunun 
    TRY (Türk Lirası) karşılığını canlı olarak çeker.
    """
    try:
        # Döviz kurlarını çekmek için açık kaynaklı ve ücretsiz bir API
        url = "https://open.er-api.com/v6/latest/USD"
        response = requests.get(url)
        data = response.json()
        
        if data["result"] == "success":
            # API taban olarak USD aldığı için USD/TRY oranını doğrudan alırız
            usd_try = data["rates"]["TRY"]
            # EUR/TRY oranını bulmak için EUR oranına böleriz
            eur_usd = data["rates"]["EUR"]
            eur_try = usd_try / eur_usd
            
            return {
                "USD": round(usd_try, 2),
                "EUR": round(eur_try, 2),
                "TRY": 1.0
            }
    except Exception as e:
        print(f"API hatası oluştu: {e}")
        
    # Eğer internet yoksa veya API çökerse projenin durmaması için sabit (yedek) kurlar dönüyoruz
    return {"USD": 32.50, "EUR": 35.20, "TRY": 1.0}

if __name__ == "__main__":
    kurlar = canli_kurlari_getir()
    print("Güncel Döviz Kurları (TL Karşılığı):")
    print(f"1 Dolar = {kurlar['USD']} TL")
    print(f"1 Euro = {kurlar['EUR']} TL")