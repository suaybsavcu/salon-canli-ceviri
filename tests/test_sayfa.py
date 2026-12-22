"""index.html testleri: gerçek API'ye bağlanmaz, servisleri taklit eder.

Kurulum:  pip install playwright && playwright install chromium
Çalıştır: python tests/test_sayfa.py
"""

import base64
import functools
import http.server
import json
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

KOK = Path(__file__).resolve().parent.parent


class Sessiz(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def sunucu_ac():
    s = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(Sessiz, directory=str(KOK))
    )
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return f"http://localhost:{s.server_port}/index.html"


def jeton(metin, durum="translation", kesin=True):
    return {"text": metin, "is_final": kesin, "translation_status": durum}


def motor_sec(sayfa, ad, anahtar="deneme-anahtari"):
    sayfa.check(f"input[value={ad}]")
    if anahtar:
        sayfa.fill("#anahtar", anahtar)


def test_soniox(sayfa):
    """Altyazı akar, bağlantı kopunca yeniden bağlanır, metin kaybolmaz."""
    baglantilar = []

    def karsila(ws):
        kayit = {"ayar": None, "ses": 0, "ws": ws}
        baglantilar.append(kayit)

        def mesaj(m):
            if isinstance(m, str):
                kayit["ayar"] = json.loads(m)
                return
            kayit["ses"] += len(m)
            if kayit["ses"] == len(m):  # ilk ses parçası
                sira = len(baglantilar)
                ws.send(json.dumps({"tokens": [
                    jeton("Hello.", "original"),
                    jeton(f"Merhaba {sira}. "),
                    jeton("yarım", kesin=False),
                ]}))

        ws.on_message(mesaj)

    sayfa.route_web_socket("wss://stt-rt.soniox.com/**", karsila)
    sayfa.reload(wait_until="domcontentloaded")  # taklit sunucu yeni sayfada devreye girer
    motor_sec(sayfa, "soniox")
    sayfa.fill("#terimler", "Diyarbakır\ndeep learning = derin öğrenme")
    sayfa.click("#baslat")
    sayfa.wait_for_function("document.querySelector('#akis').textContent.includes('Merhaba 1. yarım')")

    ayar = baglantilar[0]["ayar"]
    assert ayar["translation"] == {"type": "one_way", "target_language": "tr"}
    assert ayar["context"]["terms"] == ["Diyarbakır", "deep learning"]
    assert ayar["context"]["translation_terms"] == [{"source": "deep learning", "target": "derin öğrenme"}]
    assert "api_key" not in ayar

    baglantilar[0]["ws"].close()
    sayfa.wait_for_function("document.querySelector('#akis').textContent.includes('Merhaba 2.')")
    metin = sayfa.text_content("#akis")
    assert "Merhaba 1. yarım" in metin, metin
    assert "Hello" not in metin
    assert sayfa.text_content("#durum") == "Yayında"
    sayfa.click("#bitir")
    assert sayfa.is_visible("#indir")
    assert "deneme-anahtari" not in sayfa.evaluate("JSON.stringify(localStorage)")


def test_soniox_hatali_anahtar(sayfa):
    def karsila(ws):
        ws.on_message(lambda m: isinstance(m, str) and ws.send(
            json.dumps({"tokens": [], "error_code": 401, "error_message": "x"})))

    sayfa.route_web_socket("wss://stt-rt.soniox.com/**", karsila)
    sayfa.reload(wait_until="domcontentloaded")  # taklit sunucu yeni sayfada devreye girer
    motor_sec(sayfa, "soniox")
    sayfa.click("#baslat")
    sayfa.wait_for_selector("#mesaj:visible")
    assert "anahtarı kabul edilmedi" in sayfa.text_content("#mesaj")
    assert sayfa.is_visible("#kurulum")


def test_gemini(sayfa):
    """Oturum yenileme (goAway) altyazıyı durdurmaz."""
    sayac = {"n": 0}

    def karsila(ws):
        sayac["n"] += 1
        n, ilk = sayac["n"], [True]

        def mesaj(m):
            v = json.loads(m)
            if "setup" in v:
                tc = v["setup"]["generationConfig"]["translationConfig"]
                assert tc["targetLanguageCode"] == "tr"
                # Google bu alanları generationConfig içinde kabul etmiyor
                assert "outputAudioTranscription" in v["setup"]
                assert set(v["setup"]["generationConfig"]) == {"responseModalities", "translationConfig"}
                ws.send(json.dumps({"setupComplete": {}}).encode())
            elif ilk[0]:
                ilk[0] = False
                ses = v["realtimeInput"]["audio"]
                assert len(base64.b64decode(ses["data"])) == 3200
                ws.send(json.dumps({"serverContent": {"outputTranscription": {"text": f"Bölüm {n}. "}}}).encode())
                if n == 1:
                    ws.send(json.dumps({"goAway": {"timeLeft": "5s"}}).encode())

        ws.on_message(mesaj)

    sayfa.route_web_socket("wss://generativelanguage.googleapis.com/**", karsila)
    sayfa.reload(wait_until="domcontentloaded")  # taklit sunucu yeni sayfada devreye girer
    motor_sec(sayfa, "gemini")
    sayfa.click("#baslat")
    sayfa.wait_for_function("document.querySelector('#akis').textContent.includes('Bölüm 2.')")
    assert "Bölüm 1." in sayfa.text_content("#akis")


def test_chrome(sayfa):
    """Anahtarsız mod: geçici yazı kesinleşince ikilenmez, dinleme kesilince yeniden başlar."""
    sayfa.evaluate("""() => {
      window.basladi = 0;
      window.Translator = {create: async () => ({translate: async m => 'TR(' + m + ')'})};
      window.webkitSpeechRecognition = window.SpeechRecognition = class {
        start(){ window.basladi++; window.tanima = this; setTimeout(() => this.onstart(), 10); }
        stop(){ setTimeout(() => this.onend(), 10); }
        abort(){}
        ver(metin, kesin){ const r = [{transcript: metin}]; r.isFinal = kesin; this.onresult({resultIndex: 0, results: [r]}); }
      };
    }""")
    motor_sec(sayfa, "chrome", None)
    sayfa.click("#baslat")
    sayfa.wait_for_function("window.basladi === 1")
    sayfa.evaluate("tanima.ver('good mor', false)")
    sayfa.wait_for_function("document.querySelector('#akis').textContent === 'TR(good mor)'")
    sayfa.evaluate("tanima.ver('good morning', true)")
    sayfa.wait_for_function("document.querySelector('#akis').textContent.trim() === 'TR(good morning)'")
    sayfa.evaluate("tanima.stop()")
    sayfa.wait_for_function("window.basladi === 2")


def test_uzun_metin_tasmaz(sayfa):
    """Uzun konuşmada yazı penceresi seçilen satır sayısını aşmaz, en yeni yazı görünür."""
    def karsila(ws):
        ilk = [True]

        def mesaj(m):
            if not isinstance(m, str) and ilk[0]:
                ilk[0] = False
                for i in range(80):
                    ws.send(json.dumps({"tokens": [jeton(f"Bu uzun konuşmanın {i} numaralı cümlesidir. ")]}))

        ws.on_message(mesaj)

    sayfa.route_web_socket("wss://stt-rt.soniox.com/**", karsila)
    sayfa.reload(wait_until="domcontentloaded")  # taklit sunucu yeni sayfada devreye girer
    motor_sec(sayfa, "soniox")
    sayfa.click("#baslat")
    sayfa.wait_for_function("document.querySelector('#akis').textContent.includes('79 numaralı')")
    o = sayfa.evaluate("""() => {
      const p = document.querySelector('#akis'), k = p.getBoundingClientRect();
      const s = p.querySelectorAll('p'), son = [...s].filter(x => x.textContent).pop().getBoundingClientRect();
      return {satir: k.height / parseFloat(getComputedStyle(p).lineHeight), alt: k.bottom - son.bottom, adet: s.length};
    }""")
    assert abs(o["satir"] - 3) < 0.05 and abs(o["alt"]) < 2 and o["adet"] <= 8, o


def main():
    adres = sunucu_ac()
    testler = [v for k, v in globals().items() if k.startswith("test_")]
    with sync_playwright() as p:
        tarayici = p.chromium.launch(args=[
            "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"])
        for t in testler:
            baglam = tarayici.new_context(permissions=["microphone"], bypass_csp=True)
            sayfa = baglam.new_page()
            hatalar = []
            sayfa.on("pageerror", lambda e: hatalar.append(str(e)))
            sayfa.set_default_timeout(10000)
            sayfa.goto(adres, wait_until="domcontentloaded")
            t(sayfa)
            assert not hatalar, hatalar
            baglam.close()
            print("geçti:", t.__name__)
        tarayici.close()


if __name__ == "__main__":
    main()
