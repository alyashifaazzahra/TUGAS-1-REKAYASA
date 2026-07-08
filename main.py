"""
=======================================================
TUGAS ALGORITMA GENETIKA (GENETIC ALGORITHM)
Studi Kasus: Pencarian Kata dalam Kamus Bahasa Toraja
=======================================================
Nama   : (isi nama kamu)
NIM    : (isi NIM kamu)
Prodi  : Informatika - Universitas Muhammadiyah

Cara pakai:
1. Jalankan: python main.py
2. Pilih menu 1-10 sesuai kebutuhan
3. Untuk melihat proses GA lengkap, pilih menu 3 (Jalankan Algoritma Genetika)
   lalu bisa cek ulang hasil tiap tahap lewat menu 4-9

Catatan revisi:
- UKURAN_POPULASI dinaikkan dari 6 -> 20 agar keragaman gen lebih besar.
- Mutasi sekarang dicek PER GEN (per huruf), bukan cuma 1 posisi acak per
  individu. Sebelumnya mutasi hampir tidak pernah cukup kuat untuk memperbaiki
  huruf yang salah, sehingga populasi "macet" di satu kromosom yang salah.
- Ditambahkan elitisme: individu terbaik dari generasi sebelumnya selalu
  dipertahankan (menggantikan individu terlemah di generasi baru), supaya
  hasil terbaik tidak hilang karena crossover/mutasi acak.
=======================================================
"""

import json
import random

# ------------------------------------------------------
# ALFABET yang dipakai untuk membentuk kromosom (huruf acak)
# ------------------------------------------------------
ALFABET = list("abcdefghijklmnopqrstuvwxyz")

# ------------------------------------------------------
# VARIABEL GLOBAL (state) - dipakai bersama antar menu
# ------------------------------------------------------
kamus = []              # isi kamus dari file JSON
target_kata = ""        # kata target yang sedang dicari GA-nya
populasi = []           # populasi kromosom (list of string)
daftar_fitness = []     # fitness tiap individu
probabilitas = []       # probabilitas seleksi tiap individu
kumulatif = []          # probabilitas kumulatif
induk_terpilih = []     # hasil seleksi roulette (parent)
anak_hasil_cross = []   # hasil crossover (children / offspring)
anak_hasil_mutasi = []  # hasil setelah mutasi
generasi_ke = 0         # counter generasi
UKURAN_POPULASI = 20
PROB_CROSSOVER = 0.8
PROB_MUTASI = 0.1   # sekarang ini adalah probabilitas mutasi PER GEN (per huruf)


# ------------------------------------------------------
# 1. MEMUAT & MENAMPILKAN KAMUS
# ------------------------------------------------------
def muat_kamus(path="kamus_toraja.json"):
    global kamus
    with open(path, "r", encoding="utf-8") as f:
        kamus = json.load(f)


def tampilkan_kamus():
    print("\n=== ISI KAMUS BAHASA TORAJA ===")
    print(f"{'No':<4}{'Kata Toraja':<15}{'Arti':<25}")
    print("-" * 44)
    for i, entri in enumerate(kamus, start=1):
        print(f"{i:<4}{entri['toraja']:<15}{entri['arti']:<25}")
    print(f"\nTotal kata dalam kamus: {len(kamus)}")


# ------------------------------------------------------
# 2. CARI KATA (pencarian biasa, bukan GA)
# ------------------------------------------------------
def cari_kata():
    kata = input("Masukkan kata Toraja atau arti Indonesia yang dicari: ").strip().lower()
    ditemukan = False
    for entri in kamus:
        if kata == entri["toraja"].lower() or kata in entri["arti"].lower():
            print(f"\nDitemukan -> Toraja: {entri['toraja']}  |  Arti: {entri['arti']}")
            ditemukan = True
    if not ditemukan:
        print("\nKata tidak ditemukan dalam kamus.")


# ------------------------------------------------------
# 3. INISIALISASI POPULASI AWAL (acak, sepanjang target_kata)
# ------------------------------------------------------
def inisialisasi_populasi():
    global populasi
    panjang = len(target_kata)
    populasi = []
    for _ in range(UKURAN_POPULASI):
        individu = "".join(random.choice(ALFABET) for _ in range(panjang))
        populasi.append(individu)


# ------------------------------------------------------
# 4. TAMPILKAN POPULASI
# ------------------------------------------------------
def tampilkan_populasi():
    if not populasi:
        print("\nBelum ada populasi. Jalankan menu 3 (Jalankan Algoritma Genetika) dulu.")
        return
    print(f"\n=== POPULASI GENERASI KE-{generasi_ke} ===")
    for i, ind in enumerate(populasi, start=1):
        print(f"Individu {i}: {ind}")


# ------------------------------------------------------
# 5. HITUNG & TAMPILKAN FITNESS
# Fitness_i = jumlah karakter cocok / panjang target
# ------------------------------------------------------
def hitung_fitness():
    global daftar_fitness
    daftar_fitness = []
    for individu in populasi:
        cocok = sum(1 for a, b in zip(individu, target_kata) if a == b)
        fit = cocok / len(target_kata)
        daftar_fitness.append(fit)


def hasil_fitness():
    if not daftar_fitness:
        print("\nBelum ada data fitness. Jalankan menu 3 dulu.")
        return
    print(f"\n=== HASIL FITNESS (target = '{target_kata}') ===")
    print(f"{'Individu':<10}{'Kromosom':<15}{'Huruf Benar':<15}{'Fitness':<10}")
    print("-" * 50)
    for i, (ind, fit) in enumerate(zip(populasi, daftar_fitness), start=1):
        benar = round(fit * len(target_kata))
        print(f"I{i:<9}{ind:<15}{benar:<15}{fit:<10.2f}")
    print(f"\nTotal Fitness = {sum(daftar_fitness):.2f}")


# ------------------------------------------------------
# 6. SELEKSI ROULETTE WHEEL
# ------------------------------------------------------
def seleksi_roulette():
    global probabilitas, kumulatif, induk_terpilih

    total_fitness = sum(daftar_fitness)
    if total_fitness == 0:
        # kalau semua fitness 0, pakai probabilitas seragam agar tidak error
        probabilitas = [1 / len(populasi)] * len(populasi)
    else:
        probabilitas = [f / total_fitness for f in daftar_fitness]

    kumulatif = []
    total = 0
    for p in probabilitas:
        total += p
        kumulatif.append(total)

    induk_terpilih = []
    for _ in range(UKURAN_POPULASI):
        r = random.random()
        for i, batas in enumerate(kumulatif):
            if r < batas:
                induk_terpilih.append(populasi[i])
                break
        else:
            induk_terpilih.append(populasi[-1])

    print(f"\n=== SELEKSI ROULETTE WHEEL ===")
    print(f"{'Individu':<10}{'Fitness':<10}{'Probabilitas':<15}{'Kumulatif':<10}")
    print("-" * 45)
    for i in range(len(populasi)):
        print(f"I{i+1:<9}{daftar_fitness[i]:<10.2f}{probabilitas[i]:<15.2f}{kumulatif[i]:<10.2f}")

    print("\nInduk (parent) yang terpilih:")
    for i, p in enumerate(induk_terpilih, start=1):
        print(f"Parent {i}: {p}")


# ------------------------------------------------------
# 7. CROSSOVER (one-point, pertukaran langsung)
# ------------------------------------------------------
def cross_over():
    global anak_hasil_cross

    if not induk_terpilih:
        print("\nBelum ada induk terpilih. Jalankan menu 6 (Seleksi Roulette) dulu.")
        return

    anak_hasil_cross = []
    panjang = len(target_kata)

    print(f"\n=== CROSSOVER (probCO = {PROB_CROSSOVER}) ===")
    for i in range(0, len(induk_terpilih) - 1, 2):
        p1 = induk_terpilih[i]
        p2 = induk_terpilih[i + 1]
        p = random.random()

        if p < PROB_CROSSOVER and panjang > 1:
            titik = random.randint(1, panjang - 1)
            anak1 = p1[:titik] + p2[titik:]
            anak2 = p2[:titik] + p1[titik:]
            print(f"Parent: {p1} x {p2} | p={p:.2f} < probCO -> Crossover di titik {titik}")
            print(f"  Anak 1: {anak1}")
            print(f"  Anak 2: {anak2}")
        else:
            anak1, anak2 = p1, p2
            print(f"Parent: {p1} x {p2} | p={p:.2f} >= probCO -> Tidak crossover (anak = induk)")

        anak_hasil_cross.append(anak1)
        anak_hasil_cross.append(anak2)

    # kalau jumlah induk ganjil, individu terakhir langsung lolos
    if len(induk_terpilih) % 2 == 1:
        anak_hasil_cross.append(induk_terpilih[-1])


# ------------------------------------------------------
# 8. MUTASI
# ------------------------------------------------------
def mutasi():
    global anak_hasil_mutasi

    if not anak_hasil_cross:
        print("\nBelum ada hasil crossover. Jalankan menu 7 (Cross Over) dulu.")
        return

    anak_hasil_mutasi = []
    print(f"\n=== MUTASI (probMut = {PROB_MUTASI} per gen/huruf) ===")

    for anak in anak_hasil_cross:
        asal = anak
        anak = list(anak)
        perubahan = []
        # setiap huruf (gen) dicek satu per satu, bukan cuma 1 posisi per individu
        for posisi in range(len(anak)):
            p = random.random()
            if p < PROB_MUTASI:
                huruf_lama = anak[posisi]
                anak[posisi] = random.choice(ALFABET)
                perubahan.append(f"posisi {posisi+1}: '{huruf_lama}'->'{anak[posisi]}' (p={p:.2f})")

        hasil = "".join(anak)
        if perubahan:
            print(f"Individu awal '{asal}' -> mutasi di {', '.join(perubahan)} | Hasil: {hasil}")
        else:
            print(f"Individu '{asal}' -> tidak ada gen yang dimutasi. Tetap: {hasil}")

        anak_hasil_mutasi.append(hasil)


# ------------------------------------------------------
# 9. GENERASI BARU (evaluasi populasi baru)
# ------------------------------------------------------
def generasi_baru():
    global populasi, generasi_ke

    if not anak_hasil_mutasi:
        print("\nBelum ada hasil mutasi. Jalankan menu 8 (Mutasi) dulu.")
        return

    # ELITISM: simpan individu terbaik dari generasi sebelumnya
    # agar hasil bagus tidak hilang begitu saja akibat crossover/mutasi acak.
    elit_individu = None
    elit_fitness = -1
    if populasi and daftar_fitness:
        idx_terbaik_lama = daftar_fitness.index(max(daftar_fitness))
        elit_individu = populasi[idx_terbaik_lama]
        elit_fitness = daftar_fitness[idx_terbaik_lama]

    populasi_baru = anak_hasil_mutasi[:UKURAN_POPULASI]

    if elit_individu is not None and elit_individu not in populasi_baru:
        populasi = populasi_baru
        hitung_fitness()
        idx_terlemah = daftar_fitness.index(min(daftar_fitness))
        if elit_fitness > daftar_fitness[idx_terlemah]:
            populasi_baru[idx_terlemah] = elit_individu
            print(f"\n(Elitisme) Individu terbaik generasi lalu '{elit_individu}' "
                  f"(fitness {elit_fitness:.2f}) dipertahankan, menggantikan individu terlemah.")

    populasi = populasi_baru
    generasi_ke += 1
    hitung_fitness()

    print(f"\n=== POPULASI GENERASI BARU (Generasi ke-{generasi_ke}) ===")
    hasil_fitness()

    terbaik_idx = daftar_fitness.index(max(daftar_fitness))
    print(f"\nIndividu terbaik: {populasi[terbaik_idx]} (fitness = {daftar_fitness[terbaik_idx]:.2f})")
    if populasi[terbaik_idx] == target_kata:
        print(">>> SOLUSI DITEMUKAN! Kata target berhasil dicocokkan. <<<")


# ------------------------------------------------------
# 3(utama). JALANKAN SELURUH SIKLUS ALGORITMA GENETIKA
# ------------------------------------------------------
def jalankan_algoritma_genetika():
    global target_kata, generasi_ke

    kata = input("Masukkan kata Toraja target (harus ada di kamus): ").strip().lower()
    cocok = [e for e in kamus if e["toraja"].lower() == kata]
    if not cocok:
        print("Kata tidak ada di kamus. Silakan cek menu 1 (Tampilkan Kamus).")
        return

    target_kata = kata
    generasi_ke = 0

    print(f"\n>>> Menjalankan GA untuk mencari kata target: '{target_kata}' <<<")

    inisialisasi_populasi()
    print("\nPopulasi awal (acak):")
    tampilkan_populasi()

    hitung_fitness()
    hasil_fitness()

    maks_generasi = 200
    while generasi_ke < maks_generasi:
        seleksi_roulette()
        cross_over()
        mutasi()
        generasi_baru()

        if target_kata in populasi:
            break

    if target_kata in populasi:
        print(f"\nSelesai! Kata '{target_kata}' ditemukan pada generasi ke-{generasi_ke}.")
    else:
        print(f"\nBatas {maks_generasi} generasi tercapai, solusi belum ditemukan (bisa dijalankan ulang).")


# ------------------------------------------------------
# MENU UTAMA
# ------------------------------------------------------
def menu():
    muat_kamus()
    while True:
        print("\n" + "=" * 40)
        print("=== Kamus Bahasa Daerah (Toraja) ===")
        print("=" * 40)
        print("1. Tampilkan Kamus")
        print("2. Cari Kata")
        print("3. Jalankan Algoritma Genetika")
        print("4. Tampilkan Populasi")
        print("5. Hasil Fitness")
        print("6. Seleksi Roulette")
        print("7. Cross Over")
        print("8. Mutasi")
        print("9. Generasi Baru")
        print("10. Keluar")

        pilihan = input("Pilih menu (1-10): ").strip()

        if pilihan == "1":
            tampilkan_kamus()
        elif pilihan == "2":
            cari_kata()
        elif pilihan == "3":
            jalankan_algoritma_genetika()
        elif pilihan == "4":
            tampilkan_populasi()
        elif pilihan == "5":
            hasil_fitness()
        elif pilihan == "6":
            if not populasi:
                print("\nJalankan menu 3 dulu untuk membuat populasi.")
            else:
                seleksi_roulette()
        elif pilihan == "7":
            cross_over()
        elif pilihan == "8":
            mutasi()
        elif pilihan == "9":
            generasi_baru()
        elif pilihan == "10":
            print("Terima kasih. Program selesai.")
            break
        else:
            print("Pilihan tidak valid, coba lagi.")


if __name__ == "__main__":
    menu()
