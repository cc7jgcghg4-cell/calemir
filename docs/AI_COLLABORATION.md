# GenAI İşbirliği Günlüğü

Bu dosya, projeyi geliştirirken Claude (Claude Code) ile yaptığım etkileşimleri ve
**hangi kararları benim verdiğimi** belgeler. Tam sohbet dökümü/ekran görüntüleri
bu klasöre ayrıca eklenecektir.

| Adım | Ben ne istedim / karar verdim | AI ne önerdi / yaptı | Kabul / gerekçe |
|------|-------------------------------|----------------------|-----------------|
| 1. Mimari | Konu: kalori sayacı. Adım adım ilerleme. | Arayüz seçenekleri (Streamlit / CLI / Tkinter) ve veri kaynağı seçenekleri (yerel CSV / Open Food Facts API) sundu. | **Streamlit** seçtim: tek komutla çalışan grafikli arayüz, demo için uygun. **Yerel CSV** seçtim: internet gerektirmez, her bilgisayarda çalışır (taşınabilirlik şartı). |
| 2. İskelet | Modüler proje yapısı. | Katmanlı klasör yapısı, `config.py` ile pathlib tabanlı göreli yollar, `requirements.txt`. | Kabul: sabit dosya yolu yasağını karşılıyor; arayüz ile iş mantığı ayrı olduğu için test edilebilir. |
