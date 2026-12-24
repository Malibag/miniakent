"""Eski konum kayıtlarının temizliği (kullanıcı, 2026-12-24): t802/canli/<mahalle>/<ad> altında kalan kayıtları siler.

Oyuncu şehirden çıkınca kaydını kendisi siler; uygulama ya da sekme aniden kapanınca silme gitmez ve kayıt kalır
(15 sn'den eskisi oyunda kullanılmaz, ama her okumada boşuna iner). Site bağlantı kopunca kaydı Firebase'e sildirir
(yukleme_kabugu.html, onDisconnect); uygulamanın Firebase bağlantısında bu yok, onun kayıtlarını bu görev siler.
GitHub görevinde saatte bir çalışır (konum_temizle.yml). Giriş haberler_topla.py'deki hesapla (haberler-bot@):
kural bu hesaba t802/canli'yi okuma ve yalnız 60 sn'den eski kaydı silme izni verir; taze kayda dokunamaz.
"""
import json
import time
import urllib.error
import urllib.request

from haberler_topla import DB, _giris

ESKI_MS = 120000   # kural 60 sn'den eskiyi kabul eder; bilgisayar saati kayabilir diye 2 dk


def main():
    tok = _giris()
    with urllib.request.urlopen(f"{DB}/t802/canli.json?auth={tok}", timeout=60) as r:
        d = json.load(r) or {}
    simdi = time.time() * 1000
    eski = [(h, k) for h, kk in d.items() if isinstance(kk, dict)
            for k, v in kk.items() if not isinstance(v, dict) or simdi - float(v.get("t", 0) or 0) > ESKI_MS]
    sil = 0
    for h, k in eski:   # tek tek: arada yenilenen kayıt kuralda reddedilir, öbürlerini durdurmaz
        istek = urllib.request.Request(f"{DB}/t802/canli/{h}/{k}.json?auth={tok}", method="DELETE")
        try:
            with urllib.request.urlopen(istek, timeout=60) as r:
                r.read()
            sil += 1
        except urllib.error.HTTPError as e:
            print("silinemedi", h, k, e.code)
    toplam = sum(len(kk) for kk in d.values() if isinstance(kk, dict))
    print(f"kayıt {toplam}, eski {len(eski)}, silinen {sil}")


if __name__ == "__main__":
    main()
