import requests
import json
import urllib3
import time

# Bypass SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- KONFIGURASI ---
BASE_API_URL = "https://atcs.denpasarkota.go.id/api/v3/pv/ldevice"
OUTPUT_FILE = "atcs_denpasar_final.m3u"

# --- AUTHENTICATION ---
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://atcs.denpasarkota.go.id/dashboard",
    "Origin": "https://atcs.denpasarkota.go.id",
    "Accept": "application/json",
    "X-Client-Id": "a194e6ae-d4dd-4b62-a0ac-388922f09303",
    "X-Client-Secret": "f430fde38a031fb657a2a7d6f84644a9aed767a4c22314d4b7c565648acc2396"
}

def main():
    print("🚀 Memulai scraping ATCS Denpasar (Fix 404 - Auto Append .m3u8)...")
    
    page = 1
    has_more_pages = True
    total_saved = 0

    # File Header M3U
    m3u_content = "#EXTM3U\n"
    m3u_content += "#EXTINF:-1 logo=\"https://atcs.denpasarkota.go.id/assets/img/logo.png\", INFO - ATCS Denpasar\n"
    m3u_content += "https://atcs.denpasarkota.go.id/assets/img/logo.png\n"

    while has_more_pages:
        params = {
            "page": page,
            "paginate": 100,
            "search": ""
        }
        
        try:
            print(f"🔄 Request Halaman {page}...", end=" ")
            resp = requests.get(BASE_API_URL, params=params, headers=HEADERS, verify=False, timeout=30)
            
            if resp.status_code == 401:
                print("\n❌ Gagal (401 Unauthorized). Cek Client-Secret.")
                break
            elif resp.status_code != 200:
                print(f"❌ Gagal! Status: {resp.status_code}")
                break
            
            data_json = resp.json()
            locations = data_json.get('data', [])
            
            if not locations:
                print("⚠️ Data kosong. Selesai.")
                has_more_pages = False
                break
                
            count_new = len(locations)
            print(f"✅ Oke! Dapat {count_new} lokasi.")
            
            # --- LOGIKA BARU (NESTED LOOP + URL FIX) ---
            for loc in locations:
                devices = loc.get('tb_device_lokasi', [])
                
                for dev in devices:
                    name = dev.get('nama_alias') or dev.get('nama') or loc.get('nama_lokasi') or f"CCTV-{loc.get('id_lokasi')}"
                    
                    # Ambil URL HLS Publik
                    url = dev.get('url_proxy_hls')
                    
                    if url and 'http' in url:
                        # 1. Bersihkan spasi
                        url = url.strip()
                        
                        # 2. [FIX UTAMA] Tambahkan index.m3u8 jika url berakhir dengan "/"
                        if url.endswith('/'):
                            url += "index.m3u8"
                        
                        # Tambahan: Jika tidak berakhir dengan / dan tidak ada .m3u8, kita asumsikan perlu /index.m3u8
                        elif not url.endswith('.m3u8'):
                            url += "/index.m3u8"
                        
                        m3u_content += f'#EXTINF:-1 group-title="ATCS Denpasar",{name}\n'
                        m3u_content += f'{url}\n'
                        total_saved += 1

            # Cek Paginasi
            last_page = data_json.get('last_page', 1)
            if page >= last_page:
                has_more_pages = False
            else:
                page += 1
                time.sleep(0.5)
                
        except Exception as e:
            print(f"\n❌ Error Koneksi: {e}")
            break

    # Simpan File Akhir
    if total_saved > 0:
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            f.write(m3u_content)
        print(f"\n🎉 SUKSES FINAL! {total_saved} CCTV tersimpan di '{OUTPUT_FILE}'")
        print("👉 URL sudah diperbaiki (ditambah /index.m3u8). Silakan coba di VLC.")
    else:
        print("\n❌ Masih belum ada data.")

if __name__ == "__main__":
    main()