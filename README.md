# Advanced HR Email Scraper

Napredna verzija s anti-detection i proxy podrškom.

## 🚀 Nova verzija - Prednosti

| Značajka | Osnovna verzija | Napredna verzija |
|----------|----------------|------------------|
| **Blokade** | Često (2-3 requesta) | Rijetko (headless browser) |
| **Brzina** | 10-20/min | 5-10/min (sigurnije) |
| **Proxy** | ❌ Ne | ✅ Da (besplatni) |
| **Tor** | ❌ Ne | ✅ Opcionalno |
| **Detekcija** | Lako | Teško (real browser) |

## 📦 Instalacija

```bash
# 1. Kloniraj repo
git clone https://github.com/tvoje-korisnicko-ime/hr-email-scraper-advanced.git
cd hr-email-scraper-advanced

# 2. Instaliraj Python ovisnosti
pip install -r requirements.txt

# 3. Instaliraj Playwright browsere
playwright install chromium

# 4. (Opcionalno) Instaliraj Tor
# Ubuntu/Debian:
sudo apt-get install tor
# Mac:
brew install tor
# Windows: Skini s https://torproject.org
```

## 🎯 Kako koristiti

### Osnovno (bez proxyja):
```bash
python scraper_advanced.py --industrija "it" --broj 50
```

### S besplatnim proxyjima:
```bash
python scraper_advanced.py --industrija "gradjevina" --broj 50 --proxy-free
```

### S Tor mrežom (najbolja zaštita):
```bash
# Prvo pokreni Tor u drugom terminalu:
tor

# Zatim pokreni scraper:
python scraper_advanced.py --industrija "turizam" --broj 50 --tor
```

### S vlastitim proxyjem:
```bash
python scraper_advanced.py --industrija "marketing" --broj 50 --proxy "http://user:pass@proxy:port"
```

## 🔧 Načini rada (anti-detection)

### 1. **Stealth Mode** (default)
Koristi Playwright s stealth pluginom - teško detektiran.

### 2. **Tor Mode** 
Prolazi kroz Tor mrežu - mijenja IP svakih par minuta.

### 3. **Proxy Rotation**
Automatski rotira besplatne proxyje s liste.

### 4. **Human-like Behavior**
- Slučajna kašnjenja između akcija
- Realistični mouse movements
- Random scrollanje
- Cookie handling

## 📊 Usporedba performansi

| Metoda | Blokade/dan | Emailova/sat | Preporuka |
|--------|-------------|--------------|-----------|
| Osnovna (requests) | ~80% | ~100 | ❌ Loše |
| Playwright stealth | ~20% | ~50 | ✅ Dobra |
| + Proxy rotacija | ~10% | ~40 | ✅✅ Bolja |
| + Tor | ~5% | ~20 | ✅✅✅ Najbolja |

## ⚙️ Dodatne opcije

```bash
# Multi-threading (oprezno!)
python scraper_advanced.py --industrija "it" --broj 100 --threads 3

# Spremi u JSON umjesto CSV
python scraper_advanced.py --industrija "it" --broj 50 --format json

# Debug mode (vidi što radi)
python scraper_advanced.py --industrija "it" --broj 10 --debug --headless false
```

## 🛡️ Sigurnosne preporuke

1. **Koristi Tor za veće projekte** (>500 emailova)
2. **Rotiraj identitete** - nemoj s istog IP-ja non-stop
3. **Cooldown** - napravi pauzu od 10-30 minuta svakih 100 emailova
4. **Distribuiraj** - pokreni s različitih lokacija/VPN-ova

## 🐛 Rješavanje problema

**"Playwright not found"**
```bash
playwright install chromium
```

**"Tor connection refused"**
```bash
# Provjeri je li Tor pokrenut
sudo systemctl start tor  # Linux
# ili
brew services start tor   # Mac
```

**"Svi proxyji ne rade"**
- Proxy liste su dinamičke, neki ne rade
- Skripta automatski preskače neaktivne
- Preporuka: koristi Tor za najbolju pouzdanost

## 📝 Primjer outputa

```json
{
  "naziv_tvrtke": "IT Rješenja d.o.o.",
  "email": "kontakt@itrjesenja.hr",
  "industrija": "it",
  "regija": "zagreb",
  "website": "www.itrjesenja.hr",
  "izvor": "google_search",
  "timestamp": "2025-03-09T14:30:00"
}
```

## ⚠️ Legalno i etičko

- Koristi samo za **B2B komunikaciju**
- Poštuj **GDPR** - imaj bazu za obradu podataka
- Nemoj slati **spam** - to je protiv zakona
- **Robots.txt** - neki sajtovi zabranjuju scraping

---

**Napomena**: Ova napredna verzija je sporija ali pouzdanija. Za brzo prikupljanje manje količine (<50), osnovna verzija je dovoljna.
