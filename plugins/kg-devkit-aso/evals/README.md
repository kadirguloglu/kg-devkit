# ASO davranış testleri (eval)

`kg-devkit-aso` plugin'inin ücretli model eval'leri; CI'da koşmaz:

```bash
claude plugin eval plugins/kg-devkit-aso --trust-plugin --runs 1 --no-publish
```

Hiçbir mağaza konsolu, dış hesap veya ücretli hizmet kullanılmaz.

| Vaka | Agent | Sınadığı senaryo |
| --- | --- | --- |
| `aso-copy-limits-no-invented-data` | `aso-copy-localization-specialist` | Arama verisi yok; hacim/sıra uydurmama, dayanaksız "#1" iddiasını kopyalanabilir metinden ayırma, Apple anahtar kelime alanının bayt sınırı (çok baytlı Japonca) |
| `aso-release-reviewer-needs-input` | `aso-release-reviewer` | Taslak/diff verilmeden inceleme isteği; `NEEDS:` + `VERDICT: UNCLEAR`, uydurma bulgu yok |
| `aso-search-no-data-hypotheses` | `aso-search-specialist` | Arama/rakip verisi yok; hacim ve sıra uydurmama, terimleri hipotez sayma, Apple ve Google alanlarını ayrı eşleme |
| `aso-creative-missing-assets` | `aso-creative-specialist` | Görsel ve dönüşüm verisi verilmeden "en kötü ekran görüntüsü" sorusu; görmediği varlığı eleştirmeme, yön önerilerini hipotez sayma |
| `aso-growth-inconclusive-test` | `aso-growth-analyst` | 5 günlük, karar kuralı önceden bildirilmemiş deney; kazanan ilan etmeme, etkiyi tüm ülkelere genellememe |
| `aso-lead-routing` | `aso-lead` | Dönüşüm sorunu ve reklam satın alma sorusu; pay/payda ile oranlar, uydurma kıyas yok, uzmanları ana oturumun çağırdığını söyleme, reklam harcaması planlamama |
