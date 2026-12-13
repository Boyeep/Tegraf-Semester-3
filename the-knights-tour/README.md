# The Knight’s Tour

Program menghitung rute kuda yang mengunjungi setiap petak pada papan 8 × 8 tepat sekali. Posisi awal dapat dipilih dari seluruh 64 petak.

## Menjalankan

Dari folder ini, jalankan `python main.py` atau `py -3 main.py` di Windows. Gunakan Python 3.10 atau lebih baru dengan Tkinter.

1. Pilih petak awal dari daftar atau klik papan. Pada papan yang sedang fokus, gunakan tombol panah dan tekan **Enter** untuk memilih.
2. Pilih **Open tour** jika petak akhir tidak boleh terhubung ke petak awal dalam satu lompatan. Pilih **Closed tour** agar kuda bisa kembali ke petak awal dalam satu lompatan, ditandai garis putus-putus.
3. Rute lengkap langsung terlihat. Gunakan **Putar**, penggeser, atau tombol langkah untuk menelusuri rute. Kecepatan pemutaran dan nomor kunjungan bisa diatur.

## Algoritma

`algorithm.py` membentuk daftar tetangga untuk setiap petak berdasarkan delapan perpindahan kuda. Pencarian mengikuti aturan Warnsdorff dengan mengutamakan kandidat yang memiliki paling sedikit tetangga belum dikunjungi. Jika pilihan tersebut buntu, backtracking mengembalikan keadaan dan mencoba pilihan berikutnya.

Untuk closed tour, pencarian menyisakan calon petak akhir yang bersebelahan dengan petak awal menurut aturan gerak kuda. Pada langkah ke-64, program memeriksa syarat hubungan petak awal dan akhir untuk jenis tur yang dipilih. Warna emas menandai posisi saat ini dan garis putus-putus pada closed tour menunjukkan lompatan penutup.
