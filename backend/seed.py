import bcrypt
from backend.database import SessionLocal, Base, engine
from backend.models import User, Material, SubChapter, Question, UserProgress

def seed_database():
    # Recreate tables
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # 1. Create Users
        student = User(
            username="siswa",
            password_hash=bcrypt.hashpw("siswa123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
            role="student"
        )
        teacher = User(
            username="guru",
            password_hash=bcrypt.hashpw("guru123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8'),
            role="teacher"
        )
        db.add_all([student, teacher])
        db.commit()
        db.refresh(student)
        db.refresh(teacher)

        # List of 7 Materials with Expanded Content
        materials_data = [
            {
                "title": "Dasar HTML & Struktur Web",
                "description": "Pelajari fondasi utama struktur halaman web menggunakan elemen semantik HTML5, form input, dan multimedia.",
                "order": 1,
                "subchapters": [
                    {
                        "title": "Tag & Semantik HTML5",
                        "content": """<h3>Tag & Semantik HTML5</h3>
<p>HTML5 memperkenalkan elemen semantik untuk mendefinisikan bagian-bagian halaman web dengan jelas. Di masa lalu, developer terbiasa membungkus seluruh halaman menggunakan tag non-semantik <code>&lt;div&gt;</code> yang tidak memiliki arti spesifik bagi mesin pencari (SEO) maupun teknologi pembaca layar (screen reader) bagi penyandang disabilitas.</p>
<p>Dengan elemen semantik, struktur dokumen menjadi teratur dan mudah diindeks:</p>
<ul>
  <li><strong>&lt;header&gt;:</strong> Menampung logo, nama situs, atau judul utama halaman/artikel.</li>
  <li><strong>&lt;nav&gt;:</strong> Kumpulan link navigasi utama untuk berpindah halaman.</li>
  <li><strong>&lt;main&gt;:</strong> Konten unik dan utama yang menjadi fokus utama halaman tersebut.</li>
  <li><strong>&lt;article&gt;:</strong> Bagian independen yang dapat berdiri sendiri (seperti artikel berita atau postingan blog).</li>
  <li><strong>&lt;section&gt;:</strong> Pengelompokan konten bertema sejenis.</li>
  <li><strong>&lt;footer&gt;:</strong> Berisi hak cipta, kontak, atau link sekunder di bagian bawah halaman.</li>
</ul>
<p><strong>Praktik Terbaik:</strong> Jangan gunakan tag <code>&lt;section&gt;</code> hanya untuk pembungkus layout CSS styling; gunakan <code>&lt;div&gt;</code> jika tujuan Anda murni untuk tata letak visual tanpa makna konten.</p>""",
                        "order": 1,
                        "questions": [
                            {"text": "Tag manakah yang digunakan untuk membuat judul utama pada halaman HTML?", "a": "<p>", "b": "<h1>", "c": "<a>", "d": "<div>", "correct": "B", "diff": 1, "weight": 1.0},
                            {"text": "Elemen HTML manakah yang digunakan untuk menandai bagian kaki halaman (footer) secara semantik?", "a": "<bottom>", "b": "<end>", "c": "<footer>", "d": "<section>", "correct": "C", "diff": 2, "weight": 2.0},
                            {"text": "Manakah dari elemen berikut yang merupakan elemen semantik murni dalam HTML5?", "a": "<div>", "b": "<span>", "c": "<article>", "d": "<b>", "correct": "C", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "Form & Input Kontrol",
                        "content": """<h3>Form & Input Kontrol</h3>
<p>Elemen formulir digunakan untuk menangkap input atau interaksi data dari pengguna sebelum dikirimkan ke server. Elemen ini diawali dengan tag <code>&lt;form&gt;</code> yang memiliki atribut penting seperti <code>action</code> (alamat tujuan pengiriman data) dan <code>method</code> (metode HTTP seperti GET atau POST).</p>
<p>Di dalam form, kita meletakkan berbagai macam elemen kontrol:</p>
<ul>
  <li><strong>&lt;input&gt;:</strong> Elemen serbaguna yang tipenya ditentukan oleh atribut <code>type</code> (misalnya: <code>text</code>, <code>password</code>, <code>email</code>, <code>number</code>, <code>radio</code>, <code>checkbox</code>).</li>
  <li><strong>&lt;select&gt; dan &lt;option&gt;:</strong> Membuat menu pilihan drop-down.</li>
  <li><strong>&lt;textarea&gt;:</strong> Kolom input teks multi-baris untuk ulasan atau pesan panjang.</li>
  <li><strong>&lt;button&gt;:</strong> Memicu pengiriman form (type='submit') atau mereset form (type='reset').</li>
</ul>
<p><strong>Pentingnya Atribut Name:</strong> Setiap input wajib memiliki atribut <code>name</code>. Atribut ini bertindak sebagai kunci (key) data saat dikirim ke server. Tanpa atribut <code>name</code>, nilai input tidak akan terkirim.</p>""",
                        "order": 2,
                        "questions": [
                            {"text": "Tag mana yang digunakan untuk membuat form input teks dasar di HTML?", "a": "<input>", "b": "<text>", "c": "<form>", "d": "<button>", "correct": "A", "diff": 1, "weight": 1.0},
                            {"text": "Properti/atribut mana yang digunakan untuk mengelompokkan beberapa radio button agar hanya satu yang bisa dipilih?", "a": "id", "b": "name", "c": "class", "d": "group", "correct": "B", "diff": 2, "weight": 2.0},
                            {"text": "Bagaimana cara membuat input field yang hanya menerima angka dan harus diisi sebelum form dikirim?", "a": "<input type='text' required>", "b": "<input type='number'>", "c": "<input type='number' required>", "d": "<input type='integer'>", "correct": "C", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "Multimedia & Link Navigasi",
                        "content": """<h3>Multimedia & Link Navigasi</h3>
<p>Menghubungkan halaman web dan menyajikan konten kaya media (gambar, audio, video) adalah kunci dari pengalaman web modern.</p>
<ul>
  <li><strong>Anchor Tag &lt;a&gt;:</strong> Digunakan untuk hyperlink. Atribut <code>href</code> menyimpan alamat tujuan (URL internal maupun eksternal). Atribut <code>target="_blank"</code> menginstruksikan browser untuk membuka tautan tersebut di tab baru.</li>
  <li><strong>Image Tag &lt;img&gt;:</strong> Menampilkan gambar di layar. Bersifat <em>self-closing</em> (tidak butuh tag penutup). Menggunakan atribut <code>src</code> untuk memuat file gambar, dan wajib menyertakan atribut <code>alt</code> (alternative text) untuk deskripsi gambar jika gagal dimuat atau dibaca oleh teknologi pembantu.</li>
  <li><strong>Video & Audio:</strong> HTML5 memperkenalkan tag <code>&lt;video&gt;</code> dan <code>&lt;audio&gt;</code> dengan atribut <code>controls</code> untuk memutar media secara native tanpa plugin pihak ketiga seperti Flash.</li>
</ul>
<p><strong>Praktik Baik:</strong> Selalu berikan nilai <code>alt</code> yang deskriptif pada gambar, hindari nilai kosong atau generic seperti "gambar.jpg" karena buruk bagi SEO dan aksesibilitas.</p>""",
                        "order": 3,
                        "questions": [
                            {"text": "Atribut mana yang digunakan untuk menentukan alamat URL tujuan pada tag anchor <a>?", "a": "href", "b": "src", "c": "link", "d": "target", "correct": "A", "diff": 1, "weight": 1.0},
                            {"text": "Atribut apa yang harus ditambahkan pada tag <img> untuk menampilkan teks alternatif jika gambar gagal dimuat?", "a": "title", "b": "alt", "c": "src", "d": "description", "correct": "B", "diff": 2, "weight": 2.0},
                            {"text": "Manakah atribut & nilai yang benar untuk membuka tautan di tab browser baru secara otomatis?", "a": "target='_new'", "b": "target='tab'", "c": "target='_self'", "d": "target='_blank'", "correct": "D", "diff": 3, "weight": 3.0}
                        ]
                    }
                ]
            },
            {
                "title": "Styling & Layout CSS Modern",
                "description": "Mendesain halaman web responsif dengan Flexbox, CSS Grid, dan aturan Media Queries.",
                "order": 2,
                "subchapters": [
                    {
                        "title": "Flexbox Layout",
                        "content": """<h3>Flexbox Layout</h3>
<p>CSS Flexible Box Layout (Flexbox) adalah modul tata letak satu dimensi yang dirancang untuk menyelaraskan dan mendistribusikan ruang antar item dalam kontainer secara efisien, bahkan ketika ukurannya tidak diketahui atau dinamis.</p>
<p>Konsep utama Flexbox meliputi:</p>
<ul>
  <li><strong>Flex Container:</strong> Area luar yang diaktifkan dengan menuliskan <code>display: flex;</code> atau <code>display: inline-flex;</code> pada stylesheet.</li>
  <li><strong>Sumbu Utama (Main Axis):</strong> Arah orientasi item flex yang diatur lewat <code>flex-direction</code> (row untuk horizontal, column untuk vertikal). Perataan di sumbu utama diatur oleh properti <code>justify-content</code>.</li>
  <li><strong>Sumbu Silang (Cross Axis):</strong> Sumbu tegak lurus dari sumbu utama. Perataan di sepanjang sumbu silang diatur oleh <code>align-items</code>.</li>
  <li><strong>Flex Grow:</strong> Properti pada item flex untuk mengatur seberapa banyak item tersebut tumbuh mengambil ruang sisa dibanding item lainnya.</li>
</ul>""",
                        "order": 1,
                        "questions": [
                            {"text": "Properti CSS mana yang digunakan untuk mengaktifkan kontainer Flexbox?", "a": "display: flex", "b": "layout: flex", "c": "position: flex", "d": "display: block-flex", "correct": "A", "diff": 1, "weight": 1.0},
                            {"text": "Properti mana yang digunakan untuk mengatur perataan elemen di sepanjang sumbu utama (main axis) pada Flexbox?", "a": "align-items", "b": "justify-content", "c": "align-content", "d": "flex-direction", "correct": "B", "diff": 2, "weight": 2.0},
                            {"text": "Properti flex-grow bernilai 2 pada suatu elemen berarti...", "a": "Elemen tersebut berukuran 2 kali lipat dari aslinya", "b": "Lebar elemen diatur menjadi 200px", "c": "Elemen tumbuh mengisi sisa ruang 2 kali lebih banyak dibanding elemen ber-flex-grow 1", "d": "Tinggi elemen bertambah 2%", "correct": "C", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "CSS Grid Layout",
                        "content": """<h3>CSS Grid Layout</h3>
<p>CSS Grid Layout memperkenalkan model layout dua dimensi untuk CSS. Ini berarti Grid dapat menangani kolom (columns) dan baris (rows) secara bersamaan, berbeda dengan Flexbox yang berfokus satu dimensi saja.</p>
<p>Istilah penting dalam CSS Grid:</p>
<ul>
  <li><strong>Grid Container:</strong> Dibuat dengan <code>display: grid;</code>.</li>
  <li><strong>Grid Columns & Rows:</strong> Ditentukan menggunakan <code>grid-template-columns</code> dan <code>grid-template-rows</code>. Satuan <code>fr</code> (fractional unit) membagi kolom berdasarkan rasio porsi ruang kosong.</li>
  <li><strong>Grid Area:</strong> Menggabungkan beberapa kolom atau baris menggunakan properti <code>grid-column-start</code>/<code>end</code> atau disingkat <code>grid-column: 1 / 3;</code>.</li>
  <li><strong>Gap:</strong> Mengatur jarak pemisah antarkolom atau baris secara praktis (misal: <code>gap: 20px;</code>).</li>
</ul>""",
                        "order": 2,
                        "questions": [
                            {"text": "Properti CSS mana yang digunakan untuk mengaktifkan Grid Layout?", "a": "display: grid", "b": "layout: grid", "c": "grid: active", "d": "display: table-grid", "correct": "A", "diff": 1, "weight": 1.0},
                            {"text": "Bagaimana cara membuat grid dengan 3 kolom dengan lebar yang sama menggunakan unit fraction?", "a": "grid-template-columns: 33% 33% 33%", "b": "grid-template-columns: repeat(3, 1fr)", "c": "grid-columns: 3fr", "d": "grid-template-columns: 3fr", "correct": "B", "diff": 2, "weight": 2.0},
                            {"text": "Properti mana yang menggabungkan jarak antar baris (row-gap) dan antar kolom (column-gap)?", "a": "margin", "b": "padding", "c": "gap", "d": "spacing", "correct": "C", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "Desain Responsif & Media Queries",
                        "content": """<h3>Desain Responsif & Media Queries</h3>
<p>Responsive Web Design (RWD) adalah pendekatan desain web yang membuat halaman web merender dengan baik pada berbagai perangkat atau ukuran layar.</p>
<p>Pilar penting RWD meliputi:</p>
<ul>
  <li><strong>Meta Viewport:</strong> Tag HTML wajib <code>&lt;meta name="viewport" content="width=device-width, initial-scale=1.0"&gt;</code> untuk menyamakan skala piksel layar browser dengan piksel fisik perangkat.</li>
  <li><strong>Media Queries:</strong> Blok aturan CSS yang dieksekusi hanya jika kondisi layar terpenuhi. Ditulis dengan sintaks <code>@media (max-width: 768px) { ... }</code>.</li>
  <li><strong>Fluida Grid & Gambar:</strong> Menggunakan persentase (<code>%</code>) atau unit relatif (<code>em</code>, <code>rem</code>, <code>vw</code>) daripada piksel statis agar elemen dapat menyusut secara fleksibel.</li>
</ul>
<p><strong>Mobile-First Design:</strong> Menulis kode default CSS untuk layar ponsel terkecil tanpa media query, lalu menggunakan aturan <code>@media (min-width: ...)</code> untuk menambahkan gaya khusus layar tablet dan desktop secara bertahap.</p>""",
                        "order": 3,
                        "questions": [
                            {"text": "Simbol CSS mana yang menandai dimulainya aturan Media Query?", "a": "@media", "b": "#media", "c": ".media", "d": "$media", "correct": "A", "diff": 1, "weight": 1.0},
                            {"text": "Manakah media query yang menargetkan layar dengan lebar maksimal 768 piksel?", "a": "@media (min-width: 768px)", "b": "@media (max-width: 768px)", "c": "@media (width == 768px)", "d": "@media (device-width: 768px)", "correct": "B", "diff": 2, "weight": 2.0},
                            {"text": "Konsep Mobile-First Design berarti...", "a": "Menulis style dasar untuk layar kecil terlebih dahulu, lalu min-width media query untuk layar besar", "b": "Aplikasi dibuat hanya untuk smartphone", "c": "Menyembunyikan menu di desktop dan menampilkannya di mobile", "d": "Menerapkan style desktop dan mengecilkannya menggunakan max-width", "correct": "A", "diff": 3, "weight": 3.0}
                        ]
                    }
                ]
            },
            {
                "title": "Pemrograman JavaScript Dasar",
                "description": "Memahami logika dasar pemrograman dengan variabel, tipe data, kondisional, fungsi, dan array.",
                "order": 3,
                "subchapters": [
                    {
                        "title": "Variabel & Tipe Data",
                        "content": """<h3>Variabel & Tipe Data</h3>
<p>JavaScript adalah bahasa pemrograman dinamis untuk web. Variabel digunakan untuk menyimpan informasi atau nilai di memori komputer.</p>
<p>Di JavaScript modern (ES6+), deklarasi variabel menggunakan tiga kata kunci:</p>
<ul>
  <li><strong>const:</strong> Mendeklarasikan variabel konstan. Nilainya wajib diisi saat deklarasi dan tidak dapat diubah (reassigned) sepanjang alur program berjalan.</li>
  <li><strong>let:</strong> Mendeklarasikan variabel dengan block scope. Nilainya dapat diubah di kemudian hari.</li>
  <li><strong>var:</strong> Deklarasi versi lama dengan scope fungsi. Rentan terhadap bug karena tidak mematuhi batasan blok kurung kurawal.</li>
</ul>
<p><strong>Tipe Data:</strong> JavaScript memiliki tipe data primitif seperti <code>String</code>, <code>Number</code>, <code>Boolean</code> (true/false), <code>Null</code> (kosong sengaja), dan <code>Undefined</code> (belum didefinisikan nilainya). Gunakan operator <code>typeof</code> untuk memeriksa jenis data.</p>""",
                        "order": 1,
                        "questions": [
                            {"text": "Kata kunci deklarasi variabel mana yang nilainya tidak dapat ditugaskan kembali (konstan)?", "a": "var", "b": "let", "c": "const", "d": "def", "correct": "C", "diff": 1, "weight": 1.0},
                            {"text": "Apa hasil dari operasi typeof null di JavaScript?", "a": "'null'", "b": "'undefined'", "c": "'object'", "d": "'number'", "correct": "C", "diff": 2, "weight": 2.0},
                            {"text": "Apa hasil dari typeof NaN (Not a Number) di JavaScript?", "a": "'number'", "b": "'NaN'", "c": "'undefined'", "d": "'object'", "correct": "A", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "Struktur Kontrol Kondisional",
                        "content": """<h3>Struktur Kontrol Kondisional</h3>
<p>Logika program bercabang diatur menggunakan kondisional. Kondisional mengevaluasi ekspresi boolean (benar atau salah) sebelum mengeksekusi blok kode tertentu.</p>
<ul>
  <li><strong>If, Else If, Else:</strong> Digunakan untuk percabangan logis.</li>
  <li><strong>Operator Pembanding:</strong> Membandingkan nilai. Operator <code>==</code> membandingkan nilai saja (longgar/coercion), sedangkan <code>===</code> membandingkan nilai dan tipe data secara ketat (strict equality).</li>
  <li><strong>Operator Logika:</strong> Menggabungkan beberapa kondisi: <code>&&</code> (DAN - semua harus benar), <code>||</code> (ATAU - salah satu benar), dan <code>!</code> (TIDAK - membalikkan nilai boolean).</li>
</ul>
<p><strong>Praktik Terbaik:</strong> Selalu gunakan <code>===</code> daripada <code>==</code> untuk menghindari bug tipe data otomatis (misal: string '0' sama dengan angka 0 pada <code>==</code>).</p>""",
                        "order": 2,
                        "questions": [
                            {"text": "Struktur kondisional dasar di JavaScript menggunakan kata kunci...", "a": "select", "b": "switch-case", "c": "if-else", "d": "loop-if", "correct": "C", "diff": 1, "weight": 1.0},
                            {"text": "Operator logika mana yang merepresentasikan logika DAN (AND) di JavaScript?", "a": "||", "b": "&&", "c": "!", "d": "and", "correct": "B", "diff": 2, "weight": 2.0},
                            {"text": "Apa perbedaan antara operator == dan === di JavaScript?", "a": "=== mengecek nilai dan tipe data, sedangkan == hanya mengecek nilai", "b": "=== hanya mengecek tipe data saja", "c": "== mengecek nilai dan tipe data, sedangkan === hanya mengecek nilai", "d": "Tidak ada perbedaan antara keduanya", "correct": "A", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "Fungsi & Array",
                        "content": """<h3>Fungsi & Array</h3>
<p>Fungsi (functions) adalah sekumpulan instruksi terorganisir untuk melakukan tugas tertentu, yang dapat dijalankan berulang kali.</p>
<p><strong>Arrow Functions (ES6):</strong> Sintaks ringkas untuk menulis fungsi menggunakan simbol panah: <code>const namaFungsi = () => { ... }</code>.</p>
<p><strong>Array:</strong> Struktur data untuk menyimpan kumpulan nilai dalam indeks terurut (dimulai dari indeks 0). Properti <code>length</code> mencatat jumlah elemen di dalamnya.</p>
<p>Metode manipulasi array yang populer:</p>
<ul>
  <li><code>push()</code>: Menambahkan elemen baru ke bagian akhir array.</li>
  <li><code>pop()</code>: Menghapus elemen terakhir dari array.</li>
  <li><code>filter()</code>: Menyaring elemen array yang memenuhi kondisi tertentu dan mengembalikannya dalam bentuk array baru.</li>
</ul>""",
                        "order": 3,
                        "questions": [
                            {"text": "Metode array mana yang digunakan untuk menambahkan elemen baru di akhir array?", "a": "push()", "b": "pop()", "c": "shift()", "d": "unshift()", "correct": "A", "diff": 1, "weight": 1.0},
                            {"text": "Bagaimana cara mendeklarasikan arrow function sederhana di ES6?", "a": "function myFunc() {}", "b": "const myFunc = () => {}", "c": "const myFunc = function() {}", "d": "myFunc() => {}", "correct": "B", "diff": 2, "weight": 2.0},
                            {"text": "Metode array manakah yang digunakan untuk menyaring elemen array berdasarkan kondisi tertentu dan menghasilkan array baru?", "a": "map()", "b": "reduce()", "c": "filter()", "d": "forEach()", "correct": "C", "diff": 3, "weight": 3.0}
                        ]
                    }
                ]
            },
            {
                "title": "Manipulasi DOM & Event Handling",
                "description": "Menghubungkan JavaScript dengan dokumen HTML untuk mengubah konten dan menangkap event interaksi pengguna.",
                "order": 4,
                "subchapters": [
                    {
                        "title": "Seleksi Elemen DOM",
                        "content": """<h3>Seleksi Elemen DOM</h3>
<p>DOM (Document Object Model) memetakan halaman HTML sebagai pohon objek di memori. JavaScript dapat mengubah elemen HTML hanya setelah berhasil memilihnya.</p>
<p>Metode penyeleksian elemen DOM bawaan JavaScript meliputi:</p>
<ul>
  <li><code>document.getElementById("id")</code>: Memilih satu elemen unik berdasarkan atribut ID-nya.</li>
  <li><code>document.querySelector(".class")</code>: Memilih elemen pertama yang cocok dengan CSS selector yang diberikan.</li>
  <li><code>document.getElementsByClassName("class")</code>: Memilih semua elemen yang memiliki class tertentu. Metode ini mengembalikan <code>HTMLCollection</code> (koleksi objek mirip array, namun tidak memiliki metode bawaan array seperti map atau filter).</li>
  <li><code>document.querySelectorAll(".class")</code>: Memilih seluruh elemen yang cocok dengan CSS selector dan mengembalikannya sebagai <code>NodeList</code>.</li>
</ul>""",
                        "order": 1,
                        "questions": [
                            {"text": "Metode mana yang digunakan untuk memilih elemen berdasarkan ID uniknya?", "a": "document.getElementsByTagName()", "b": "document.getElementById()", "c": "document.querySelector()", "d": "document.getElementsByClassName()", "correct": "B", "diff": 1, "weight": 1.0},
                            {"text": "Metode mana yang paling fleksibel untuk memilih satu elemen pertama menggunakan CSS selector di JS?", "a": "document.getElementById()", "b": "document.querySelectorAll()", "c": "document.querySelector()", "d": "document.getElementBySelector()", "correct": "C", "diff": 2, "weight": 2.0},
                            {"text": "Apa tipe data/koleksi objek yang dikembalikan oleh metode document.getElementsByClassName()?", "a": "HTMLCollection", "b": "Array murni", "c": "NodeList", "d": "String JSON", "correct": "A", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "Modifikasi Elemen & Class",
                        "content": """<h3>Modifikasi Elemen & Class</h3>
<p>Setelah elemen DOM diseleksi, kita dapat memodifikasi isi teks, tag, atribut, maupun class CSS-nya secara dinamis.</p>
<ul>
  <li><strong>Mengubah Teks:</strong> Gunakan properti <code>textContent</code> untuk menyisipkan teks biasa secara aman. Gunakan <code>innerHTML</code> jika ingin menyisipkan teks beserta tag HTML baru (hati-hati terhadap celah keamanan XSS).</li>
  <li><strong>Mengubah Class CSS:</strong> Hindari menulis style inline secara langsung (seperti <code>el.style.color = "red"</code>). Lebih baik gunakan properti <code>classList</code> untuk menambahkan, menghapus, atau men-toggle class CSS yang sudah didefinisikan di stylesheet (misalnya: <code>el.classList.add("active")</code>).</li>
  <li><strong>Membuat Elemen Baru:</strong> Gunakan <code>document.createElement("tag")</code> untuk membuat elemen baru di memori, lalu gunakan <code>appendChild()</code> atau <code>insertBefore()</code> untuk menambahkannya ke struktur DOM aktif.</li>
</ul>""",
                        "order": 2,
                        "questions": [
                            {"text": "Properti mana yang digunakan untuk mengubah konten teks saja di dalam elemen DOM secara aman?", "a": "value", "b": "innerHTML", "c": "textContent", "d": "text", "correct": "C", "diff": 1, "weight": 1.0},
                            {"text": "Bagaimana cara menambahkan class baru 'active' pada suatu elemen DOM yang disimpan dalam variabel 'el'?", "a": "el.class = 'active'", "b": "el.classList.add('active')", "c": "el.classList.set('active')", "d": "el.className.insert('active')", "correct": "B", "diff": 2, "weight": 2.0},
                            {"text": "Bagaimana cara membuat elemen <div> baru di memori sebelum ditambahkan ke dalam dokumen DOM?", "a": "document.createElement('div')", "b": "document.newElement('div')", "c": "new HTMLDivElement()", "d": "document.create('div')", "correct": "A", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "Menangani Event & Event Bubbling",
                        "content": """<h3>Menangani Event & Event Bubbling</h3>
<p>Event adalah sinyal interaksi pengguna seperti klik mouse, penekanan keyboard, atau submit formulir.</p>
<p>Langkah terbaik mendengarkan event adalah menggunakan metode <code>addEventListener()</code>:</p>
<pre><code>element.addEventListener("click", (event) => {
  // kode respon interaksi
});</code></pre>
<p><strong>Mencegah Perilaku Bawaan:</strong> Gunakan <code>event.preventDefault()</code> untuk membatalkan aksi default browser, contohnya menahan form agar tidak reload saat disubmit.</p>
<p><strong>Event Bubbling:</strong> Saat event terjadi pada suatu elemen, event tersebut akan merambat naik ke elemen induknya (parent) hingga ke objek document. Untuk menghentikan perambatan ini agar elemen induk tidak ikut terpicu, panggil <code>event.stopPropagation()</code>.</p>""",
                        "order": 3,
                        "questions": [
                            {"text": "Metode mana yang digunakan untuk mendengarkan event klik atau input pada elemen?", "a": "listenEvent()", "b": "addEventListener()", "c": "attachOnClick()", "d": "onEvent()", "correct": "B", "diff": 1, "weight": 1.0},
                            {"text": "Bagaimana cara menghentikan aksi bawaan (seperti reload) dari sebuah form submit di event handler?", "a": "event.stop()", "b": "event.stopPropagation()", "c": "event.preventDefault()", "d": "return false", "correct": "C", "diff": 2, "weight": 2.0},
                            {"text": "Metode mana yang digunakan untuk menghentikan penyebaran event (event bubbling) ke elemen induk?", "a": "event.stopPropagation()", "b": "event.preventDefault()", "c": "event.stopPropagationOnly()", "d": "event.cancelBubbleOnly()", "correct": "A", "diff": 3, "weight": 3.0}
                        ]
                    }
                ]
            },
            {
                "title": "JavaScript Modern & Asinkron",
                "description": "Menguasai sintaksis ES6+ terbaru, teknik asinkron dengan Promise, Fetch API, dan Async/Await.",
                "order": 5,
                "subchapters": [
                    {
                        "title": "Sintaksis ES6+",
                        "content": """<h3>Sintaksis ES6+</h3>
<p>ECMAScript 6 (ES6) dirilis pada tahun 2015 dan menghadirkan pembaruan besar yang membuat penulisan kode JavaScript menjadi lebih efisien, bersih, dan modern.</p>
<p>Fitur ES6+ yang wajib dikuasai meliputi:</p>
<ul>
  <li><strong>Template Literals:</strong> Penulisan string menggunakan backtick (<code>`</code>) yang mendukung interpolasi variabel secara langsung menggunakan ekspresi <code>${variabel}</code> dan mendukung penulisan teks multi-baris secara natural.</li>
  <li><strong>Destructuring Assignment:</strong> Cara cepat mengekstrak data dari array atau properti objek langsung ke dalam variabel terpisah. Contoh: <code>const { username, email } = user;</code>.</li>
  <li><strong>Spread Operator (...):</strong> Digunakan untuk membongkar isi array atau objek, sangat berguna untuk menduplikasi atau menggabungkan objek dengan ringkas.</li>
</ul>""",
                        "order": 1,
                        "questions": [
                            {"text": "Bagaimana cara menulis template literal yang mendukung interpolasi variabel di JavaScript?", "a": "'Hello ${name}'", "b": "`Hello ${name}`", "c": '\"Hello ${name}\"', "d": "Hello + name", "correct": "B", "diff": 1, "weight": 1.0},
                            {"text": "Teknik/operator mana yang digunakan untuk menyalin semua properti objek A ke objek B secara singkat di ES6?", "a": "Assignment (=)", "b": "Metode Object.copy()", "c": "Spread operator (...)", "d": "Rest parameter (...)", "correct": "C", "diff": 2, "weight": 2.0},
                            {"text": "Apa output dari baris kode berikut: const { name, age } = { name: 'Budi', age: 20 }; console.log(name, age);?", "a": "Budi 20", "b": "name age", "c": "undefined undefined", "d": "{ name: 'Budi', age: 20 }", "correct": "A", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "Promise & Fetch API",
                        "content": """<h3>Promise & Fetch API</h3>
<p>Operasi asinkron (asynchronous) memungkinkan program menjalankan tugas berat di latar belakang (seperti mengunduh data dari internet) tanpa membekukan antarmuka pengguna.</p>
<ul>
  <li><strong>Promise:</strong> Objek yang mewakili status akhir (berhasil atau gagal) dari suatu operasi asinkron. Memiliki 3 status: Pending (sedang berjalan), Fulfilled (berhasil diselesaikan), dan Rejected (gagal).</li>
  <li><strong>Callbacks (.then & .catch):</strong> Kita menggunakan <code>.then()</code> untuk mengeksekusi kode jika Promise sukses (resolved), dan <code>.catch()</code> untuk menangani error jika gagal (rejected).</li>
  <li><strong>Fetch API:</strong> Fungsi modern untuk mengirim permintaan HTTP (AJAX) ke server berbasis Promise. Contoh:
    <pre><code>fetch("https://api.com/data")
  .then(response => response.json())
  .then(data => console.log(data))
  .catch(error => console.error(error));</code></pre>
  </li>
</ul>""",
                        "order": 2,
                        "questions": [
                            {"text": "Fungsi bawaan browser modern manakah yang digunakan untuk mengirim permintaan HTTP (AJAX) berbasis Promise?", "a": "xmlHttpRequest()", "b": "ajax()", "c": "fetch()", "d": "http.get()", "correct": "C", "diff": 1, "weight": 1.0},
                            {"text": "Metode Promise manakah yang dijalankan saat operasi asinkron berhasil diselesaikan (resolved)?", "a": "catch()", "b": "then()", "c": "finally()", "d": "resolve()", "correct": "B", "diff": 2, "weight": 2.0},
                            {"text": "Apa fungsi utama dari Promise.all()?", "a": "Menjalankan beberapa Promise secara paralel dan menunggu semuanya selesai", "b": "Membuat satu Promise berjalan berkali-kali", "c": "Mengubah kode asinkron menjadi sinkron", "d": "Menghapus semua Promise yang sedang berjalan", "correct": "A", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "Async/Await & Penanganan Error",
                        "content": """<h3>Async/Await & Penanganan Error</h3>
<p>Sintaksis <code>async/await</code> adalah cara modern untuk menulis kode asinkron agar terlihat dan berperilaku mirip seperti kode sinkron, sehingga jauh lebih mudah dibaca dan dikelola.</p>
<ul>
  <li><strong>async keyword:</strong> Diletakkan sebelum definisi fungsi. Fungsi yang berlabel <code>async</code> akan otomatis mengembalikan objek Promise.</li>
  <li><strong>await keyword:</strong> Hanya dapat digunakan di dalam fungsi <code>async</code>. Ini akan menghentikan eksekusi kode di baris tersebut sementara waktu hingga Promise selesai diproses.</li>
  <li><strong>Try-Catch:</strong> Digunakan untuk menangani penolakan (rejection) atau kegagalan Promise di dalam blok async secara bersih.
    <pre><code>async function loadData() {
  try {
    const res = await fetch("url");
    const data = await res.json();
    console.log(data);
  } catch (error) {
    console.error("Gagal memuat:", error);
  }
}</code></pre>
  </li>
</ul>""",
                        "order": 3,
                        "questions": [
                            {"text": "Kata kunci mana yang diletakkan sebelum definisi fungsi untuk menandakan fungsi asinkron?", "a": "await", "b": "async", "c": "promise", "d": "asynchronus", "correct": "B", "diff": 1, "weight": 1.0},
                            {"text": "Blok kontrol mana yang digunakan untuk menangkap error dalam operasi async/await?", "a": "if-else", "b": "switch-case", "c": "try-catch", "d": "throw-error", "correct": "C", "diff": 2, "weight": 2.0},
                            {"text": "Mengapa kita menggunakan kata kunci 'await' di dalam fungsi asinkron?", "a": "Untuk menunda eksekusi baris berikutnya hingga Promise tersebut selesai (resolved/rejected)", "b": "Untuk mempercepat jalannya Promise", "c": "Untuk membuat variabel baru secara otomatis", "d": "Untuk menangkap error dari server", "correct": "A", "diff": 3, "weight": 3.0}
                        ]
                    }
                ]
            },
            {
                "title": "Version Control dengan Git",
                "description": "Mengatur riwayat perubahan kode sumber secara kolaboratif menggunakan Git repository.",
                "order": 6,
                "subchapters": [
                    {
                        "title": "Konsep Git & Repository",
                        "content": """<h3>Konsep Git & Repository</h3>
<p>Git adalah sistem kontrol versi terdistribusi (Distributed Version Control System) untuk melacak riwayat perubahan berkas kode selama proses pengembangan perangkat lunak.</p>
<ul>
  <li><strong>Repository (Repo):</strong> Ruang penyimpanan tempat Git melacak berkas dan seluruh riwayat komit proyek Anda.</li>
  <li><strong>git init:</strong> Perintah untuk menginisialisasi folder aktif lokal saat ini menjadi repositori Git lokal baru.</li>
  <li><strong>git clone:</strong> Menyalin repositori Git yang berada di server jarak jauh (remote host seperti GitHub atau GitLab) ke penyimpanan lokal komputer Anda.</li>
  <li><strong>.gitignore:</strong> Berkas teks konfigurasi untuk mendaftarkan nama berkas atau direktori yang harus diabaikan oleh Git agar tidak sengaja diunggah (contoh: <code>node_modules/</code>, berkas database rahasia, atau berkas konfigurasi lokal).</li>
</ul>""",
                        "order": 1,
                        "questions": [
                            {"text": "Perintah Git mana yang digunakan untuk menginisialisasi repositori Git baru di direktori saat ini?", "a": "git init", "b": "git create", "c": "git clone", "d": "git setup", "correct": "A", "diff": 1, "weight": 1.0},
                            {"text": "Bagaimana cara menyalin repositori Git jarak jauh (remote repository) ke komputer lokal?", "a": "git download <url>", "b": "git clone <url>", "c": "git copy <url>", "d": "git import <url>", "correct": "B", "diff": 2, "weight": 2.0},
                            {"text": "File khusus manakah yang digunakan untuk mengabaikan file tertentu agar tidak dilacak oleh Git?", "a": ".gitignore", "b": ".gitconfig", "c": ".gitkeep", "d": "exclude.txt", "correct": "A", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "Commit & History Git",
                        "content": """<h3>Commit & History Git</h3>
<p>Git merekam riwayat perubahan kode secara bertahap melalui alur kerja tiga area utama:</p>
<ol>
  <li><strong>Working Directory:</strong> Area perubahan aktif tempat developer memodifikasi berkas kode.</li>
  <li><strong>Staging Area:</strong> Tempat mengumpulkan berkas perubahan terpilih sebelum dikunci. Perintah: <code>git add nama_berkas</code> (atau <code>git add .</code> untuk seluruh berkas).</li>
  <li><strong>Commit Area:</strong> Mengunci perubahan secara permanen ke dalam basis data Git sebagai catatan riwayat versi. Perintah: <code>git commit -m "deskripsi perubahan"</code>.</li>
</ol>
<p><strong>git log:</strong> Perintah untuk menampilkan daftar riwayat commit sebelumnya secara urut waktu. Gunakan opsi tambahan <code>git log --oneline</code> untuk menyederhanakan riwayat dalam format ringkas satu baris per commit.</p>""",
                        "order": 2,
                        "questions": [
                            {"text": "Perintah Git mana yang digunakan untuk merekam perubahan yang telah disimpan di staging area ke dalam history?", "a": "git save", "b": "git commit -m 'pesan'", "c": "git add", "d": "git push", "correct": "B", "diff": 1, "weight": 1.0},
                            {"text": "Perintah mana yang memindahkan perubahan dari direktori kerja (working directory) ke staging area?", "a": "git commit", "b": "git push", "c": "git add .", "d": "git status", "correct": "C", "diff": 2, "weight": 2.0},
                            {"text": "Bagaimana cara melihat riwayat commit Git secara ringkas satu baris?", "a": "git history", "b": "git log --oneline", "c": "git show", "d": "git list --short", "correct": "B", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "Percabangan & Merge",
                        "content": """<h3>Percabangan & Merge</h3>
<p>Percabangan (Branching) adalah salah satu fitur terkuat Git yang memungkinkan developer bekerja secara paralel pada fitur yang berbeda tanpa saling merusak kode satu sama lain.</p>
<ul>
  <li><strong>Branch:</strong> Jalur independen pengembangan kode. Jalur default utama biasanya bernama <code>main</code> atau <code>master</code>.</li>
  <li><strong>git checkout -b nama_branch:</strong> Perintah membuat branch baru sekaligus berpindah masuk ke dalamnya.</li>
  <li><strong>git merge:</strong> Menggabungkan riwayat perubahan dari branch lain ke branch aktif saat ini.</li>
  <li><strong>Merge Conflict:</strong> Terjadi ketika developer memodifikasi baris kode yang sama pada file yang sama di dua branch berbeda secara bersamaan. Git akan menangguhkan penggabungan otomatis dan menuntut developer untuk meninjau serta menyelesaikannya secara manual.</li>
</ul>""",
                        "order": 3,
                        "questions": [
                            {"text": "Perintah Git mana yang digunakan untuk berpindah ke branch lain?", "a": "git move <branch>", "b": "git checkout <branch>", "c": "git branch <branch>", "d": "git switch-to <branch>", "correct": "B", "diff": 1, "weight": 1.0},
                            {"text": "Bagaimana cara membuat branch baru bernama 'feature-login' dan langsung berpindah ke branch tersebut?", "a": "git branch feature-login", "b": "git checkout feature-login", "c": "git checkout -b feature-login", "d": "git create-branch feature-login", "correct": "C", "diff": 2, "weight": 2.0},
                            {"text": "Apa yang terjadi jika terjadi konflik saat menggabungkan (merge) dua branch?", "a": "Git menunda proses merge dan meminta developer menyelesaikan konflik baris kode secara manual", "b": "Git otomatis menghapus salah satu branch", "c": "Git mematikan sistem operasi", "d": "Program otomatis tidak bisa dijalankan selamanya", "correct": "A", "diff": 3, "weight": 3.0}
                        ]
                    }
                ]
            },
            {
                "title": "Dasar Node.js & Server HTTP",
                "description": "Menjalankan JavaScript di sisi server menggunakan runtime Node.js, mengelola package dengan NPM, dan membuat API server sederhana.",
                "order": 7,
                "subchapters": [
                    {
                        "title": "Pengenalan Node.js & NPM",
                        "content": """<h3>Pengenalan Node.js & NPM</h3>
<p>Node.js adalah lingkungan runtime eksekusi JavaScript lintas-platform yang berjalan di luar browser. Node.js menggunakan mesin V8 Google Chrome untuk mengeksekusi kode JavaScript langsung di sisi server (backend).</p>
<ul>
  <li><strong>NPM (Node Package Manager):</strong> Pengelola paket default bawaan Node.js untuk mempublikasikan dan memasang pustaka (libraries/packages) pihak ketiga secara instan ke dalam proyek Anda.</li>
  <li><strong>package.json:</strong> File manifes penting di direktori utama proyek Node.js. Berkas ini merekam metadata proyek, konfigurasi, skrip perintah, dan daftar dependensi pustaka yang digunakan.</li>
  <li><strong>Menjalankan Kode:</strong> Eksekusi file javascript dari terminal dilakukan menggunakan perintah: <code>node nama_file.js</code>.</li>
</ul>""",
                        "order": 1,
                        "questions": [
                            {"text": "Apa fungsi utama dari NPM (Node Package Manager)?", "a": "Mengompilasi file HTML", "b": "Mengelola package dan dependensi eksternal proyek Node.js", "c": "Menjalankan database MySQL", "d": "Membuat desain visual website", "correct": "B", "diff": 1, "weight": 1.0},
                            {"text": "File manakah yang berisi metadata proyek Node.js beserta daftar dependensi kodenya?", "a": "index.js", "b": "node_modules", "c": "package.json", "d": "npm.config", "correct": "C", "diff": 2, "weight": 2.0},
                            {"text": "Bagaimana cara menjalankan file JavaScript bernama 'app.js' menggunakan runtime Node.js dari terminal?", "a": "node app.js", "b": "npm run app.js", "c": "run app.js", "d": "start node app.js", "correct": "A", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "HTTP Module & Web Server Sederhana",
                        "content": """<h3>HTTP Module & Web Server Sederhana</h3>
<p>Node.js menyediakan modul bawaan bernama <code>http</code> untuk memproses request masuk dan mengirimkan respon balik menggunakan protokol HTTP.</p>
<p>Kita dapat membuat server web sederhana dengan kode berikut:</p>
<pre><code>const http = require("http");
const server = http.createServer((req, res) => {
  res.writeHead(200, { "Content-Type": "text/plain" });
  res.end("Halo dari Server Node.js!");
});
server.listen(3000, () => {
  console.log("Server berjalan di port 3000");
});</code></pre>
<ul>
  <li><code>createServer()</code>: Berfungsi membuat instansi server baru.</li>
  <li><code>server.listen(port)</code>: Membuka port jaringan agar server siap menerima koneksi data.</li>
  <li><code>res.writeHead()</code>: Mengonfigurasi status respon (200=Sukses, 404=Tidak Ditemukan) dan metadata content-type dokumen.</li>
</ul>""",
                        "order": 2,
                        "questions": [
                            {"text": "Module bawaan Node.js mana yang digunakan untuk membuat server web?", "a": "fs", "b": "path", "c": "http", "d": "url", "correct": "C", "diff": 1, "weight": 1.0},
                            {"text": "Metode HTTP Server mana yang digunakan untuk mendengarkan koneksi pada port tertentu?", "a": "server.start()", "b": "server.listen(port)", "c": "server.connect()", "d": "server.run()", "correct": "B", "diff": 2, "weight": 2.0},
                            {"text": "Bagaimana cara mengirim status code 404 dan tipe konten JSON ke client pada objek respon (res) HTTP bawaan Node.js?", "a": "res.writeHead(404, {'Content-Type': 'application/json'})", "b": "res.status(404).send()", "c": "res.setJsonHeaders()", "d": "res.write(404)", "correct": "A", "diff": 3, "weight": 3.0}
                        ]
                    },
                    {
                        "title": "Routing Dasar & Express.js",
                        "content": """<h3>Routing Dasar & Express.js</h3>
<p>Routing adalah proses menentukan bagaimana aplikasi menanggapi permintaan klien ke endpoint tertentu (gabungan metode HTTP seperti GET/POST dan path URL seperti /users).</p>
<p>Karena menulis routing menggunakan modul HTTP bawaan Node.js sangat kompleks, kita menggunakan framework web minimalis bernama <strong>Express.js</strong> untuk menyederhanakannya:</p>
<pre><code>const express = require("express");
const app = express();

app.get("/users", (req, res) => {
  res.json({ status: "sukses" });
});</code></pre>
<ul>
  <li><strong>HTTP Methods:</strong> Express menyediakan fungsi khusus seperti <code>app.get()</code>, <code>app.post()</code>, <code>app.put()</code>, dan <code>app.delete()</code> untuk routing terstruktur.</li>
  <li><strong>Middleware:</strong> Fungsi yang dipanggil di tengah-tengah alur request-response untuk memproses parameter data sebelum sampai ke fungsi utama (misal: mem-parsing json body).</li>
</ul>""",
                        "order": 3,
                        "questions": [
                            {"text": "Express.js adalah...", "a": "Database NoSQL untuk Node.js", "b": "Framework web minimalis untuk Node.js", "c": "Nama alternatif dari Node Package Manager", "d": "Browser web bawaan Node.js", "correct": "B", "diff": 1, "weight": 1.0},
                            {"text": "Bagaimana cara membuat rute HTTP GET untuk path '/users' di Express.js?", "a": "app.get('/users', (req, res) => {})", "b": "app.route('/users', 'GET')", "c": "app.post('/users', (req, res) => {})", "d": "app.get('/users')", "correct": "A", "diff": 2, "weight": 2.0},
                            {"text": "Apa kegunaan dari 'middleware' dalam Express.js?", "a": "Untuk menghubungkan server ke kabel LAN", "b": "Untuk memformat tampilan CSS di browser", "c": "Fungsi perantara untuk mengakses & memproses objek request-response sebelum sampai ke rute utama", "d": "Untuk mengompilasi JavaScript menjadi kode mesin binary", "correct": "C", "diff": 3, "weight": 3.0}
                        ]
                    }
                ]
            }
        ]

        # Seed Materials, Subchapters, and Questions
        for m_idx, m_data in enumerate(materials_data):
            m = Material(
                title=m_data["title"],
                description=m_data["description"],
                order=m_data["order"]
            )
            db.add(m)
            db.commit()
            db.refresh(m)

            for sc_data in m_data["subchapters"]:
                sc = SubChapter(
                    material_id=m.id,
                    title=sc_data["title"],
                    content=sc_data["content"],
                    order=sc_data["order"]
                )
                db.add(sc)
                db.commit()
                db.refresh(sc)

                for q_data in sc_data["questions"]:
                    q = Question(
                        sub_chapter_id=sc.id,
                        question_text=q_data["text"],
                        option_a=q_data["a"],
                        option_b=q_data["b"],
                        option_c=q_data["c"],
                        option_d=q_data["d"],
                        correct_option=q_data["correct"],
                        difficulty=q_data["diff"],
                        weight=q_data["weight"]
                    )
                    db.add(q)
                db.commit()

            # Initialize progress for siswa
            # Material 1 is unlocked, others are locked
            progress = UserProgress(
                user_id=student.id,
                material_id=m.id,
                status="unlocked" if m_idx == 0 else "locked"
            )
            db.add(progress)
            db.commit()

        print("Database successfully seeded with 7 sequential modules and 63 questions!")
        print("Users: ")
        print("  - Student: username='siswa', password='siswa123'")
        print("  - Teacher: username='guru', password='guru123'")

    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
