"""Membuat index.html dari data/*.json. Ubah harga atau unit di data/, lalu: python3 build.py"""
import json, html, re, os
from urllib.parse import quote
os.chdir(os.path.dirname(os.path.abspath(__file__)))
J = lambda f: json.load(open(f'data/{f}.json', encoding='utf-8'))
e = lambda s: html.escape(str(s), quote=True)
rp = lambda n: 'Rp ' + f'{n:,}'.replace(',', '.')
WA = 'https://wa.me/6285336092066?text='
wa = lambda t: e(WA + quote('Halo GantengnyaJatim, ' + t))
drv, lk, pk, sos = J('driver'), J('lepas-kunci'), J('paket'), J('sosmed')

def mobil(u, jenis):
    m = re.search(r'(\d+) kursi', u['spek'])
    kursi = int(m[1]) if m else 0
    muat = (kursi - 1 if jenis == 'driver' else kursi) if kursi else 0
    spek = ', '.join(x.strip() for x in u['spek'].split('•')[::-1]) if '•' in u['spek'] else u['spek']
    nama = 'dengan driver' if jenis == 'driver' else 'lepas kunci'
    return f'''<li class="mobil" data-j="{jenis}" data-n="{e(u['nama'])}" data-h="{u['harga']}" data-m="{muat}">
<img src="foto/{u['foto']}.webp" alt="{e(u['nama'])}" loading="lazy" width="480" height="300">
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
    'NUNIT': len(drv['unit']), 'NPAKET': len(pk),
    'MINDRIVER': rp(min(u['harga'] for u in drv['unit'])), 'MINLEPAS': rp(min(u['harga'] for u in lk['unit'])),
}
t = open('template.html', encoding='utf-8').read()
for k, v in isi.items():
    t = t.replace('{{' + k + '}}', str(v))
assert '{{' not in t, re.findall(r'\{\{\w+', t)
open('index.html', 'w', encoding='utf-8').write(t)
print('index.html', len(t))
