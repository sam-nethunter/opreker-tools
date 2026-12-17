#!/usr/bin/env python3
# ==========================================================
#                  SAM KALI NETHUNTER
#              ANDROID TOOLKIT & UBL REDMI
# ==========================================================

import os
import re
import sys
import json
import time
import shutil
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent
STATE_FILE = BASE / "sam_state.json"
TOKEN_FILE = BASE / "token.bin"
GET_TOKEN = BASE / "get_token.sh"
DOWNLOAD_DIR = Path("/storage/emulated/0/Download")

# ---------- WARNA TERMINAL ----------
RESET = "\033[0m"
BOLD = "\033[1m"


def rgb(text, r, g, b, bold=False):
    prefix = BOLD if bold else ""
    return f"{prefix}\033[38;2;{r};{g};{b}m{text}{RESET}"


def rainbow(text):
    colors = [
        (255, 60, 60), (255, 150, 40), (255, 230, 50),
        (80, 220, 100), (60, 190, 255), (120, 100, 255),
        (230, 90, 220)
    ]
    out = []
    for i, char in enumerate(str(text)):
        if char == "\n":
            out.append(char)
        else:
            out.append(rgb(char, *colors[i % len(colors)], bold=True))
    return "".join(out)


def line(char="═", width=58):
    print(rainbow(char * width))


def pause():
    input(rgb("\nTekan ENTER untuk kembali...", 100, 220, 255))


def clear():
    os.system("clear")


def banner():
    clear()
    if shutil.which("figlet"):
        try:
            result = subprocess.run(
                ["figlet", "-f", "standard", "SAM KALI NETHUNTER"],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                print(rainbow(result.stdout.rstrip()))
            else:
                print(rainbow("SAM KALI NETHUNTER"))
        except Exception:
            print(rainbow("SAM KALI NETHUNTER"))
    else:
        print(rainbow("SAM KALI NETHUNTER"))
        print(rgb("Install figlet: pkg install figlet", 255, 200, 80))

    line()
    print(rainbow("          ANDROID TOOLKIT & UBL REDMI"))
    line()


def panel(title):
    print()
    line("─")
    print(rainbow(f"  {title}"))
    line("─")


def load_state():
    if STATE_FILE.exists():
        try:
            data = json.loads(STATE_FILE.read_text())
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {}


def save_state(data):
    try:
        STATE_FILE.write_text(json.dumps(data, indent=2))
    except Exception as exc:
        print(rgb(f"Gagal menyimpan state: {exc}", 255, 80, 80))


def command_exists(name):
    return shutil.which(name) is not None


def run_command(args, timeout=120, show=True):
    try:
        result = subprocess.run(
            args,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=timeout
        )
        output = result.stdout or ""

        if show and output.strip():
            print(output.rstrip())

        if result.returncode != 0:
            print(rgb(
                f"Perintah gagal (exit code {result.returncode}).",
                255, 90, 90
            ))

        return result.returncode, output

    except subprocess.TimeoutExpired:
        print(rgb("Perintah melewati batas waktu (timeout).", 255, 90, 90))
        return 124, ""

    except FileNotFoundError:
        print(rgb(f"Perintah tidak ditemukan: {args[0]}", 255, 90, 90))
        return 127, ""

    except Exception as exc:
        print(rgb(f"Kesalahan: {exc}", 255, 90, 90))
        return 1, ""


def confirm(message):
    answer = input(
        rgb(f"{message} [y/N]: ", 255, 210, 80)
    ).strip().lower()

    return answer in ("y", "yes")


def require_tool(name):
    if not command_exists(name):
        print(rgb(
            f"{name} belum terpasang atau tidak ditemukan di PATH.",
            255, 90, 90
        ))
        return False
    return True


def safe_filename(name, suffix):
    name = name.strip()

    if not name or name in (".", ".."):
        return None

    if Path(name).name != name or "/" in name or "\\" in name:
        return None

    if not name.lower().endswith(suffix):
        return None

    return name


# ==========================================================
#                       UBL REDMI
# ==========================================================

def ubl_check_fastboot():
    panel("CEK FASTBOOT")

    if not require_tool("fastboot"):
        return

    run_command(["fastboot", "devices"])
    pause()


def ubl_getvar_token():
    panel("GETVAR TOKEN")

    if not require_tool("fastboot"):
        pause()
        return

    code, output = run_command(
        ["fastboot", "getvar", "token"]
    )

    match = re.search(r"token:\s*(\S+)", output, re.I)

    if match:
        token = match.group(1)

        state = load_state()
        state["device_token"] = token
        save_state(state)

        print(rgb(
            f"\nToken tersimpan: {token}",
            80, 230, 130
        ))
    else:
        print(rgb(
            "\nToken tidak terbaca. Periksa output fastboot di atas.",
            255, 180, 60
        ))

    pause()


def ubl_getvar_product():
    panel("GETVAR PRODUCT")

    if not require_tool("fastboot"):
        pause()
        return

    code, output = run_command(
        ["fastboot", "getvar", "product"]
    )

    match = re.search(r"product:\s*(\S+)", output, re.I)

    if match:
        product = match.group(1)

        state = load_state()
        state["product"] = product
        save_state(state)

        print(rgb(
            f"\nProduct tersimpan: {product}",
            80, 230, 130
        ))
    else:
        print(rgb("\nProduct tidak terbaca.", 255, 180, 60))

    pause()


def ubl_get_unlock_token():
    panel("GET UNLOCK TOKEN")

    state = load_state()

    if not state.get("device_token"):
        print(rgb(
            "Jalankan Getvar Token terlebih dahulu.",
            255, 180, 60
        ))
        pause()
        return

    if not state.get("product"):
        print(rgb(
            "Jalankan Getvar Product terlebih dahulu.",
            255, 180, 60
        ))
        pause()
        return

    print("Pilih region:")

    regions = ["india", "global", "china", "russia", "europe"]

    for i, region in enumerate(regions, 1):
        print(rainbow(f"[{i}] {region.upper()}"))

    choice = input("\nRegion: ").strip()

    if not choice.isdigit() or not 1 <= int(choice) <= len(regions):
        print(rgb("Pilihan tidak valid.", 255, 90, 90))
        pause()
        return

    region = regions[int(choice) - 1]

    data = input(
        "Masukkan DATA/token dari proses akun Xiaomi terpisah: "
    ).strip()

    if not data:
        print(rgb("DATA tidak boleh kosong.", 255, 90, 90))
        pause()
        return

    if not GET_TOKEN.is_file():
        print(rgb(
            f"File tidak ditemukan: {GET_TOKEN}",
            255, 90, 90
        ))
        print("Letakkan get_token.sh satu folder dengan sam.py.")
        pause()
        return

    if not command_exists("bash"):
        print(rgb("bash tidak ditemukan.", 255, 90, 90))
        pause()
        return

    state["region"] = region
    state["unlock_data"] = data
    save_state(state)

    print(rgb("\nMenjalankan get_token.sh...", 80, 220, 255))

    run_command([
        "bash",
        str(GET_TOKEN),
        f"--region={region}",
        f"--product={state['product']}",
        f"--token={state['device_token']}",
        data
    ], timeout=300)

    pause()


def ubl_generate_token_bin():
    panel("GENERATE token.bin")

    token_hex = input(
        "Masukkan UNLOCK_TOKEN hexadecimal: "
    ).strip()

    token_hex = re.sub(r"\s+", "", token_hex)

    if token_hex.lower().startswith("0x"):
        token_hex = token_hex[2:]

    if (
        not token_hex
        or len(token_hex) % 2
        or not re.fullmatch(r"[0-9a-fA-F]+", token_hex)
    ):
        print(rgb(
            "Token hex tidak valid. Pastikan jumlah digit genap.",
            255, 90, 90
        ))
        pause()
        return

    try:
        TOKEN_FILE.write_bytes(bytes.fromhex(token_hex))

        print(rgb(
            f"Berhasil membuat: {TOKEN_FILE}",
            80, 230, 130
        ))

        print(f"Ukuran: {TOKEN_FILE.stat().st_size} byte")

    except Exception as exc:
        print(rgb(
            f"Gagal membuat token.bin: {exc}",
            255, 90, 90
        ))

    pause()


def ubl_verify_device():
    panel("VERIFY DEVICE")

    if not require_tool("fastboot"):
        pause()
        return

    run_command(["fastboot", "devices"])
    run_command(["fastboot", "getvar", "product"])
    run_command(["fastboot", "getvar", "unlocked"])

    pause()


def ubl_stage_token():
    panel("STAGE token.bin")

    if not require_tool("fastboot"):
        pause()
        return

    if not TOKEN_FILE.is_file() or TOKEN_FILE.stat().st_size == 0:
        print(rgb(
            "token.bin tidak ada atau kosong. Buat token.bin terlebih dahulu.",
            255, 90, 90
        ))
        pause()
        return

    print(f"File: {TOKEN_FILE}")
    print(f"Ukuran: {TOKEN_FILE.stat().st_size} byte")

    print(rgb(
        "Pastikan perangkat dan metode ini memang mendukung fastboot stage.",
        255, 200, 70
    ))

    if not confirm("Lanjutkan fastboot stage token.bin?"):
        return

    code, _ = run_command(
        ["fastboot", "stage", str(TOKEN_FILE)],
        timeout=180
    )

    if code == 0:
        print(rgb(
            "Stage selesai. Periksa respons perangkat sebelum melanjutkan.",
            80, 230, 130
        ))

        if confirm("Jalankan perintah unlock bootloader sekarang?"):
            ubl_unlock_bootloader()

    pause()


def ubl_unlock_bootloader():
    panel("UNLOCK BOOTLOADER")

    print(rgb(
        "PERINGATAN: Unlock bootloader dapat menghapus seluruh data perangkat.",
        255, 80, 80, True
    ))

    print("Pastikan token/metode sesuai model dan perangkat milik Anda.")

    if not require_tool("fastboot"):
        pause()
        return

    if not confirm(
        "Saya paham risiko kehilangan data dan ingin menjalankan fastboot oem unlock?"
    ):
        return

    run_command(
        ["fastboot", "oem", "unlock"],
        timeout=180
    )

    pause()


def ubl_menu():
    while True:
        panel("UBL REDMI")

        items = [
            "Cek Fastboot",
            "Getvar Token",
            "Getvar Product",
            "Get Unlock Token",
            "Generate token.bin",
            "Verify Device",
            "Stage token.bin",
            "Unlock Bootloader"
        ]

        for i, item in enumerate(items, 1):
            print(rainbow(f"[{i}] {item}"))

        print(rainbow("[0] Back"))

        choice = input("\nPilih: ").strip()

        actions = {
            "1": ubl_check_fastboot,
            "2": ubl_getvar_token,
            "3": ubl_getvar_product,
            "4": ubl_get_unlock_token,
            "5": ubl_generate_token_bin,
            "6": ubl_verify_device,
            "7": ubl_stage_token,
            "8": ubl_unlock_bootloader,
        }

        if choice == "0":
            break

        action = actions.get(choice)

        if action:
            action()
        else:
            print(rgb("Pilihan tidak valid.", 255, 90, 90))


# ==========================================================
#                    ANDROID INFORMATION
# ==========================================================

def android_info():
    panel("DEVICE INFORMATION")

    if not require_tool("adb"):
        pause()
        return

    commands = [
        ("Model", ["adb", "shell", "getprop", "ro.product.model"]),
        ("Brand", ["adb", "shell", "getprop", "ro.product.brand"]),
        ("Device", ["adb", "shell", "getprop", "ro.product.device"]),
        ("Android", ["adb", "shell", "getprop", "ro.build.version.release"]),
        ("SDK", ["adb", "shell", "getprop", "ro.build.version.sdk"]),
        ("Build", ["adb", "shell", "getprop", "ro.build.display.id"]),
    ]

    for label, cmd in commands:
        code, output = run_command(cmd, show=False)

        print(
            f"{rainbow(label + ':')} "
            f"{output.strip() if code == 0 else 'Tidak tersedia'}"
        )

    pause()


# ==========================================================
#                         ADB TOOLS
# ==========================================================

def adb_devices():
    panel("ADB DEVICES")

    if require_tool("adb"):
        run_command(["adb", "devices", "-l"])

    pause()


def adb_reboot(target=None):
    if not require_tool("adb"):
        pause()
        return

    cmd = ["adb", "reboot"]

    if target:
        cmd.append(target)

    run_command(cmd, timeout=60)

    pause()


def adb_sideload():
    panel("ADB SIDELOAD")

    if not require_tool("adb"):
        pause()
        return

    print(
        "Perangkat harus sudah berada di Recovery > Apply Update > Apply from ADB."
    )

    if not DOWNLOAD_DIR.is_dir():
        print(rgb(
            f"Folder tidak ditemukan: {DOWNLOAD_DIR}",
            255, 90, 90
        ))
        pause()
        return

    filename = input(
        "Nama file ZIP di folder Download (contoh: update.zip): "
    )

    filename = safe_filename(filename, ".zip")

    if not filename:
        print(rgb(
            "Nama file tidak valid. Masukkan nama file .zip saja, tanpa path.",
            255, 90, 90
        ))
        pause()
        return

    zip_path = DOWNLOAD_DIR / filename

    if not zip_path.is_file():
        print(rgb("File ZIP tidak ditemukan.", 255, 90, 90))
        pause()
        return

    size = zip_path.stat().st_size

    if size <= 0:
        print(rgb("File ZIP kosong.", 255, 90, 90))
        pause()
        return

    print(f"File : {zip_path}")
    print(f"Size : {size / (1024 * 1024):.2f} MB")

    print(rgb(
        "Pastikan ZIP cocok dengan perangkat dan recovery yang digunakan.",
        255, 190, 70
    ))

    if not confirm("Mulai ADB sideload?"):
        return

    run_command(
        ["adb", "sideload", str(zip_path)],
        timeout=1800
    )

    pause()


def adb_tools():
    while True:
        panel("ADB TOOLS")

        print(rainbow("[1] ADB Devices"))
        print(rainbow("[2] Reboot Device"))
        print(rainbow("[3] Reboot Recovery"))
        print(rainbow("[4] Reboot Bootloader"))
        print(rainbow("[5] ADB Sideload"))
        print(rainbow("[0] Back"))

        choice = input("\nPilih: ").strip()

        if choice == "0":
            break

        elif choice == "1":
            adb_devices()

        elif choice == "2":
            adb_reboot()

        elif choice == "3":
            adb_reboot("recovery")

        elif choice == "4":
            adb_reboot("bootloader")

        elif choice == "5":
            adb_sideload()

        else:
            print(rgb("Pilihan tidak valid.", 255, 90, 90))


# ==========================================================
#                       FASTBOOT TOOLS
# ==========================================================

PARTITIONS = {
    "3": "boot",
    "4": "recovery",
    "5": "vendor_boot",
    "6": "init_boot",
    "7": "dtbo",
    "8": "vbmeta",
    "9": "system",
    "10": "vendor",
    "11": "super",
}


def fastboot_devices():
    panel("FASTBOOT DEVICES")

    if require_tool("fastboot"):
        run_command(["fastboot", "devices", "-l"])

    pause()


def fastboot_getvar_all():
    panel("FASTBOOT GETVAR ALL")

    if require_tool("fastboot"):
        run_command(
            ["fastboot", "getvar", "all"],
            timeout=120
        )

    pause()


def select_img():
    if not DOWNLOAD_DIR.is_dir():
        print(rgb(
            f"Folder tidak ditemukan: {DOWNLOAD_DIR}",
            255, 90, 90
        ))
        return None

    filename = input(
        "Nama file IMG di folder Download (contoh: boot.img): "
    )

    filename = safe_filename(filename, ".img")

    if not filename:
        print(rgb(
            "Nama file tidak valid. Masukkan nama file .img saja, tanpa path.",
            255, 90, 90
        ))
        return None

    path = DOWNLOAD_DIR / filename

    if not path.is_file():
        print(rgb("File IMG tidak ditemukan.", 255, 90, 90))
        return None

    size = path.stat().st_size

    if size <= 0:
        print(rgb("File IMG kosong.", 255, 90, 90))
        return None

    print(f"File   : {path}")
    print(f"Ukuran : {size / (1024 * 1024):.2f} MB")

    return path


def fastboot_flash(partition):
    panel(f"FLASH {partition.upper()}.IMG")

    if not require_tool("fastboot"):
        pause()
        return

    image_path = select_img()

    if image_path is None:
        pause()
        return

    print(rgb(
        "PERINGATAN: Image harus benar-benar cocok dengan model, slot, dan firmware perangkat.",
        255, 80, 80
    ))

    print(f"Target partisi: {partition}")

    if not confirm(
        f"Flash {image_path.name} ke partisi {partition}?"
    ):
        return

    run_command(
        ["fastboot", "flash", partition, str(image_path)],
        timeout=900
    )

    pause()


def fastboot_boot_temp():
    panel("BOOT IMAGE TEMPORARY")

    if not require_tool("fastboot"):
        pause()
        return

    image_path = select_img()

    if image_path is None:
        pause()
        return

    print(rgb(
        "Perintah ini mencoba boot image sementara tanpa mem-flash partisi.",
        255, 190, 70
    ))

    if not confirm(
        f"Jalankan fastboot boot untuk {image_path.name}?"
    ):
        return

    run_command(
        ["fastboot", "boot", str(image_path)],
        timeout=300
    )

    pause()


def fastboot_reboot(action):
    if not require_tool("fastboot"):
        pause()
        return

    if action:
        cmd = ["fastboot", "reboot", action]
    else:
        cmd = ["fastboot", "reboot"]

    run_command(cmd, timeout=90)

    pause()


def fastboot_tools():
    while True:
        panel("FASTBOOT TOOLS")

        menu = [
            ("1", "Fastboot Devices"),
            ("2", "Getvar All"),
            ("3", "Flash boot.img"),
            ("4", "Flash recovery.img"),
            ("5", "Flash vendor_boot.img"),
            ("6", "Flash init_boot.img"),
            ("7", "Flash dtbo.img"),
            ("8", "Flash vbmeta.img"),
            ("9", "Flash system.img"),
            ("10", "Flash vendor.img"),
            ("11", "Flash super.img"),
            ("12", "Boot Image (Temporary)"),
            ("13", "Reboot System"),
            ("14", "Reboot Recovery"),
            ("15", "Reboot Bootloader"),
            ("0", "Back"),
        ]

        for key, label in menu:
            print(rainbow(f"[{key}] {label}"))

        choice = input("\nPilih: ").strip()

        if choice == "0":
            break

        elif choice == "1":
            fastboot_devices()

        elif choice == "2":
            fastboot_getvar_all()

        elif choice in PARTITIONS:
            fastboot_flash(PARTITIONS[choice])

        elif choice == "12":
            fastboot_boot_temp()

        elif choice == "13":
            fastboot_reboot(None)

        elif choice == "14":
            fastboot_reboot("recovery")

        elif choice == "15":
            fastboot_reboot("bootloader")

        else:
            print(rgb("Pilihan tidak valid.", 255, 90, 90))


# ==========================================================
#                   USB & DEVICE DIAGNOSTICS
# ==========================================================

def usb_connection():
    panel("USB CONNECTION")

    if require_tool("adb"):
        print(rainbow("\n--- ADB DEVICES ---"))
        run_command(["adb", "devices", "-l"])

    if require_tool("fastboot"):
        print(rainbow("\n--- FASTBOOT DEVICES ---"))
        run_command(["fastboot", "devices", "-l"])

    pause()


def device_diagnostics():
    panel("DEVICE DIAGNOSTICS")

    if not require_tool("adb"):
        pause()
        return

    print(rainbow("\n--- BATTERY ---"))
    run_command(["adb", "shell", "dumpsys", "battery"])

    print(rainbow("\n--- STORAGE /DATA ---"))
    run_command(["adb", "shell", "df", "-h", "/data"])

    print(rainbow("\n--- BASIC DEVICE PROPERTIES ---"))

    for prop in [
        "ro.product.model",
        "ro.product.device",
        "ro.build.version.release",
        "ro.build.version.sdk",
        "ro.hardware",
        "ro.boot.slot_suffix",
    ]:
        code, output = run_command(
            ["adb", "shell", "getprop", prop],
            show=False
        )

        print(
            f"{prop}: "
            f"{output.strip() if code == 0 else 'Tidak tersedia'}"
        )

    pause()


# ==========================================================
#                       ANDROID TOOLS
# ==========================================================

def android_tools():
    while True:
        panel("ANDROID TOOLS")

        print(rainbow("[1] Device Information"))
        print(rainbow("[2] ADB Tools"))
        print(rainbow("[3] Fastboot Tools"))
        print(rainbow("[4] USB Connection"))
        print(rainbow("[5] Device Diagnostics"))
        print(rainbow("[0] Back"))

        choice = input("\nPilih: ").strip()

        if choice == "0":
            break

        elif choice == "1":
            android_info()

        elif choice == "2":
            adb_tools()

        elif choice == "3":
            fastboot_tools()

        elif choice == "4":
            usb_connection()

        elif choice == "5":
            device_diagnostics()

        else:
            print(rgb("Pilihan tidak valid.", 255, 90, 90))


# ==========================================================
#                         MAIN MENU
# ==========================================================

def main():
    while True:
        banner()

        print(rainbow("[1] UBL REDMI"))
        print(rainbow("[2] ANDROID TOOLS"))
        print(rainbow("[0] EXIT"))

        line()

        choice = input(
            rgb("\nPilih menu: ", 100, 220, 255)
        ).strip()

        if choice == "1":
            ubl_menu()

        elif choice == "2":
            android_tools()

        elif choice == "0":
            print(rainbow("\nSAM KALI NETHUNTER - EXIT"))
            break

        else:
            print(rgb("Pilihan tidak valid.", 255, 90, 90))
            time.sleep(1)


if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        print(rgb(
            "\nDihentikan oleh pengguna.",
            255, 180, 60
        ))
        sys.exit(0)
