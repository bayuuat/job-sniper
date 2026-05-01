# Missing Skills Analysis (April 2026)

Berdasarkan analisa terhadap 358 deskripsi lowongan pekerjaan (LinkedIn) di database `job_tracker.db` dengan memfilter skill yang sudah dikuasai (PHP/Laravel, Node.js, React, Swift, Python, C++).

## Top 15 Missing / High-Demand Skills (Remote Jobs)
1. **JAVA** : 171 mentions
2. **GOLANG/GO** : 130 mentions
3. **CI/CD** : 100 mentions
4. **AWS** : 96 mentions
5. **TYPESCRIPT** : 89 mentions
6. **AZURE** : 62 mentions
7. **KUBERNETES** : 57 mentions
8. **DOCKER** : 52 mentions
9. **GCP** : 50 mentions
10. **POSTGRESQL** : 43 mentions
11. **ANGULAR** : 40 mentions
12. **KOTLIN** : 39 mentions
13. **REDIS** : 35 mentions
14. **NEXT.JS** : 28 mentions
15. **FASTAPI** : 26 mentions

---

## 💡 Rekomendasi Portfolio Project
**"High-Concurrency URL Shortener & Analytics API"**

Proyek ini dirancang khusus untuk *"check"* 5 kotak missing skills teratas di CV sekaligus tanpa harus membuat sistem yang terlalu besar (micro-scope, macro-impact).

*   **Backend:** Golang + Gin/Fiber (Mendalami *concurrency* Golang dengan *goroutines* & *channels*).
*   **Database:** PostgreSQL (Core) + Redis (Untuk Caching URL *redirects* agar latensinya super rendah).
*   **Frontend (Dashboard):** Next.js dengan **TypeScript**.
*   **DevOps / Infrastructure:** Containerize menggunakan **Docker**, *deploy* otomatis (Automated **CI/CD** via GitHub Actions) ke **AWS EC2** atau AWS App Runner.
