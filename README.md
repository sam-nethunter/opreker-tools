SAM KALI NETHUNTER

Android Toolkit & UBL Redmi untuk Termux

SAM KALI NETHUNTER adalah kumpulan tools berbasis Python dan Bash yang dirancang untuk membantu proses oprek Android melalui aplikasi Termux.

FITUR UTAMA

1. UBL REDMI

- Cek koneksi Fastboot
- Mengambil Device Token
- Mengambil Product Device
- Alur pengolahan Unlock Token (eksperimental)
- Membuat file "token.bin"
- Verifikasi perangkat
- Stage "token.bin"
- Perintah Unlock Bootloader

2. ANDROID TOOLS

- Informasi perangkat
- ADB Tools
- Fastboot Tools
- Pemeriksaan koneksi USB
- Diagnostik perangkat
- ADB Sideload
- Flash Image
- Temporary Boot Image
- Reboot System, Recovery, dan Bootloader

INSTALASI

1. Update Termux

pkg update && pkg upgrade -y

2. Install Package

pkg install python android-tools figlet bash -y

3. Berikan Izin Penyimpanan

termux-setup-storage

Tekan Izinkan jika muncul permintaan akses penyimpanan.

4. Masuk ke Folder Tool

Pastikan file "sam.py" dan "get_token.sh" berada dalam folder yang sama.

Contoh jika berada di Home Termux:

cd ~

5. Berikan Izin Eksekusi

chmod +x sam.py
chmod +x get_token.sh

6. Jalankan Tool

python sam.py

PERSYARATAN

- Android dengan aplikasi Termux
- Python 3
- ADB dan Fastboot
- Kabel USB OTG yang kompatibel
- Perangkat Android yang mendukung operasi terkait

CATATAN PENTING

- Proyek ini masih dalam tahap pengembangan.
- Perintah Fastboot membutuhkan perangkat yang terhubung dalam mode Fastboot.
- Gunakan file image yang sesuai dengan model dan firmware perangkat.
- Proses Unlock Bootloader dapat menghapus seluruh data.
- "get_token.sh" saat ini masih berupa placeholder dan belum mengambil Unlock Token Xiaomi secara otomatis.

DISCLAIMER

Gunakan tool ini dengan risiko sendiri. Pengembang tidak bertanggung jawab atas kehilangan data, kerusakan perangkat, atau masalah akibat penggunaan yang tidak tepat.

DEVELOPER

SAM KALI NETHUNTER
