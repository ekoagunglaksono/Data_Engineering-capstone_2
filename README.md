# Capstone Project Module 2

Setelah menyelesaikan pembelajaran modul 2, siswa telah mempelajari materi-materi pembelajaran SQL, diantaranya:

- SQL Basic (DML, DDL, DQL)
- SQL Filtering and Aggregation
- SQL Joins and Subqueries
- SQL Views and CTE
- SQL Window Functions, Ranking and Filtering

selain itu, terdapat juga case study berkaitan dengan Database Normalization dan integrasi terhadap database systems.

## Capstone Overview

Dengan capstone project ini, siswa akan mencoba menggunakan materi yang telah dipelajari untuk menyelesaikan problem real-world Data Engineering terkait Relational Database Management System dan SQL.

Setiap siswa akan mengerjakan capstone ini menggunakan data source berikut

## Data Sources

- [NY Taxi Trips](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

## Tasks & Deliverables

### Setup Database

- Buat sebuah instance database postgreSQL menggunakan Docker.
- Lakukan proses pembuatan schema secara otomatis.
- Buat schema berikut:
  - staging
  - raw
  - normalized

### Data Extraction & Loading

- Extract data dari sumber.
- Load data yang sudah di extract secara efisien ke database.
- Load ke schema staging.
- Buatlah script python yang robust dgn error handling yang baik.

### Data Transformation

- Menggunakan data yang sudah di schema staging, lakukan preprocessing seperti, data cleansing, standarisasi tanggal, null treatment dsb.
- Proses transformasi ini di lakukan menggunakan SQL syntax, di dalam python script.
- Hasil transformasi di simpan di schema raw.
- Buatlah script python yang robust dgn error handling yang baik.

### Data Normalization

- Lakukan normalisasi data (3NF) dengan memecah skema data table menjadi beberapa table.
- Hasil normalisasi di simpan di schema normalized.
- Proses ini di lakukan menggunakan SQL di dalam python script.
- Buatlah script python yang robust dgn error handling yang baik.

### Reusability & Resilience

- Python code dibuat parameterized, modular, dan implemen OOP.
- Dockerize your python script.
- 1x run hanya memproses 1 file end-to-end sampai normalized table.
- Run untuk proses file berikutnya harus bisa melakukan normalisasi tanpa terjadi adanya duplikat data.

### Version Control & Git

- Kerjakan capstone ini sepenuhnya menggunakan Git
- Commit history, step by step pengerjaan akan dimasukkan ke penilaian

### Documentation

- Dokumentasikan proses flow menggunakan diagram arsitektur.
- Dokumentasikan proses normalisasi data per NF nya.
- Dokumentasikan ER Diagram data yang telah di normalisasi.
- Dokumentasi dalam bentuk markdown seperti readme ini.
- Penjelasan thought process di video explanation.

## Grading

| **Criteria**                      | **Point**   | **Description**                                                                                       |
|------------------------------------|------------|-----------------------------------------------------------------------------------------------------|
| **Video Explanation**               | 15         | Siswa dapat memberikan penjelasan yang detail dan terstruktur terkait submission nya, seperti tujuan, alur program, kegunaan spesifik blok kode, dsb                 |
| **Data Extraction & Loading**         | 15         | Program dapat melakukan ekstraksi dan loading data ke database data dengan benar                    |
| **Data Transformation**                      | 15         | Program dapat melakukan transformasi data menggunakan SQL dengan benar               |
| **Data Normalization**         | 15        | Program dapat melakukan normalisasi data menggunakan SQL dengan benar                 |
| **Reusability & Resilience**        | 15         | Solusi mengimplementasikan konsep OOP, modular & parameterized, dockerized, dan juga flow process yang benar dan idempotent.                              |
| **Version Control**                   | 10         | Menggunakan Git selama proses development (commit history terisi)                                     |
| **Completeness**                   | 15         | Semua deliverables diserahkan, dan semua tugas dikerjakan beserta dokumentasi.                                          |

## Deadline

Lama waktu pengerjaan Capstone Project Module 2 adalah 7 hari kerja. Pengerjaan akan terhitung sejak H+1 setelah pengumuman Guideline Project.

Contoh:

- Pengumuman Capstone Project tanggal 25 Juni 2025
- Pengerjaan dimulai tanggal 26 Juni 2025
- Waktu pengerjaan 7 hari kerja
  - 26 Juni 2025 (1 hari kerja)
  - 30 Juni 2025 - 4 Juli 2025 (5 hari kerja)
  - 7 Juli 2025 (1 hari kerja)
- Pengumpulan paling terakhir pada tanggal 7 Juli 2025 Jam 23:59:59

## Submission Process

- Ikuti struktur folder pada contoh, lalu lakukan di folder dengan nama masing-masing
- Buat repo git menggunakan akun masing-masing (visibility repo boleh publik ataupun private, jika private, kirim invite ke <etchzel@gmail.com>)
- Submit code ke github di akun masing-masing
- Jika sudah final, silahkan buat merge request ke main branch
- Video penjelasan di submit ke Drive/Dropbox/Cloud storage masing-masing siswa
- Video penjelasan berdurasi maksimal 20 menit dan wajib mengaktifkan kamera depan atau webcam sehingga wajah siswa ada dalam rekaman video

## Notes

- Jika siswa mengumpulkan Capstone Project Module 2 melewati tenggat waktu yang sudah ditentukan, maka akan ada pengurangan poin untuk nilai akhir sebagai berikut:

  - Telat 1 detik sampai 24 jam: nilai akhir dikurangi 10 poin
  - Telat 24 jam sampai 72 jam: nilai akhir dikurangi 20 poin
  - Telat lebih dari 72 jam: nilai akhir menjadi 0

- Penggunaan LLM/AI dalam pengerjaan harus bijak, tidak boleh asal copy paste.

- Segala bentuk plagiarisme tidak akan ditoleransi dan mutlak diberikan nilai 0.
