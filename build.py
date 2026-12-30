"""Membuat index.html (Indonesia) dan en/index.html (Inggris) dari data/*.json.
Ubah harga atau unit di data/, lalu: python3 build.py
Teks baru wajib punya terjemahan di data/en.json; kalau belum ada, build berhenti dan menyebut teksnya."""
import json, html, re, os
from urllib.parse import quote, unquote
os.chdir(os.path.dirname(os.path.abspath(__file__)))
J = lambda f: json.load(open(f'data/{f}.json', encoding='utf-8'))
e = lambda s: html.escape(str(s), quote=True)
rp = lambda n: 'Rp ' + f'{n:,}'.replace(',', '.')
WA = 'https://wa.me/6285336092066?text='
wa = lambda t: e(WA + quote('Halo GantengnyaJatim, ' + t))
drv, lk, pk, sos, crew = J('driver'), J('lepas-kunci'), J('paket'), J('sosmed'), J('crew')

def mobil(u, jenis):
    m = re.search(r'(\d+) kursi', u['spek'])
    kursi = int(m[1]) if m else 0
    muat = (kursi - 1 if jenis == 'driver' else kursi) if kursi else 0
    spek = ', '.join(x.strip() for x in u['spek'].split('•')[::-1]) if '•' in u['spek'] else u['spek']
    nama = 'dengan driver' if jenis == 'driver' else 'lepas kunci'
    return f'''<li class="mobil" data-j="{jenis}" data-n="{e(u['nama'])}" data-h="{u['harga']}" data-m="{muat}">
<img src="/foto/{u['foto']}.webp" alt="{e(u['nama'])}" loading="lazy" width="480" height="300">
<div><h3>{e(u['nama'])}</h3><p class="spek">{e(spek)}</p>
<p class="harga"><b>{rp(u['harga'])}</b> / hari</p><p class="total" hidden></p></div>
<a class="wa" target="_blank" rel="noopener" href="{wa('saya mau sewa ' + u['nama'] + ' ' + nama + '.')}" aria-label="Pesan {e(u['nama'])} {nama} lewat WhatsApp">Pesan</a></li>'''

def paket(p):
    ya = [r for r in p['rinci'] if r[2] and r[0] != 'Tujuan']
    no = [r for r in p['rinci'] if not r[2]]
    tuj = next(r[1] for r in p['rinci'] if r[0] == 'Tujuan')
    dl = lambda rr: ''.join(f'<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a, b, _ in rr)
    return f'''<li class="paket" data-n="{e(p['nama'])}"><div class="kepala"><h3>{e(p['nama'])}</h3><p class="spek">{e(p['spek'].replace(' · ', ', ').replace('Minimal', 'minimal'))}</p></div>
<p class="tujuan">{e(tuj)}</p>
<p class="harga">Mulai <b>{rp(p['harga'])}</b> / orang</p>
<details><summary>Lihat rincian</summary><h4>Termasuk</h4><dl>{dl(ya)}</dl><h4>Tidak termasuk</h4><dl>{dl(no)}</dl></details>
<a class="wa" target="_blank" rel="noopener" href="{wa('saya mau tanya paket wisata ' + p['nama'] + '.')}" aria-label="Tanya paket {e(p['nama'])} lewat WhatsApp">Tanya paket ini</a></li>'''

syarat = ''.join(f"<h4>{e(b['judul'])}</h4><ul>" + ''.join(f'<li>{e(i)}</li>' for i in b['isi']) + '</ul>' for b in lk['persyaratan'])
isi = {
    'DRIVER': '\n'.join(mobil(u, 'driver') for u in drv['unit']),
    'LEPAS': '\n'.join(mobil(u, 'lepas') for u in lk['unit']),
    'PAKET': '\n'.join(paket(p) for p in pk),
    'SYARATSUB': e(lk['sub']), 'SYARAT': syarat,
    'SOSMED': ''.join(f'<a target="_blank" rel="noopener" href="{e(s["url"])}">{e(s["nama"])}<span>{e(s["akun"])}</span></a>' for s in sos),
    'SAMEAS': json.dumps([s['url'] for s in sos]),
    'WATANYA': wa('saya mau tanya.'),
    'WAKANTOR': wa('saya mau minta surat penawaran untuk perusahaan.\nNama perusahaan: \nTanggal: \nRute: \nJumlah penumpang: '),
    'WAEO': wa('saya mau tanya event organizer.'),
    'WASAJA': wa('saya mau pesan:\nDriver: Driver saja\nMobil: \nTanggal: \nLama sewa: \nTujuan: '),
    'MINSAJA': rp(200000),  # tarif driver saja dari Pras, 27 Des 2026
    # Foto crew: foto/crew/<nama huruf kecil>.webp, 480 x 600
    'CREW': ''.join(f'<li><img src="/foto/crew/{e(n.lower())}.webp" alt="{e(n)}, crew GantengnyaJatim" loading="lazy" width="480" height="600"><b>{e(n)}</b></li>' for n in crew),
    'NUNIT': len(drv['unit']), 'NPAKET': len(pk),
    'MINDRIVER': rp(min(u['harga'] for u in drv['unit'])), 'MINLEPAS': rp(min(u['harga'] for u in lk['unit'])),
}
t = open('template.html', encoding='utf-8').read()
TEKS = {
    'id': dict(lokal='id-ID', titik='.', hari='hari', haris='hari', orang='orang', halo='Halo GantengnyaJatim, saya mau pesan:', tgl='Tanggal', lama='Lama sewa', jumlah='Jumlah orang',
               tujuan='Tujuan', mobil='Mobil', dr=' (dengan driver)', lk=' (lepas kunci)', paket='Paket wisata', total='# hari mulai', semua='Lihat semua # mobil', muat='# mobil muat untuk',
               lihatPaket='Lihat paket wisata', lihatMobil='Lihat mobil dan harga'),
    'en': dict(lokal='en-GB', titik=',', hari='day', haris='days', orang='people', halo='Hello GantengnyaJatim, I would like to book:', tgl='Date', lama='Rental length', jumlah='Passengers',
               tujuan='Destination', mobil='Car', dr=' (with driver)', lk=' (self-drive)', paket='Tour', total='# days from', semua='See all # cars', muat='# cars fit',
               lihatPaket='See tours', lihatMobil='See cars and prices'),
}
SITUS = 'https://gantengnyajatim.com/'
kamus, kurang = J('en'), []
# Nama mobil, tempat, akun, dan alamat tidak diterjemahkan
TETAP = {u['nama'] for u in drv['unit'] + lk['unit']} | {p['nama'] for p in pk} | {s['nama'] for s in sos} | {s['akun'] for s in sos} | set(crew) | {f'{n}, crew GantengnyaJatim' for n in crew} | {
    'GantengnyaJatim', 'WhatsApp', 'Jeep', 'Google Maps', 'PT. GantengnyaJatim Group Indonesia', 'ID', 'EN', 'Bahasa / Language',
    'Jl. Joyo Agung No. 103, Merjosari, Lowokwaru, Kota Malang 65144'}
harga = lambda s: re.sub(r'Rp [\d.]+\d', lambda m: m[0].replace('.', ','), s)

def en(s):
    s = ' '.join(s.split())
    if not re.search('[A-Za-z]', s): return s
    nilai = re.findall(r'Rp [\d.]+\d', s)
    kunci = re.sub(r'Rp [\d.]+\d', 'Rp #', s)
    if kunci in kamus:
        h = kamus[kunci]
        for n in nilai: h = h.replace('Rp #', harga(n), 1)
        return h
    if s in TETAP or kunci == 'Rp #': return harga(s)
    for pola, ganti in [
        (r'(\d+) kursi', r'\1 seats'),
        (r'(Manual|Matic), (\d+) kursi, (Bensin|Diesel)', lambda m: f"{'Automatic' if m[1] == 'Matic' else 'Manual'}, {m[2]} seats, {'petrol' if m[3] == 'Bensin' else 'diesel'}"),
        (r'1 hari, minimal (\d+) orang', r'1 day, minimum \1 people'),
        (r'(\d+) hari (\d+) malam, minimal (\d+) orang', lambda m: f"{m[1]} days {m[2]} night{'s' if m[2] != '1' else ''}, minimum {m[3]} people"),
        (r'Pesan (.+) dengan driver lewat WhatsApp', lambda m: f'Book {en(m[1])} with driver on WhatsApp'),
        (r'Pesan (.+) lepas kunci lewat WhatsApp', lambda m: f'Book {en(m[1])} self-drive on WhatsApp'),
        (r'Tanya paket (.+) lewat WhatsApp', lambda m: f'Ask about {en(m[1])} on WhatsApp'),
    ]:
        if re.fullmatch(pola, s): return re.sub(pola, ganti, s)
    kurang.append(s)
    return s

def terjemah(h):
    """Terjemahkan teks dan atribut yang dibaca orang; <script> dan <style> dilewati."""
    un = html.unescape
    def simpul(m):
        s = m[1]
        return '>' + s[:len(s) - len(s.lstrip())] + (html.escape(en(un(s)), quote=False) if s.strip() else '') + s[len(s.rstrip()) if s.strip() else len(s):] + '<'
    bagian = re.split(r'(<(?:script|style)\b.*?</(?:script|style)>)', h, flags=re.S)
    for i in range(0, len(bagian), 2):
        p = re.sub(r'>([^<]+)<', simpul, '>' + bagian[i] + '<')[1:-1]
        p = re.sub(r'((?:aria-label|placeholder|alt|data-n)=")([^"]*)"', lambda m: m[1] + (e(en(un(m[2]))) if m[2] and not m[2].startswith('Toyota') else m[2]) + '"', p)
        p = re.sub(r'(<meta (?:name="description"|property="og:(?:title|description)") content=")([^"]*)"', lambda m: m[1] + e(en(un(m[2]))) + '"', p)
        bagian[i] = p
    return ''.join(bagian)

PESAN_EN = [  # awalan pesan WhatsApp pada link bawaan
    (r'saya mau pesan:\nDriver: Driver saja\n.*', 'I would like to book:\nDriver: Driver only\nCar: \nDate: \nRental length: \nDestination: '),
    (r'saya mau tanya\.', 'I have a question.'),
    (r'saya mau tanya event organizer\.', 'I would like to ask about your event organizer service.'),
    (r'saya mau tanya paket wisata (.+)\.', lambda m: f'I would like to ask about this tour: {en(m[1])}.'),
    (r'saya mau sewa (.+) dengan driver\.', lambda m: f'I would like to rent a {en(m[1])} with driver.'),
    (r'saya mau sewa (.+) lepas kunci\.', lambda m: f'I would like to rent a {en(m[1])}, self-drive.'),
    (r'saya mau minta surat penawaran untuk perusahaan\.\n.*', 'I would like a quotation for my company.\nCompany name: \nDate: \nRoute: \nPassengers: '),
]
def wa_en(m):
    s = unquote(html.unescape(m[1])).replace('Halo GantengnyaJatim, ', '')
    for pola, ganti in PESAN_EN:
        k = re.fullmatch(pola, s, re.S)
        if k: return 'href="' + e(WA + quote('Hello GantengnyaJatim, ' + (ganti(k) if callable(ganti) else ganti))) + '"'
    raise SystemExit('Pesan WhatsApp belum diterjemahkan: ' + s)

for bahasa in ('id', 'en'):
    x = {**isi, 'LANG': bahasa, 'URL': SITUS + ('en/' if bahasa == 'en' else ''), 'TEKS': json.dumps(TEKS[bahasa], ensure_ascii=False),
         'BAHASA': ('<span aria-current="true">ID</span><a href="/en/" hreflang="en" lang="en">EN</a>' if bahasa == 'id' else '<a href="/" hreflang="id" lang="id">ID</a><span aria-current="true">EN</span>')}
    h = t
    for k, v in x.items():
        h = h.replace('{{' + k + '}}', str(v))
    assert '{{' not in h, re.findall(r'\{\{\w+', h)
    if bahasa == 'en':
        h = re.sub(r'href="' + re.escape(e(WA)) + r'([^"]+)"', wa_en, terjemah(h))
        if kurang: raise SystemExit('Belum ada terjemahan di data/en.json:\n- ' + '\n- '.join(dict.fromkeys(kurang)))
    f = 'index.html' if bahasa == 'id' else 'en/index.html'
    os.makedirs('en', exist_ok=True)
    open(f, 'w', encoding='utf-8').write(h)
    print(f, len(h))
