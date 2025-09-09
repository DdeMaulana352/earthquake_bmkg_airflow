# earthquake_bmkg_airflow

# petunjuk penggunaan

1. unduh astronomer cli
   * https://github.com/astronomer/astro-cli/releases

2. ekstrak lalu pindahkan aplikasi astro ke direktori paling utama yang biasanya anda gunakan sebagai lingkungan pengkodean, contoh saya mempunyai folder /code yang banyak berisi folder seperti folder misalnya ada /html, ada /css juga ada folder aplikasi website yang mana ketiga folder tersebut sering saya buka di vs code secara terpisah. karena folder /code merupakan tempat utama untuk pengkodean bagi saya maka saya menyimpan aplikasi di /code

   * contoh saya meletakkannya disini -->  C:\Users\zenbook\code\astro.exe

3. buka edit the system environment variables > klik environment variables > pada bagian system variables klik dua kali 'path' > klik new > lalu salin path dimana aplikasi astro berada, karena milik saya ada di /code, maka saya letakkan C:\Users\zenbook\code\ di baris baru
   
   * <img width="932" height="1011" alt="image" src="https://github.com/user-attachments/assets/d28729a5-9517-469f-8eb4-d8a2056fc6ce" />

4. klik ok

5. test di cmd dengan klik perintah 'astro', jika benar akan memunculkan selamat datang

   * <img width="2279" height="832" alt="image" src="https://github.com/user-attachments/assets/9ea3df6e-208c-4a26-b092-6b39933f287a" />
   
7. clone repositori setelah selesai buka melalui vscode > buka docker desktop > buka terminal ketikkan 'astro dev start'

   * Catatan
     anda harus mempunyai docker dan sudah mengaktifkan virtualisasi

8. setelah itu buat koneksi airflow di menu koneksi
   *

...
