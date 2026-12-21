# GenAI İşbirliği Günlüğü

Bu dosya, projeyi geliştirirken Claude (Claude Code) ile yaptığım etkileşimleri ve
**hangi kararları benim verdiğimi** belgeler. Tam sohbet dökümü/ekran görüntüleri
bu klasöre ayrıca eklenecektir.

| Adım | Ben ne istedim / karar verdim | AI ne önerdi / yaptı | Kabul / gerekçe |
|------|-------------------------------|----------------------|-----------------|
| 1. Mimari | Konu: kalori sayacı. Adım adım ilerleme. | Arayüz seçenekleri (Streamlit / CLI / Tkinter) ve veri kaynağı seçenekleri (yerel CSV / Open Food Facts API) sundu. | **Streamlit** seçtim: tek komutla çalışan grafikli arayüz, demo için uygun. **Yerel CSV** seçtim: internet gerektirmez, her bilgisayarda çalışır (taşınabilirlik şartı). |
| 2. İskelet | Modüler proje yapısı. | Katmanlı klasör yapısı, `config.py` ile pathlib tabanlı göreli yollar, `requirements.txt`. | Kabul: sabit dosya yolu yasağını karşılıyor; arayüz ile iş mantığı ayrı olduğu için test edilebilir. |
| 3. Veri katmanı | Besin veritabanı ve öğün kaydı. | 109 besinlik `foods.csv` (100 g başına değerler); `models.py` (Food, Nutrients, MealEntry), `food_database.py` (CSV doğrulama + Türkçe karakter duyarlı arama), `storage.py` (öğün kaydı CSV'ye yazılır); 9 pytest testi. | Kabul. Gerekçeler: (1) Kayıtta besin değerleri o anki hâliyle saklanıyor, veritabanı değişse de geçmiş kayıtlar bozulmuyor. (2) Python'un `lower()` fonksiyonu "İ/I" harflerini Türkçeye uygun dönüştürmüyor, bu yüzden özel `normalize()` yazıldı. (3) Bozuk CSV satır numarasıyla anlaşılır hata veriyor. Veri kontrolü: kalori ≈ 4P+4K+9Y formülüyle karşılaştırıldı, tek sapma bira (alkol 7 kcal/g, beklenen durum). |
