# LLM sonuçlarımızın özeti

Hocam, LLM sonuçlarımızın özeti aşağıda. LLM, metin okuyup soru yanıtlayan yapay zekâ modeli demek; biz Google'ın Gemini 3.8 Flash modelini kullandık.

## Projenin amacı

Bir yapay zekâ modeli, telerehabilitasyon makalelerini uzmanlar gibi puanlayabilir mi? Bunu iki ölçekte denedik: çalışmanın kalitesi için PEDro, tedavinin ne kadar açık anlatıldığı için TIDieR. Modele PEDro puanlarını hiç göstermedik.

## 1. PEDro: model gerçek puanı bulabiliyor mu?

**Kısa cevap: Özetten hayır, makalenin tamamını okuyunca büyük ölçüde evet.**

- **Sadece başlık ve özetle (259 makale):** Model 10 üzerinden ortalama 4,5 puan yanıldı ve hep düşük puan verdi. Özeti olan 144 makalede yanılma 3,5, özeti olmayan 115 makalede 5,8 puan.
- **Tam metinle (40 makale):** Ortalama yanılma 0,8 puana indi. Aynı makalelerde özetle 4,6 puandı.
- Tam metinle makalelerin %90'ında model, gerçek puana en fazla 1 puan uzakta kaldı.
- Tek tek maddelerde PEDro ile aynı cevabı verme oranı %53'ten %90'a çıktı. En zayıf madde "tedavi niyetine göre analiz" (%63).

Yani asıl sorun, gereken bilginin çoğu zaman özette yazmaması.

## 2. TIDieR: model sizinle ne kadar uyuşuyor?

**Kısa cevap: Madde madde bakınca, iki hocamızın birbiriyle uyuştuğu kadar uyuşuyor; ama toplamda daha cömert puan veriyor.** (40 makale, tam metin)

- **Aynı etiketi verme oranı:** model ile Tansu Hoca %78, model ile Güzin Hoca %66, iki hocamız kendi arasında %72.
- **Kappa** (iki puanlayıcının tesadüfün ötesinde ne kadar uyuştuğu, 1 = tam uyum): sırasıyla 0,66, 0,46 ve 0,58.
- **Toplam puan (24 üzerinden):** model 19,2, Tansu Hoca 17,5, Güzin Hoca 17,3.
- **Daha cömert olduğu maddeler:** 12 maddenin 8'inde, en çok "ne zaman ve ne kadar" ve "kişiye uyarlama". **Daha sert olduğu tek madde:** "çalışma sırasında yapılan değişiklikler".
- **Ortak kanı:** İki hocamızın aynı etiketi verdiği yerlerde model de %81 oranında aynısını dedi. Ayrıştığınız yerlerde %70 Tansu Hoca, %27 Güzin Hoca ile aynı etiketi verdi. Bu, kimin haklı olduğunu göstermez.

## 3. Daha büyük bir model daha mı iyi?

Aynı işi daha büyük bir modele (Gemini 4 Carbon) de yaptırdık. Tam metinde PEDro yanılması 0,70 puan, ilk modelde 0,83; bu fark tesadüf olabilecek kadar küçük. TIDieR'de madde uyumu da neredeyse aynı, ama Carbon'un ortalama toplam puanı (17,1) sizinkilere daha yakın. Bu yüzden ilk model şimdilik yeterli görünüyor.

## Dikkat edilmesi gerekenler

- Tam metin sonuçları sadece 40 makaleye dayanıyor. Bunlar, sonucu bağımsız sınamak için ayırdığımız test makalelerinden değil.
- Carbon özetle 259 makalede yaklaşık 4,3 puan yanıldı (229 makale puanlandı, 30 makale oranlandı).
- Modelin TIDieR için gösterdiği 52 alıntı PDF'te kelimesi kelimesine bulunamadı. Çoğu yazım veya satır farkı gibi duruyor; 2 tanesi hiç bulunamadı. Hepsine elle bakılması gerekiyor.

## Sonraki adımlar

- Sizin farklı etiket verdiğiniz 139 maddede ortak karara varmanız; böylece modeli bu kararla da karşılaştırabiliriz.
- Listedeki 52 alıntının kontrol edilmesi.
- Mümkünse test grubundan 40–50 makalenin PDF'ini bulup tam metin sonucunu orada da sınamak.
