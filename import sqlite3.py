import sqlite3
import os

class CRUDSystem:
    def __init__(self, db_name='crud_system.db'):
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self.init_db()
    
    def init_db(self):
        """Inisialisasi database dan buat tabel jika belum ada"""
        self.conn = sqlite3.connect(self.db_name)
        self.cursor = self.conn.cursor()
        
        # Buat tabel jika belum ada
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL
            )
        ''')
        self.conn.commit()
    
    def create_user(self, name, email, phone):
        """Membuat user baru"""
        try:
            self.cursor.execute(
                "INSERT INTO users (name, email, phone) VALUES (?, ?, ?)",
                (name, email, phone)
            )
            self.conn.commit()
            print("\n✅ User berhasil ditambahkan!")
        except sqlite3.IntegrityError:
            print("\n❌ Email sudah terdaftar. Gunakan email lain.")
    
    def read_users(self):
        """Menampilkan semua user"""
        self.cursor.execute("SELECT * FROM users")
        users = self.cursor.fetchall()
        
        if not users:
            print("\n📭 Tidak ada data user.")
            return
        
        print("\n" + "="*60)
        print("{:<5} {:<20} {:<25} {:<15}".format("ID", "Nama", "Email", "Telepon"))
        print("="*60)
        
        for user in users:
            print("{:<5} {:<20} {:<25} {:<15}".format(user[0], user[1], user[2], user[3]))
        
        print("="*60)
    
    def update_user(self, user_id, name, email, phone):
        """Memperbarui data user"""
        try:
            self.cursor.execute(
                "UPDATE users SET name=?, email=?, phone=? WHERE id=?",
                (name, email, phone, user_id)
            )
            if self.cursor.rowcount == 0:
                print("\n❌ User dengan ID tersebut tidak ditemukan.")
            else:
                self.conn.commit()
                print("\n✅ User berhasil diperbarui!")
        except sqlite3.IntegrityError:
            print("\n❌ Email sudah terdaftar. Gunakan email lain.")
    
    def delete_user(self, user_id):
        """Menghapus user"""
        self.cursor.execute("DELETE FROM users WHERE id=?", (user_id,))
        if self.cursor.rowcount == 0:
            print("\n❌ User dengan ID tersebut tidak ditemukan.")
        else:
            self.conn.commit()
            print("\n✅ User berhasil dihapus!")
    
    def get_user_by_id(self, user_id):
        """Mendapatkan user berdasarkan ID"""
        self.cursor.execute("SELECT * FROM users WHERE id=?", (user_id,))
        return self.cursor.fetchone()
    
    def close_connection(self):
        """Menutup koneksi database"""
        if self.conn:
            self.conn.close()

def clear_screen():
    """Membersihkan layar terminal"""
    os.system('cls' if os.name == 'nt' else 'clear')

def display_menu():
    """Menampilkan menu utama"""
    print("\n" + "="*40)
    print("       CRUD BY NYNZ")
    print("="*40)
    print("1. Tambah User")
    print("2. Lihat Semua User")
    print("3. Perbarui User")
    print("4. Hapus User")
    print("5. Keluar")
    print("="*40)

def main():
    crud_system = CRUDSystem()
    
    while True:
        display_menu()
        choice = input("\nPilih menu (1-5): ")
        
        if choice == '1':
            clear_screen()
            print("➕ TAMBAH USER BARU")
            print("-" * 20)
            name = input("Nama: ")
            email = input("Email: ")
            phone = input("Telepon: ")
            crud_system.create_user(name, email, phone)
        
        elif choice == '2':
            clear_screen()
            print("👥 DAFTAR SEMUA USER")
            crud_system.read_users()
        
        elif choice == '3':
            clear_screen()
            print("✏️ PERBARUI USER")
            crud_system.read_users()
            try:
                user_id = int(input("\nMasukkan ID user yang akan diperbarui: "))
                user = crud_system.get_user_by_id(user_id)
                
                if user:
                    print(f"\nMemperbarui user: {user[1]}")
                    name = input("Nama baru (kosongkan jika tidak diubah): ")
                    email = input("Email baru (kosongkan jika tidak diubah): ")
                    phone = input("Telepon baru (kosongkan jika tidak diubah): ")
                    
                    # Gunakan nilai lama jika input kosong
                    name = name if name else user[1]
                    email = email if email else user[2]
                    phone = phone if phone else user[3]
                    
                    crud_system.update_user(user_id, name, email, phone)
                else:
                    print("\n❌ User dengan ID tersebut tidak ditemukan.")
            except ValueError:
                print("\n❌ Masukkan ID yang valid (angka).")
        
        elif choice == '4':
            clear_screen()
            print("🗑️ HAPUS USER")
            crud_system.read_users()
            try:
                user_id = int(input("\nMasukkan ID user yang akan dihapus: "))
                confirm = input(f"Apakah Anda yakin ingin menghapus user dengan ID {user_id}? (y/n): ")
                if confirm.lower() == 'y':
                    crud_system.delete_user(user_id)
                else:
                    print("\nPenghapusan dibatalkan.")
            except ValueError:
                print("\n❌ Masukkan ID yang valid (angka).")
        
        elif choice == '5':
            print("\n👋 Terima kasih telah menggunakan sistem CRUD!")
            crud_system.close_connection()
            break
        
        else:
            print("\n❌ Pilihan tidak valid. Silakan pilih 1-5.")
        
        input("\nTekan Enter untuk melanjutkan...")
        clear_screen()

if __name__ == "__main__":
    clear_screen()
main()