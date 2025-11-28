import psycopg2
import os
from datetime import date
from tabulate import tabulate

def clear():
    os.system("cls")

def welcome():
    clear()
    print('''
:::    ::: :::::::::      :::     ::::    :::  ::::::::  :::        ::::::::::: ::::    ::: :::    ::: 
:+:    :+: :+:    :+:   :+: :+:   :+:+:   :+: :+:    :+: :+:            :+:     :+:+:   :+: :+:   :+:  
+:+    +:+ +:+    +:+  +:+   +:+  :+:+:+  +:+ +:+        +:+            +:+     :+:+:+  +:+ +:+  +:+   
+#+    +:+ +#+    +:+ +#++:++#++: +#+ +:+ +#+ :#:        +#+            +#+     +#+ +:+ +#+ +#++:++    
+#+    +#+ +#+    +#+ +#+     +#+ +#+  +#+#+# +#+   +#+# +#+            +#+     +#+  +#+#+# +#+  +#+   
#+#    #+# #+#    #+# #+#     #+# #+#   #+#+# #+#    #+# #+#            #+#     #+#   #+#+# #+#   #+#  
 ########  #########  ###     ### ###    ####  ########  ########## ########### ###    #### ###    ### ''')
    print('='*103)
    print('''
SELECT:
1. LOGIN
2. REGISTER
3. LOGOUT
''')

    while True:
        p = input('Input(1/2/3): ')
        
        if p == '1':
            clear()
            login()
            return
        elif p == '2':
            clear()
            register()
            return
        elif p == '3':
            clear()
            return
        elif p == '/admin':
            clear()
            admin()
            return
        else:
            print("Input Tidak Valid!")

def login():
    while True:
        usname = input('Username: ').strip()
        password = input('Password: ').strip()

        cursor.execute(
            "SELECT data_customer_id, username FROM data_customer WHERE username = %s AND password = %s",
            (usname, password)
        )
        data = cursor.fetchone()

        if data:
            id_user = data[0]
            print("\nLOGIN BERHASIL!")
            clear()
            user(id_user,usname)
            return
        else:
            print("\nLOGIN GAGAL! username atau password salah.\n")
            
            pilih = input("Tekan ENTER untuk coba lagi, atau ketik 'm' untuk kembali: ").lower()
            if pilih == 'm':
                welcome()
                return

def register():
    while True:
        nama = input("Masukkan nama: ").strip()
        if nama:
            break
        print("Nama tidak boleh kosong. Mohon masukkan nama Anda.")
    while True:
        telp = input("Masukkan nomor telepon: ").strip()
        if telp:
            break
        print("Nomor telepon tidak boleh kosong.")
    while True:
        usname = input("Masukkan Username: ").strip()
        if usname:
            break
        print("Username tidak boleh kosong.")
    while True:
        password = input("Masukkan Password: ").strip()
        if password:
            break
        print("Password tidak boleh kosong.")
   
    # Cek Ketersediaan Username (Mencegah UNIQUE constraint error)
    try:
        cursor.execute(
            "SELECT COUNT(*) FROM data_customer WHERE username = %s",
            (usname,)
        )
        count = cursor.fetchone()[0]

        if count > 0:
            print("\n❌ REGISTRASI GAGAL! Username tersebut sudah digunakan. Silakan pilih username lain.")
            input("Tekan ENTER untuk kembali...")
            return welcome() 
    except Exception as e:
        print("Error saat pengecekan username:", e)
        input("Tekan ENTER untuk kembali...")
        return welcome()
    
    # INSERT ke database
    try:
        cursor.execute(
            "INSERT INTO data_customer(nama, username, password, no_telepon) VALUES (%s, %s, %s, %s)",
            (nama, usname, password, telp)
        )
        connection.commit()

        print("\n✅ Akun berhasil dibuat!\n")

    except Exception as e:
        connection.rollback()
        print("Registrasi gagal:", e)

    input("Tekan ENTER untuk kembali...")
    welcome()
    return

def admin():
    while True:
        usname = input('Username Admin: ')
        password = input('Password Admin: ')

        cursor.execute(
            "SELECT * FROM data_petambak WHERE username = %s AND password = %s",
            (usname, password)
        )
        data = cursor.fetchone()

        if data:
            print("\nLOGIN ADMIN BERHASIL!")
            clear()
            menu_admin()
            return
        else:
            print("\nLOGIN ADMIN GAGAL! username atau password salah.\n")
            
            pilih = input("Tekan ENTER untuk coba lagi, atau ketik 'm' untuk kembali: ").lower()
            if pilih == 'm':
                welcome()
                return

def semua_pesanan():
    clear()
    print("==============================")
    print("      DAFTAR SEMUA PESANAN    ")
    print("==============================")
    
    query = """
    SELECT 
        dp.data_pembayaran_id,
        dc.nama,
        ddp.tanggal_pembayaran, 
        MIN(dpn.tanggal_pengiriman) AS tanggal_pengiriman_pertama,
        dp.metode_pembayaran,
        ddp.jumlah,
        ddp.harga_beli,
        (ddp.jumlah * ddp.harga_beli) AS total_harga_transaksi
    FROM 
        data_customer dc
    INNER JOIN 
        data_pembayaran dp ON dc.data_customer_id = dp.data_customer_id
    INNER JOIN 
        data_detail_pembayaran ddp ON dp.data_pembayaran_id = ddp.data_pembayaran_id
    INNER JOIN 
        data_stok_udang dsu ON ddp.data_stok_udang_id = dsu.data_stok_udang_id
    LEFT JOIN
        data_pengiriman dpn ON dp.data_pembayaran_id = dpn.data_pembayaran_id
    GROUP BY
        dp.data_pembayaran_id, ddp.tanggal_pembayaran, dp.metode_pembayaran, ddp.jumlah, ddp.harga_beli, dc.nama
    ORDER BY 
        dp.data_pembayaran_id DESC;
    """
    
    try:
        cursor.execute(query)
        orders = cursor.fetchall()
        
        if not orders:
            print("\nBelum ada riwayat pesanan.")
            input("\nTekan ENTER untuk kembali...")
            return

        headers = ["ID Bayar", "Customer", "Tgl Bayar", "Metode", "Tgl Kirim", "Jumlah", "Harga Satuan", "Total Harga Item"] 
        table_data = []
        
        for order in orders:
            (
                pembayaran_id, 
                customer_name, 
                tanggal_bayar,
                tanggal_kirim_pertama,
                metode,
                jumlah,
                harga,
                total_harga
            ) = order
            
            tgl_bayar_str = tanggal_bayar.strftime("%Y-%m-%d") if tanggal_bayar else "N/A"
            tgl_kirim_str = tanggal_kirim_pertama.strftime("%Y-%m-%d") if tanggal_kirim_pertama else "Belum Diajukan"
            
            format_total_harga = f"Rp {total_harga:,.0f}"
            format_harga = f"Rp {harga:,.0f}"

            table_data.append([
                pembayaran_id, 
                customer_name, 
                tgl_bayar_str, 
                metode,                
                tgl_kirim_str,         
                jumlah,
                format_harga,          
                format_total_harga     
            ])
        
        print(tabulate(table_data, headers=headers, tablefmt="fancy_grid"))

    except Exception as e:
        print("\nTerjadi kesalahan saat mengambil daftar pesanan:", e)

    input("\nTekan ENTER untuk kembali...")
    return

def tambah_stok():
    clear()
    print("=====================")
    print("   TAMBAH STOK BARU   ")
    print("=====================")
    try:
        # Loop untuk memastikan input ukuran adalah angka non-kosong
        while True:
            try:
                ukuran_str = input("Masukkan Ukuran Udang (ekor/kg): ").strip()
                if not ukuran_str:
                    print("Ukuran tidak boleh kosong.")
                    continue
                ukuran = int(ukuran_str)
                break
            except ValueError:
                print("Input harus berupa angka.")

        # Loop untuk memastikan input jumlah adalah angka tidak kosong
        while True:
            try:
                jumlah_str = input("Masukkan Jumlah Stok (kg): ").strip()
                if not jumlah_str:
                    print("Jumlah stok tidak boleh kosong.")
                    continue
                jumlah = float(jumlah_str) # Menggunakan float untuk NUMERIC
                break
            except ValueError:
                print("Input harus berupa angka.")

        # Loop untuk memastikan input harga adalah angka tidak kosong
        while True:
            try:
                harga_str = input("Masukkan Harga (per kg): ").strip()
                if not harga_str:
                    print("Harga tidak boleh kosong.")
                    continue
                harga = int(harga_str)
                break
            except ValueError:
                print("Input harus berupa angka.")

        # INSERT dengan is_delete=False
        cursor.execute(
            "INSERT INTO data_stok_udang(ukuran, jumlah, harga, is_delete) VALUES (%s, %s, %s, %s)",
            (ukuran, jumlah, harga, False)
        )
        connection.commit()
        print("\n✅ Stok baru berhasil ditambahkan.")
    except Exception as e:
        connection.rollback()
        print("\n❌ Gagal menambahkan stok:", e)
    
    input("\nTekan ENTER untuk kembali...")
    return

def hapus_stok():
    clear()
    print("==============================")
    print("      HAPUS STOK UDANG        ")
    print("==============================")
    
    try:
        cursor.execute("SELECT data_stok_udang_id, ukuran, jumlah, harga FROM data_stok_udang ORDER BY ukuran DESC")
        stoks = cursor.fetchall()
            
        headers = ["ID", "Ukuran (ekor/kg)", "Stok (kg)", "Harga (per kg)"]
        table_data = []
            
        for stok in stoks:
            stok_id, ukuran, jumlah, harga = stok
            formatted_harga = f"Rp {harga:,.0f}" 
            table_data.append([stok_id, ukuran, jumlah, formatted_harga])

        print(tabulate(table_data, headers=headers, tablefmt="fancy_grid"))

        id_stok = int(input("Masukkan ID Stok yang akan dihapus: "))

        # 1. Cek apakah stok tersebut ada dan belum dihapus
        cursor.execute(
            "SELECT COUNT(*) FROM data_stok_udang WHERE data_stok_udang_id = %s AND is_delete = FALSE",
            (id_stok,)
        )
        if cursor.fetchone()[0] == 0:
            print("\n❌ ID Stok tidak ditemukan atau sudah dihapus.")
            input("\nTekan ENTER untuk kembali...")
            return

        konfirmasi = input(f"Yakin ingin menghapus Stok ID {id_stok}? (y/n): ").lower()
        if konfirmasi != 'y':
            print("\n🚫 Penghapusan dibatalkan.")
            input("\nTekan ENTER untuk kembali...")
            return

        # 2. Lakukan Soft Delete (UPDATE is_delete = TRUE)
        update_query = """
        UPDATE data_stok_udang 
        SET is_delete = TRUE 
        WHERE data_stok_udang_id = %s;
        """
        cursor.execute(update_query, (id_stok,))
        connection.commit()

        print("\n✅ Stok berhasil dihapus.")

    except ValueError:
        connection.rollback()
        print("\n❌ Input ID harus berupa angka.")
    except Exception as e:
        connection.rollback()
        print("\n❌ Gagal menghapus stok:", e)
    
    input("\nTekan ENTER untuk kembali...")
    return

def update_stok():
    clear()
    print("===========================")
    print("      UBAH STOK/HARGA ")
    print("===========================")

    try:
        # Tampilkan stok
        cursor.execute("SELECT data_stok_udang_id, ukuran, jumlah, harga FROM data_stok_udang ORDER BY ukuran DESC")
        stoks = cursor.fetchall()
            
        headers = ["ID", "Ukuran (ekor/kg)", "Stok (kg)", "Harga (per kg)"]
        table_data = []
            
        for stok in stoks:
            stok_id, ukuran, jumlah, harga = stok
            formatted_harga = f"Rp {harga:,.0f}" 
            table_data.append([stok_id, ukuran, jumlah, formatted_harga])
                
        print(tabulate(table_data, headers=headers, tablefmt="fancy_grid")) 
            
    except Exception as e:
        print("\nTerjadi kesalahan saat mengambil stok:", e)
        input("\nTekan ENTER untuk kembali...")
        return
    
    try:
        stok_id_str = input("\nMasukkan ID Stok yang ingin diubah: ").strip()
        if not stok_id_str:
            print("ID Stok tidak boleh kosong.")
            input("\nTekan ENTER untuk kembali...")
            return
        stok_id = int(stok_id_str)
        
        cursor.execute("SELECT ukuran, jumlah, harga FROM data_stok_udang WHERE data_stok_udang_id = %s", (stok_id,))
        current_stock = cursor.fetchone()
        
        if not current_stock:
            print("ID Stok tidak ditemukan.")
            input("\nTekan ENTER untuk kembali...")
            return
        
        print(f"\nStok saat ini (Ukuran {current_stock[0]}): Jumlah={current_stock[1]} kg, Harga=Rp {current_stock[2]:,.0f}")
        
        new_jumlah_str = input("Masukkan Jumlah Stok BARU (kg, kosongkan jika tidak diubah): ").strip()
        new_harga_str = input("Masukkan Harga BARU (per kg, kosongkan jika tidak diubah): ").strip()

        # Inisialisasi dengan nilai lama
        final_jumlah = current_stock[1]
        final_harga = current_stock[2]

        # Update Jumlah
        if new_jumlah_str:
            try:
                final_jumlah = float(new_jumlah_str)
            except ValueError:
                print("\nInput Jumlah harus berupa angka.")
                input("\nTekan ENTER untuk kembali...")
                return

        # Update Harga
        if new_harga_str:
            try:
                final_harga = int(new_harga_str)
            except ValueError:
                print("\nInput Harga harus berupa angka.")
                input("\nTekan ENTER untuk kembali...")
                return
        
        cursor.execute(
            "UPDATE data_stok_udang SET jumlah = %s, harga = %s WHERE data_stok_udang_id = %s",
            (final_jumlah, final_harga, stok_id)
        )
        connection.commit()
        print("\n✅ Stok berhasil diperbarui.")
    except ValueError:
        print("\nInput ID Stok harus berupa angka.")
    except Exception as e:
        connection.rollback()
        print("\n❌ Gagal memperbarui stok:", e)
        
    input("\nTekan ENTER untuk kembali...")
    return

def manajemen_stok():
    while True:
        clear()
        print("=========================")
        print("    KELOLA STOK UDANG    ")
        print("=========================")
        
        # Tampilkan stok saat ini
        try:
            cursor.execute("SELECT data_stok_udang_id, ukuran, jumlah, harga FROM data_stok_udang WHERE is_delete = FALSE ORDER BY ukuran DESC")
            stoks = cursor.fetchall()
            
            headers = ["ID", "Ukuran (ekor/kg)", "Stok (kg)", "Harga (per kg)"]
            table_data = []
            
            for stok in stoks:
                stok_id, ukuran, jumlah, harga = stok
                formatted_harga = f"Rp {harga:,.0f}" 
                table_data.append([stok_id, ukuran, jumlah, formatted_harga])
                
            print(tabulate(table_data, headers=headers, tablefmt="fancy_grid")) 
            
        except Exception as e:
            print("\nTerjadi kesalahan saat mengambil stok:", e)
            input("\nTekan ENTER untuk kembali...")
            return

        print("\nOpsi Stok:")
        print("1. Tambah Stok")
        print("2. Ubah Stok/Harga")
        print("3. Kembali ke Menu Admin")
        
        pilih = input('Input(1/2/3): ')

        if pilih == '1':
            tambah_stok()
            return
        elif pilih == '2':
            update_stok()
            return
        elif pilih == '3':
            menu_admin()
            return
        else:
            print("\nInput Tidak Valid!")
            input("Tekan ENTER untuk coba lagi...")

def menu_admin():
    while True:
        clear()
        print(f'''
===============================
         ADMIN DASHBOARD 
===============================

PILIH MENU:
1. Kelola Stok Udang
2. Lihat Semua Pesanan
3. Hapus Stok Udang
4. Logout
''')
        pilih = input('Input(1/2/3/4): ')

        if pilih == '1':
            manajemen_stok()
            return
        elif pilih == '2':
            semua_pesanan()
            return
        elif pilih == '3':
            hapus_stok()
            return
        elif pilih == '4':
            clear()
            welcome()
            return
        else:
            print("\nInput Tidak Valid!")
            input("Tekan ENTER untuk coba lagi...")

def riwayat(usname):
    clear()
    print("====================================")
    print(f"      RIWAYAT PESANAN ({usname})    ")
    print("====================================")
    
    query = """
    SELECT 
        dp.data_pembayaran_id,
        ddp.tanggal_pembayaran, 
        MIN(dpn.tanggal_pengiriman) AS tanggal_pengiriman_pertama,
        dp.metode_pembayaran,
        ddp.jumlah,
        ddp.harga_beli,
        (ddp.jumlah * ddp.harga_beli) AS total_harga_transaksi
    FROM 
        data_customer dc
    INNER JOIN 
        data_pembayaran dp ON dc.data_customer_id = dp.data_customer_id
    INNER JOIN 
        data_detail_pembayaran ddp ON dp.data_pembayaran_id = ddp.data_pembayaran_id
    INNER JOIN 
        data_stok_udang dsu ON ddp.data_stok_udang_id = dsu.data_stok_udang_id
    LEFT JOIN
        data_pengiriman dpn ON dp.data_pembayaran_id = dpn.data_pembayaran_id
    WHERE 
        dc.username = %s
    GROUP BY
        dp.data_pembayaran_id, ddp.tanggal_pembayaran, dp.metode_pembayaran, ddp.jumlah, ddp.harga_beli
    ORDER BY 
        dp.data_pembayaran_id DESC;
    """
    
    try:
        cursor.execute(query, (usname,))
        orders = cursor.fetchall()
        
        if not orders:
            print("\nAnda belum memiliki riwayat pesanan.")
            input("\nTekan ENTER untuk kembali...")
            return

        headers = ['ID Bayar', 'Tgl Bayar', 'Tgl Kirim (Diajukan)', 'Metode Pembayaran', 'Jumlah', 'Harga Beli', 'Total Harga']
        table_data = []

        for order in orders:
            (
                pembayaran_id, 
                tanggal_bayar,
                tanggal_kirim,
                metode,
                jumlah,
                harga, 
                total_harga, 
            ) = order
            
            tgl_bayar_str = tanggal_bayar.strftime("%Y-%m-%d") if tanggal_bayar else "N/A"
            tgl_kirim_str = tanggal_kirim.strftime("%Y-%m-%d") if tanggal_kirim else "Belum Diajukan"
            
            formatted_total_harga = f"Rp {total_harga:,.0f}"
            formatted_harga_beli = f"Rp {harga:,.0f}"

            table_data.append([
                pembayaran_id, 
                tgl_bayar_str,
                tgl_kirim_str, 
                metode,
                jumlah,
                formatted_harga_beli,
                formatted_total_harga,
            ])
        
        print(tabulate(table_data, headers=headers, tablefmt='fancy_grid')) 

    except Exception as e:
        print("\nTerjadi kesalahan saat mengambil riwayat pesanan:", e)

    input("\nTekan ENTER untuk kembali...")
    return

def pesan(id_user):
    clear()
    print("=========================")
    print("      DAFTAR STOK UDANG    ")
    print("=========================")
    
    stoks = []
    try:
        cursor.execute("SELECT data_stok_udang_id, ukuran, jumlah, harga FROM data_stok_udang WHERE is_delete = FALSE ORDER BY ukuran DESC")
        stoks = cursor.fetchall()
        
        if not stoks:
            print("\nSaat ini tidak ada stok udang yang tersedia.")
            input("Tekan ENTER untuk kembali...")
            return

        # Menggunakan tabulate untuk stok udang
        headers = ["ID", "Ukuran (ekor/kg)", "Stok (kg)", "Harga (per kg)"]
        table_data = []
        
        for stok in stoks:
            stok_id, ukuran, jumlah, harga = stok
            formatted_harga = f"Rp {harga:,.0f}" 
            table_data.append([stok_id, ukuran, jumlah, formatted_harga])
            
        print(tabulate(table_data, headers=headers, tablefmt="fancy_grid")) 
        
    except Exception as e:
        print("\nTerjadi kesalahan saat mengambil stok:", e)
        input("Tekan ENTER untuk kembali...")
        return
    
    print("\n--------------------------")
    print("   Masukkan Detail Pesanan  ")
    print("--------------------------")
    while True:
        try:
            stok_id_str = input("Masukkan ID Udang yang dipesan: ").strip()
            jumlah_psn_str = input("Masukkan Jumlah (kg) yang dipesan: ").strip()
            
            if not stok_id_str or not jumlah_psn_str:
                print("Input ID atau Jumlah tidak boleh kosong.")
                input("Tekan ENTER untuk kembali...")
                return

            stok_id = int(stok_id_str)
            jumlah_psn = int(jumlah_psn_str)
            
        except ValueError:
            print("Input ID atau Jumlah harus berupa angka.")
            input("Tekan ENTER untuk kembali...")
            return

        # Mencari data stok yang dipilih
        stok_dipilih = next((s for s in stoks if s[0] == stok_id), None)
        
        if not stok_dipilih:
            print("ID Udang tidak ditemukan.")
            input("Tekan ENTER untuk kembali...")
            return
            
        stok_sekarang= stok_dipilih[2] # Jumlah (stok)
        harga_sekarang = stok_dipilih[3]   # Harga

        if jumlah_psn <= 0 or jumlah_psn > stok_sekarang:
            print(f"Jumlah pesanan tidak valid atau melebihi stok. Stok tersedia: {stok_sekarang} kg.")
            input("Tekan ENTER untuk kembali...")
            return

        total_bayar = jumlah_psn * harga_sekarang
        print(f"\nTotal Pembayaran: Rp {total_bayar:,.0f}")
        
        #INPUT METODE PEMBAYARAN ---
        print("\nPilih Metode Pembayaran:")
        print("1. Transfer Bank BCA")
        print("2. Transfer E-Wallet DANA")
        print("3. Transfer E-Wallet OVO")
        print("4. COD (Cash On Delivery)")
        
        metode_bayar = None
        while metode_bayar is None:
            pilih_metode = input("Input (1/2/3/4): ")
            if pilih_metode == '1':
                metode_bayar = 'BCA'
                print('Transfer ke rekening: 6025077362')
            elif pilih_metode == '2':
                metode_bayar = 'DANA'
                print('Transfer ke nomor: 085454332777')
            elif pilih_metode == '3':
                metode_bayar = 'OVO'
                print('Transfer ke nomor: 085454332777')
            elif pilih_metode == '4':
                metode_bayar = 'COD'
            else:
                print("Input tidak valid. Pilih 1, 2, 3, atau 4.")

        konfirmasi = input(f"Konfirmasi pesanan dengan metode '{metode_bayar.upper()}'? (y/n): ").lower()
        
        if konfirmasi != 'y':
            print("Pesanan dibatalkan.")
            input("Tekan ENTER untuk kembali...")
            return

        try:
            cursor.execute(
                "INSERT INTO data_pembayaran(metode_pembayaran, data_petambak_id, data_customer_id) VALUES (%s, %s, %s) RETURNING data_pembayaran_id",
                (metode_bayar, 1, id_user) # Menggunakan id_user
            )
            pembayaran_id = cursor.fetchone()[0]

            # INSERT data_detail_pembayaran termasuk tanggal_pembayaran (date.today())
            cursor.execute(
                "INSERT INTO data_detail_pembayaran(jumlah, harga_beli, tanggal_pembayaran, data_pembayaran_id, data_stok_udang_id) VALUES (%s, %s, %s, %s, %s)",
                (jumlah_psn, harga_sekarang, date.today(), pembayaran_id, stok_id)
            )

            stok_baru = stok_sekarang - jumlah_psn
            cursor.execute(
                "UPDATE data_stok_udang SET jumlah = %s WHERE data_stok_udang_id = %s",
                (stok_baru, stok_id)
            )
            
            connection.commit()
            print("\n==================================")
            print("✅ PESANAN BERHASIL DIBUAT!")
            print(f"Metode: {metode_bayar}. Total: Rp {total_bayar:,.0f}. ID Pembayaran: {pembayaran_id}")
            print("==================================")
            print("\n🔔 Pesanan Anda telah tercatat. Silakan ajukan pengiriman melalui Menu 'Pengiriman'.")
            
        except Exception as e:
            connection.rollback()
            print("\n❌ PESANAN GAGAL! Terjadi kesalahan saat transaksi:", e)

        input("\nTekan ENTER untuk kembali...")
        return
    
def ajukan_pengiriman(id_user):
    clear()
    print("====================================")
    print("      PENGAJUAN PENGIRIMAN PESANAN   ")
    print("====================================")
    
    # Query untuk mencari pembayaran yang belum memiliki data pengiriman (filter menggunakan ID USER)
    query = """
    SELECT 
        dp.data_pembayaran_id,
        ddp.jumlah,
        dsu.ukuran,
        dp.metode_pembayaran
    FROM 
        data_pembayaran dp
    INNER JOIN 
        data_customer dc ON dp.data_customer_id = dc.data_customer_id
    INNER JOIN 
        data_detail_pembayaran ddp ON dp.data_pembayaran_id = ddp.data_pembayaran_id
    INNER JOIN 
        data_stok_udang dsu ON ddp.data_stok_udang_id = dsu.data_stok_udang_id
    LEFT JOIN
        data_pengiriman dpn ON dp.data_pembayaran_id = dpn.data_pembayaran_id
    WHERE 
        dc.data_customer_id = %s AND dpn.data_pengiriman_id IS NULL
    ORDER BY 
        dp.data_pembayaran_id ASC;
    """
    
    try:
        cursor.execute(query, (id_user,)) # Meneruskan id_user ke kueri
        unshipped_orders = cursor.fetchall()
        
        if not unshipped_orders:
            print("\nAnda tidak memiliki pesanan yang perlu diajukan pengirimannya.")
            input("\nTekan ENTER untuk kembali...")
            return

        headers = ['ID Bayar', 'Ukuran (e/kg)', 'Jumlah (kg)', 'Metode']
        table_data = []
        valid_ids = []
        for order in unshipped_orders:
            pembayaran_id, jumlah, ukuran, metode = order
            table_data.append([pembayaran_id, ukuran, jumlah, metode])
            valid_ids.append(pembayaran_id)
        
        print("\nPESANAN YANG BELUM DIAJUKAN PENGIRIMAN:")
        print(tabulate(table_data, headers=headers, tablefmt='fancy_grid')) 
        
        # --- INPUT ID PESANAN ---
        print("\n--- Ajukan Pengiriman ---")
        pilih_id_str = input("Masukkan ID Bayar yang akan diajukan pengiriman: ").strip()
        if not pilih_id_str:
            print("ID Bayar tidak boleh kosong.")
            input("Tekan ENTER untuk kembali...")
            return
            
        pilih_id = int(pilih_id_str)
        
        if pilih_id not in valid_ids:
            print("ID Bayar tidak valid atau sudah diajukan pengiriman.")
            input("Tekan ENTER untuk kembali...")
            return
            
        # --- INPUT ALAMAT LOKASI ---
        
        print("\nMasukkan Lokasi Pengiriman:")
        nama_jalan = input("Nama Jalan: ").strip()
        nama_kecamatan = input("Nama Kecamatan: ").strip()
        nama_kabupaten = input("Nama Kabupaten: ").strip()
        tanggal_kirim = input("Masukkan Tanggal Pengiriman yang diinginkan (YYYY-MM-DD): ").strip()
        
        # ----------------------------------------------------
        # Input kosong
        # ----------------------------------------------------
        if not nama_jalan or not nama_kecamatan or not nama_kabupaten or not tanggal_kirim:
            print("\n❌ GAGAL: Semua input (Jalan, Kecamatan, Kabupaten, Tanggal) tidak boleh kosong.")
            input("Tekan ENTER untuk kembali...")
            return
        # ----------------------------------------------------
        
        # 1. PROSES JALAN (Cek dan Insert)
        cursor.execute("SELECT jalan_id FROM jalan WHERE LOWER(nama_jalan) = LOWER(%s)", (nama_jalan,))
        jalan_result = cursor.fetchone()
        
        if jalan_result:
            jalan_id = jalan_result[0]
        else:
            cursor.execute(
                "INSERT INTO jalan (nama_jalan) VALUES (%s) RETURNING jalan_id", 
                (nama_jalan,)
            )
            jalan_id = cursor.fetchone()[0]

        # 2. PROSES KECAMATAN (Cek dan Insert)
        cursor.execute(
            "SELECT kecamatan_id FROM kecamatan WHERE LOWER(nama_kecamatan) = LOWER(%s) AND jalan_id = %s", 
            (nama_kecamatan, jalan_id)
        )
        kecamatan_result = cursor.fetchone()
        
        if kecamatan_result:
            kecamatan_id = kecamatan_result[0]
        else:
            cursor.execute(
                "INSERT INTO kecamatan (nama_kecamatan, jalan_id) VALUES (%s, %s) RETURNING kecamatan_id", 
                (nama_kecamatan, jalan_id)
            )
            kecamatan_id = cursor.fetchone()[0]

        # 3. PROSES KABUPATEN (Cek dan Insert)
        cursor.execute(
            "SELECT kabupaten_id FROM kabupaten WHERE LOWER(nama_kabupaten) = LOWER(%s) AND kecamatan_id = %s", 
            (nama_kabupaten, kecamatan_id)
        )
        kabupaten_result = cursor.fetchone()

        if not kabupaten_result:
            cursor.execute(
                "INSERT INTO kabupaten (nama_kabupaten, kecamatan_id) VALUES (%s, %s)", 
                (nama_kabupaten, kecamatan_id)
            )
        
        # 4. INSERT DATA PENGIRIMAN
        cursor.execute(
            "INSERT INTO data_pengiriman(tanggal_pengiriman, is_delete, data_pembayaran_id, kecamatan_id) VALUES (%s, FALSE, %s, %s)",
            (tanggal_kirim, pilih_id, kecamatan_id) 
        )
        connection.commit()

        print("\n=======================================================")
        print(f"✅ Pengajuan pengiriman untuk ID Bayar {pilih_id} berhasil dicatat.")
        print(f"Alamat Tujuan: Jalan {nama_jalan}, Kec. {nama_kecamatan}, Kab. {nama_kabupaten}")
        print(f"Tanggal pengiriman yang diajukan: {tanggal_kirim}")
        print("=======================================================")
        
    except ValueError:
        connection.rollback()
        print("\nInput ID Bayar atau Tanggal Pengiriman tidak valid.")
    except Exception as e:
        connection.rollback()
        print("\n❌ Gagal memproses pengajuan pengiriman:", e)

    input("\nTekan ENTER untuk kembali...")
    return

def user(id_user, usname):
    while True:
        clear()
        print(f'''
=======================
    Welcome {usname} (ID: {id_user})        
=======================

PILIH MENU:
1. Pesan Udang
2. Lihat Riwayat Pesanan 
3. Ajukan Pengiriman
4. Logout
''')
        pilih = input('Input(1/2/3/4): ')

        if pilih == '1':
            pesan(id_user)
        elif pilih == '2':
            riwayat(usname)
        elif pilih == '3':
            ajukan_pengiriman(id_user)
        elif pilih == '4':
            clear()
            welcome()
            return
        else:
            print("\nInput Tidak Valid!")
            input("Tekan ENTER untuk coba lagi...")


try:
    connection = psycopg2.connect(
        user = "postgres",
        password = "1234",
        host = "127.0.0.1",
        port = "5432",
        database = "udanglink"
    )
    cursor = connection.cursor()
    welcome()
except Exception as e:
    print("Error:", e)
