import os
import shutil


def safe_merge_and_move(source_dir, dest_dir):
    if not os.path.exists(source_dir):
        print(f"Error: Folder sumber '{source_dir}' tidak ditemukan.")
        return

    print("TAHAP 1: Memindahkan file baru...")
    # os.walk akan masuk ke setiap folder dan subfolder secara mendalam
    for src_root, dirs, files in os.walk(source_dir):
        # Mendapatkan jalur relatif (misal: "04 Report & Analysis/Bulan Ini")
        relative_path = os.path.relpath(src_root, source_dir)
        dest_root = os.path.join(dest_dir, relative_path)

        # Jika folder dengan nama yang sama belum ada di KIRI, buat foldernya
        if not os.path.exists(dest_root):
            os.makedirs(dest_root)

        # Cek setiap file di dalam folder KANAN saat ini
        for file_name in files:
            if file_name == '.DS_Store':
                continue  # Abaikan file sistem Mac

            src_file = os.path.join(src_root, file_name)
            dest_file = os.path.join(dest_root, file_name)

            # Pindahkan file HANYA jika file tersebut BELUM ADA di KIRI
            if not os.path.exists(dest_file):
                try:
                    shutil.move(src_file, dest_file)
                    # Menampilkan path relatif agar Anda tahu file dari folder mana yang pindah
                    print(f"✅ Dipindah: {os.path.join(relative_path, file_name)}")
                except Exception as e:
                    print(f"❌ Gagal memindah {file_name}: {e}")
            else:
                # Jika file sudah ada, biarkan saja (jangan ditimpa)
                print(f"⏭️ Dilewati (Sudah ada): {os.path.join(relative_path, file_name)}")

    print("\nTAHAP 2: Membersihkan folder yang sudah kosong di sebelah KANAN...")
    # Berjalan dari subfolder terdalam ke luar (topdown=False)
    for src_root, dirs, files in os.walk(source_dir, topdown=False):
        for dir_name in dirs:
            dir_path = os.path.join(src_root, dir_name)

            # Cek apakah folder tersebut kosong (atau cuma sisa .DS_Store)
            isi_folder = os.listdir(dir_path)
            if not isi_folder or isi_folder == ['.DS_Store']:
                try:
                    shutil.rmtree(dir_path)  # Hapus folder kosong
                    print(f"🗑️ Dihapus (kosong): {dir_name}")
                except Exception as e:
                    pass


if __name__ == "__main__":
    home_dir = os.path.expanduser("~")

    # Path Sumber (Kanan di layar Anda: Takeout/Drive)
    sumber = os.path.join(home_dir, "Downloads", "Takeout", "Drive")

    # Path Tujuan (Kiri di layar Anda: 02 Kantor/04 TREEO)
    tujuan = os.path.join(home_dir, "Documents", "02 Kantor", "04 TREEO")

    print(f"Memulai proses sinkronisasi dan pemindahan...\nDari Kanan: {sumber}\nKe Kiri: {tujuan}\n" + "=" * 50)

    safe_merge_and_move(sumber, tujuan)

    print("=" * 50 + "\n🎉 Selesai! Semua file baru sudah digabungkan ke kiri.")