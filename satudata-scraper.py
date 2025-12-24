import requests
import json
import urllib3
from urllib.parse import urlparse, parse_qs

# Bypass SSL Warning di Python
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- KONFIGURASI ---
API_URL = "https://balisatudata.baliprov.go.id/api/v1/report-cctv"
OUTPUT_FILE = "bali_cctv_ULTIMATE.m3u" # Nama file BARU agar tidak tertukar

# Header Browser
FAKE_USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
HEADERS = {
    "User-Agent": FAKE_USER_AGENT,
    "Referer": "https://balisatudata.baliprov.go.id/",
    "Origin": "https://balisatudata.baliprov.go.id"
}

def convert_url(url):
    """
    Mengubah URL Player HTML menjadi URL Stream yang VALID.
    Target: https://transcode.baliprov.dev/cctv/{id}/index.m3u8
    """
    if "cctv-player.html" in url:
        try:
            parsed = urlparse(url)
            # Pakai domain transcode.baliprov.dev 
            # (kadang JSON kasih .go.id, tapi stream aslinya ada di .dev)
            domain = "transcode.baliprov.dev" 
            
            params = parse_qs(parsed.query)
            cctv_id = params.get('id', [None])[0]
            
            if cctv_id:
                # POLA FIX SESUAI TEMUAN ANDA DI BROWSER
                return f"https://{domain}/cctv/{cctv_id}/index.m3u8"
        except:
            return url
    return url

def main():
    print(f"🚀 Memulai Script V7 (Ultimate Fix)...")
    
    try:
        response = requests.get(API_URL, headers=HEADERS, verify=False, timeout=30)
        response.raise_for_status()
        raw_data = response.json().get('data', {})

        # Header M3U
        content = "#EXTM3U\n"
        
        count = 0
        for key, info in raw_data.items():
            if isinstance(info, dict):
                name = info.get('ch_name') or f"CCTV {key}"
                raw_url = info.get('streaming_url')
                
                if raw_url:
                    # 1. Konversi URL
                    final_url = convert_url(raw_url)
                    
                    # 2. Tulis Entry Playlist
                    content += f'#EXTINF:-1 group-title="Bali CCTV",{name}\n'
                    
                    # 3. SUNTIKAN OPSI VLC (Anti-Gagal)
                    # - User Agent: Agar dikira browser
                    content += f'#EXTVLCOPT:http-user-agent={FAKE_USER_AGENT}\n'
                    # - SSL Verify=0: Abaikan error sertifikat HTTPS (PENTING!)
                    content += f'#EXTVLCOPT:http-ssl-verify=0\n'
                    # - Network Caching: Mengurangi buffering
                    content += f'#EXTVLCOPT:network-caching=1000\n'
                    
                    # Khusus server transcode, kita tambah referer
                    if "transcode" in final_url:
                        content += f'#EXTVLCOPT:http-referrer=https://transcode.baliprov.dev/\n'
                    
                    content += f'{final_url}\n'
                    count += 1

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            f.write(content)
            
        print(f"\n✅ BERHASIL! {count} CCTV disimpan.")
        print(f"📂 NAMA FILE BARU: {OUTPUT_FILE}")
        print("👉 Pastikan Anda membuka file YANG INI di VLC (Bukan yang lama).")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()