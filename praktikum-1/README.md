# Praktikum 1 (Subsekuens Naik Terpanjang)

Program menerima deret bilangan bulat dan menemukan satu *longest increasing subsequence* (LIS). Elemen terpilih mempertahankan urutan posisinya di deret asal. Setiap nilai terpilih harus lebih besar daripada nilai sebelumnya, sehingga nilai yang sama tidak memperpanjang LIS.

## Menjalankan

Dari folder ini, jalankan `python main.py` atau `py -3 main.py` di Windows. Gunakan Python 3.10 atau lebih baru dengan Tkinter.

1. Masukkan hingga 500 bilangan bulat. Gunakan koma, titik koma, spasi, atau baris baru sebagai pemisah. Pilihan **Contoh deret** menyediakan data siap pakai.
2. Klik **Hitung LIS** atau tekan **Ctrl+Enter**. Lihat panjang, nilai terpilih, dan grafik.
3. Tabel **Jejak per posisi** menampilkan panjang LIS yang berakhir pada setiap posisi, posisi pendahulunya, dan keanggotaan dalam solusi. Posisi dimulai dari 1. Klik **Salin hasil** untuk menyalin deret terpilih.

Sebagai contoh, deret `8, 2, 6, 3, 5, 7, 4, 9, 1, 10` menghasilkan LIS `2, 3, 5, 7, 9, 10` dengan panjang 6.

## Algoritma

`algorithm.py` menyimpan nilai ekor terkecil yang tersedia untuk setiap panjang subsekuens. Untuk setiap nilai baru, `bisect_left` menemukan ekor pertama yang nilainya sama dengan atau lebih besar dari nilai baru. Posisi tersebut menentukan panjang terbaik yang berakhir pada nilai baru. Jika tidak ada ekor yang memenuhi syarat tersebut, daftar ekor bertambah panjang.

Indeks pendahulu disimpan saat setiap elemen diproses. Program mengikuti rantai pendahulu dari ekor terpanjang, lalu membalik hasilnya untuk memperoleh urutan indeks yang benar. Waktu pencarian O(n log n) dan ruang tambahan O(n).
