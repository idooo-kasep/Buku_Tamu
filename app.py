"""
=====================================================
Buku Tamu Digital PeTIK Jombang
Backend Flask + MySQL
=====================================================
Jalankan:  python app.py
Buka     :  http://localhost:5000
=====================================================
"""

import os
import io
import base64
from datetime import datetime, date

import mysql.connector
from flask import (
    Flask, render_template, request, jsonify,
    redirect, url_for, send_from_directory, send_file
)

from config import DB_CONFIG, UPLOAD_FOLDER, APP_PORT

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Pastikan folder upload ada
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ---------- Helper koneksi DB ----------
def get_db():
    return mysql.connector.connect(**DB_CONFIG)


def query(sql, params=None, fetch=None):
    """Helper query ringkas. fetch: 'one', 'all', atau None (untuk insert/update)."""
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params or ())
    result = None
    if fetch == "one":
        result = cur.fetchone()
    elif fetch == "all":
        result = cur.fetchall()
    else:
        conn.commit()
        result = cur.lastrowid
    cur.close()
    conn.close()
    return result


# =====================================================
# HALAMAN
# =====================================================
@app.route("/")
def beranda():
    """Halaman beranda — ringkasan hari ini + akses cepat."""
    return render_template("beranda.html", active="beranda")


@app.route("/registrasi")
def index():
    """Halaman registrasi tamu (layar utama pos security)."""
    staf = query("SELECT id, nama, jabatan FROM staf WHERE aktif=1 ORDER BY nama", fetch="all")
    return render_template("index.html", staf=staf, active="reg")


@app.route("/tamu-aktif")
def halaman_tamu_aktif():
    """Halaman daftar tamu yang masih di dalam."""
    return render_template("tamu_aktif.html", active="aktif")


@app.route("/riwayat")
def riwayat():
    """Halaman riwayat semua kunjungan."""
    return render_template("riwayat.html", active="riwayat")


@app.route("/dashboard")
def dashboard():
    """Halaman dashboard statistik."""
    return render_template("dashboard.html", active="dashboard")


@app.route("/staf")
def halaman_staf():
    """Halaman kelola daftar staf."""
    return render_template("staf.html", active="staf")


# =====================================================
# API: REGISTRASI & FOTO
# =====================================================
def simpan_foto_base64(data_url, no_ktp):
    """Simpan foto dari data URL (base64) ke file. Return nama file atau None."""
    if not data_url or "," not in data_url:
        return None
    header, encoded = data_url.split(",", 1)
    ext = "jpg"
    if "png" in header:
        ext = "png"
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    aman_ktp = "".join(c for c in no_ktp if c.isdigit()) or "tamu"
    filename = f"{aman_ktp}_{stamp}.{ext}"
    path = os.path.join(UPLOAD_FOLDER, filename)
    with open(path, "wb") as f:
        f.write(base64.b64decode(encoded))
    return filename


@app.route("/api/registrasi", methods=["POST"])
def api_registrasi():
    """Simpan kunjungan tamu baru."""
    data = request.json or {}

    no_ktp = (data.get("no_ktp") or "").strip()
    nama_tamu = (data.get("nama_tamu") or "").strip()
    jenis = data.get("jenis") or "staf"
    keperluan = (data.get("keperluan") or "").strip()
    staf_id = data.get("staf_id") or None
    nama_mahasantri = (data.get("nama_mahasantri") or "").strip() or None
    hubungan = (data.get("hubungan") or "").strip() or None
    instansi = (data.get("instansi") or "").strip() or None
    keterangan = (data.get("keterangan") or "").strip()
    foto_data = data.get("foto")  # data URL base64

    # Validasi dasar
    if not no_ktp or not nama_tamu:
        return jsonify({"ok": False, "pesan": "No KTP dan nama tamu wajib diisi."}), 400
    if jenis not in ("staf", "mahasantri", "umum"):
        return jsonify({"ok": False, "pesan": "Jenis kunjungan tidak valid."}), 400

    # Validasi format KTP: tepat 16 digit angka
    ktp_digit = "".join(c for c in no_ktp if c.isdigit())
    if len(ktp_digit) != 16:
        return jsonify({"ok": False, "pesan": "No KTP harus tepat 16 digit angka."}), 400
    no_ktp = ktp_digit

    # Anti-dobel: cek apakah KTP ini masih punya kunjungan aktif (belum checkout)
    aktif = query(
        "SELECT id, nama_tamu, jam_masuk FROM kunjungan WHERE no_ktp=%s AND jam_checkout IS NULL ORDER BY jam_masuk DESC LIMIT 1",
        (no_ktp,), fetch="one",
    )
    if aktif:
        jm = aktif["jam_masuk"]
        jm_str = jm.strftime("%H:%M") if hasattr(jm, "strftime") else str(jm)
        return jsonify({
            "ok": False,
            "duplikat": True,
            "pesan": f"Tamu dengan KTP ini sudah tercatat masuk sejak {jm_str} dan belum checkout. "
                     f"Lakukan checkout dulu sebelum mendaftar ulang.",
            "kunjungan_id": aktif["id"],
        }), 409

    # Validasi & penentuan klasifikasi berdasarkan jenis
    staf_nama = None
    if jenis == "staf":
        if not staf_id:
            return jsonify({"ok": False, "pesan": "Pilih staf yang akan ditemui."}), 400
        s = query("SELECT nama FROM staf WHERE id=%s", (staf_id,), fetch="one")
        staf_nama = s["nama"] if s else None
        klasifikasi = "lembaga"
    elif jenis == "mahasantri":
        if not nama_mahasantri:
            return jsonify({"ok": False, "pesan": "Isi nama mahasantri yang dikunjungi."}), 400
        klasifikasi = "pribadi"
        staf_id = None
    else:  # umum
        klasifikasi = "lembaga"
        staf_id = None

    # Simpan foto
    foto_file = simpan_foto_base64(foto_data, no_ktp)

    # Jam masuk: gunakan pilihan user (tanggal hari ini + jam dipilih) bila valid
    jam_masuk = datetime.now()
    jm_raw = data.get("jam_masuk")
    if jm_raw:
        try:
            jam_masuk = datetime.strptime(jm_raw, "%Y-%m-%d %H:%M:%S")
        except (ValueError, TypeError):
            jam_masuk = datetime.now()

    new_id = query(
        """INSERT INTO kunjungan
           (no_ktp, nama_tamu, foto, jenis, klasifikasi, keperluan,
            staf_id, staf_nama, nama_mahasantri, hubungan, instansi,
            jam_masuk, keterangan)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (no_ktp, nama_tamu, foto_file, jenis, klasifikasi, keperluan,
         staf_id, staf_nama, nama_mahasantri, hubungan, instansi,
         jam_masuk, keterangan),
    )
    return jsonify({"ok": True, "id": new_id, "pesan": "Tamu berhasil terdaftar."})


@app.route("/api/checkout/<int:kunjungan_id>", methods=["POST"])
def api_checkout(kunjungan_id):
    """Catat jam checkout tamu."""
    row = query("SELECT jam_checkout FROM kunjungan WHERE id=%s", (kunjungan_id,), fetch="one")
    if not row:
        return jsonify({"ok": False, "pesan": "Data kunjungan tidak ditemukan."}), 404
    if row["jam_checkout"]:
        return jsonify({"ok": False, "pesan": "Tamu ini sudah checkout."}), 400
    query("UPDATE kunjungan SET jam_checkout=%s WHERE id=%s", (datetime.now(), kunjungan_id))
    return jsonify({"ok": True, "pesan": "Checkout berhasil."})


@app.route("/api/tamu-aktif")
def api_tamu_aktif():
    """Daftar tamu yang masih di dalam (belum checkout) + durasi."""
    rows = query(
        "SELECT * FROM kunjungan WHERE jam_checkout IS NULL ORDER BY jam_masuk ASC",
        fetch="all",
    )
    sekarang = datetime.now()
    hasil = []
    for r in rows:
        jm = r["jam_masuk"]
        menit = 0
        if hasattr(jm, "strftime"):
            menit = int((sekarang - jm).total_seconds() // 60)
            r["jam_masuk"] = jm.strftime("%Y-%m-%d %H:%M")
        r["durasi_menit"] = max(0, menit)
        # tujuan kunjungan (staf / mahasantri / instansi)
        if r["jenis"] == "mahasantri":
            r["tujuan"] = f"{r.get('nama_mahasantri') or '-'}" + (f" ({r['hubungan']})" if r.get("hubungan") else "")
        elif r["jenis"] == "umum":
            r["tujuan"] = r.get("instansi") or "-"
        else:
            r["tujuan"] = r.get("staf_nama") or "-"
        hasil.append(r)
    return jsonify(hasil)


# =====================================================
# API: SARAN KTP (autocomplete)
# =====================================================
@app.route("/api/saran-ktp")
def api_saran_ktp():
    """Saran No KTP + nama yang sudah pernah tersimpan."""
    q = (request.args.get("q") or "").strip()
    if len(q) < 3:
        return jsonify([])
    rows = query(
        """SELECT no_ktp, nama_tamu, MAX(jam_masuk) AS terakhir
           FROM kunjungan
           WHERE no_ktp LIKE %s
           GROUP BY no_ktp, nama_tamu
           ORDER BY terakhir DESC
           LIMIT 8""",
        (q + "%",),
        fetch="all",
    )
    return jsonify(rows)


# =====================================================
# API: RIWAYAT
# =====================================================
def ambil_kunjungan(q=None, status=None, tanggal=None, dari=None, sampai=None, jenis=None, limit=5000):
    """Helper: ambil kunjungan dengan filter. Dipakai oleh API JSON & ekspor.
    - q: kata kunci (No. KTP / nama tamu / staf / mahasantri / instansi)
    - status: 'aktif' / 'selesai'
    - tanggal: satu tanggal (YYYY-MM-DD) — kompatibilitas lama
    - dari / sampai: rentang tanggal (YYYY-MM-DD)
    - jenis: 'staf' / 'mahasantri' / 'umum'
    """
    sql = "SELECT * FROM kunjungan WHERE 1=1"
    params = []
    if q:
        sql += (" AND (no_ktp LIKE %s OR nama_tamu LIKE %s OR staf_nama LIKE %s"
                " OR nama_mahasantri LIKE %s OR instansi LIKE %s)")
        like = "%" + q + "%"
        params += [like, like, like, like, like]
    if status == "aktif":
        sql += " AND jam_checkout IS NULL"
    elif status == "selesai":
        sql += " AND jam_checkout IS NOT NULL"
    if jenis in ("staf", "mahasantri", "umum"):
        sql += " AND jenis = %s"
        params.append(jenis)
    if tanggal:
        sql += " AND DATE(jam_masuk)=%s"
        params.append(tanggal)
    if dari:
        sql += " AND DATE(jam_masuk) >= %s"
        params.append(dari)
    if sampai:
        sql += " AND DATE(jam_masuk) <= %s"
        params.append(sampai)
    sql += f" ORDER BY jam_masuk DESC LIMIT {int(limit)}"
    return query(sql, tuple(params), fetch="all")


def _filter_args():
    """Ambil parameter filter dari request (dipakai API & ekspor)."""
    return dict(
        q=request.args.get("q") or request.args.get("no_ktp"),
        status=request.args.get("status"),
        tanggal=request.args.get("tanggal"),
        dari=request.args.get("dari"),
        sampai=request.args.get("sampai"),
        jenis=request.args.get("jenis"),
    )


def _label_jenis(j):
    return {"staf": "Urusan Staf", "mahasantri": "Jenguk Mahasantri",
            "umum": "Tamu Umum"}.get(j, "Urusan Staf")


def _label_tujuan(r):
    """Teks 'tujuan' kunjungan tergantung jenis."""
    j = r.get("jenis") or "staf"
    if j == "mahasantri":
        nm = r.get("nama_mahasantri") or "-"
        hub = r.get("hubungan")
        return f"{nm}" + (f" ({hub})" if hub else "")
    if j == "umum":
        return r.get("instansi") or "-"
    return r.get("staf_nama") or "-"


@app.route("/api/kunjungan")
def api_kunjungan():
    """Daftar kunjungan dengan filter opsional."""
    rows = ambil_kunjungan(limit=500, **_filter_args())
    # Format tanggal & tambah label turunan
    for r in rows:
        r["jam_masuk"] = r["jam_masuk"].strftime("%Y-%m-%d %H:%M") if r["jam_masuk"] else None
        r["jam_checkout"] = r["jam_checkout"].strftime("%Y-%m-%d %H:%M") if r["jam_checkout"] else None
        r["jenis_label"] = _label_jenis(r.get("jenis"))
        r["tujuan"] = _label_tujuan(r)
    return jsonify(rows)


# =====================================================
# EKSPOR LAPORAN: EXCEL & PDF
# =====================================================
def _fmt_dt(v):
    return v.strftime("%d/%m/%Y %H:%M") if isinstance(v, datetime) else (v or "-")


def _label_klas(k):
    return "Lembaga" if k == "lembaga" else ("Pribadi" if k == "pribadi" else "-")


def _judul_filter(args):
    bits = []
    if args.get("tanggal"):
        bits.append(f"Tanggal {args['tanggal']}")
    if args.get("dari") or args.get("sampai"):
        d = args.get("dari") or "awal"
        s = args.get("sampai") or "akhir"
        bits.append(f"Periode {d} s/d {s}")
    if args.get("status") == "aktif":
        bits.append("Masih di dalam")
    elif args.get("status") == "selesai":
        bits.append("Sudah checkout")
    if args.get("q"):
        bits.append(f"Pencarian \"{args['q']}\"")
    return " · ".join(bits) if bits else "Semua Data"


@app.route("/export/excel")
def export_excel():
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

    args = _filter_args()
    rows = ambil_kunjungan(**args)

    wb = Workbook()
    ws = wb.active
    ws.title = "Riwayat Kunjungan"

    INK = "0B5394"
    TEAL = "00BCD4"
    thin = Side(style="thin", color="D7E4F0")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Judul
    ws.merge_cells("A1:I1")
    c = ws["A1"]
    c.value = "LAPORAN BUKU TAMU — PeTIK JOMBANG"
    c.font = Font(name="Arial", bold=True, size=14, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=INK)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 26

    ws.merge_cells("A2:I2")
    c = ws["A2"]
    c.value = f"Filter: {_judul_filter(args)}   |   Dicetak: {datetime.now().strftime('%d/%m/%Y %H:%M')}   |   Total: {len(rows)} tamu"
    c.font = Font(name="Arial", italic=True, size=9, color="5C7BA6")
    c.alignment = Alignment(horizontal="center")
    ws.row_dimensions[2].height = 18

    # Header tabel
    headers = ["No", "Nama Tamu", "No. KTP", "Jenis Kunjungan", "Tujuan / Ditemui",
               "Keperluan", "Jam Masuk", "Jam Checkout", "Keterangan"]
    hrow = 4
    for i, h in enumerate(headers, start=1):
        cell = ws.cell(row=hrow, column=i, value=h)
        cell.font = Font(name="Arial", bold=True, size=10, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=TEAL)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border

    # Isi data
    for idx, r in enumerate(rows, start=1):
        row_cells = [
            idx,
            r.get("nama_tamu") or "-",
            r.get("no_ktp") or "-",
            _label_jenis(r.get("jenis")),
            _label_tujuan(r),
            r.get("keperluan") or "-",
            _fmt_dt(r.get("jam_masuk")),
            _fmt_dt(r.get("jam_checkout")) if r.get("jam_checkout") else "Belum",
            r.get("keterangan") or "-",
        ]
        excel_row = hrow + idx
        for col, val in enumerate(row_cells, start=1):
            cell = ws.cell(row=excel_row, column=col, value=val)
            cell.font = Font(name="Arial", size=9)
            cell.border = border
            cell.alignment = Alignment(
                horizontal="center" if col in (1, 3, 7, 8) else "left",
                vertical="center", wrap_text=col in (6, 9),
            )
            if idx % 2 == 0:
                cell.fill = PatternFill("solid", fgColor="F6FAFD")

    widths = [5, 24, 20, 17, 24, 26, 18, 18, 22]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[chr(64 + i)].width = w
    ws.freeze_panes = "A5"

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    fname = f"Laporan-BukuTamu-{datetime.now().strftime('%Y%m%d-%H%M')}.xlsx"
    return send_file(
        buf, as_attachment=True, download_name=fname,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@app.route("/export/pdf")
def export_pdf():
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    )
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

    args = _filter_args()
    rows = ambil_kunjungan(**args)

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=landscape(A4),
        leftMargin=12 * mm, rightMargin=12 * mm,
        topMargin=12 * mm, bottomMargin=12 * mm,
    )
    styles = getSampleStyleSheet()
    INK = colors.HexColor("#0B5394")
    TEAL = colors.HexColor("#00BCD4")

    title_style = ParagraphStyle("t", parent=styles["Title"], textColor=INK, fontSize=16, spaceAfter=2)
    sub_style = ParagraphStyle("s", parent=styles["Normal"], textColor=colors.HexColor("#5C7BA6"), fontSize=8)
    cell_style = ParagraphStyle("c", parent=styles["Normal"], fontSize=7.5, leading=9)

    elems = [
        Paragraph("Laporan Buku Tamu — PeTIK Jombang", title_style),
        Paragraph(
            f"Filter: {_judul_filter(args)} &nbsp;|&nbsp; "
            f"Dicetak: {datetime.now().strftime('%d/%m/%Y %H:%M')} &nbsp;|&nbsp; "
            f"Total: {len(rows)} tamu", sub_style),
        Spacer(1, 6 * mm),
    ]

    headers = ["No", "Nama Tamu", "No. KTP", "Jenis", "Tujuan / Ditemui",
               "Keperluan", "Jam Masuk", "Checkout", "Keterangan"]
    data = [headers]
    for idx, r in enumerate(rows, start=1):
        data.append([
            str(idx),
            Paragraph(str(r.get("nama_tamu") or "-"), cell_style),
            str(r.get("no_ktp") or "-"),
            Paragraph(_label_jenis(r.get("jenis")), cell_style),
            Paragraph(_label_tujuan(r), cell_style),
            Paragraph(str(r.get("keperluan") or "-"), cell_style),
            _fmt_dt(r.get("jam_masuk")),
            _fmt_dt(r.get("jam_checkout")) if r.get("jam_checkout") else "Belum",
            Paragraph(str(r.get("keterangan") or "-"), cell_style),
        ])

    col_widths = [9*mm, 38*mm, 32*mm, 26*mm, 40*mm, 40*mm, 28*mm, 28*mm, 0]
    used = sum(w for w in col_widths if w)
    col_widths[-1] = max(28*mm, landscape(A4)[0] - 24*mm - used)

    table = Table(data, colWidths=col_widths, repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8),
        ("FONTSIZE", (0, 1), (-1, -1), 7.5),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("ALIGN", (2, 0), (2, -1), "CENTER"),
        ("ALIGN", (6, 0), (7, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D7E4F0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F6FAFD")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if not rows:
        data.append(["", "", "", "Tidak ada data untuk filter ini.", "", "", "", "", ""])
    table.setStyle(TableStyle(style))
    elems.append(table)

    doc.build(elems)
    buf.seek(0)
    fname = f"Laporan-BukuTamu-{datetime.now().strftime('%Y%m%d-%H%M')}.pdf"
    return send_file(buf, as_attachment=True, download_name=fname, mimetype="application/pdf")


# =====================================================
# API: DASHBOARD
# =====================================================
@app.route("/api/dashboard")
def api_dashboard():
    today = date.today().isoformat()

    # Total hari ini
    hari_ini = query(
        "SELECT COUNT(*) AS n FROM kunjungan WHERE DATE(jam_masuk)=%s", (today,), fetch="one"
    )["n"]

    # Sedang di dalam (belum checkout)
    aktif = query(
        "SELECT COUNT(*) AS n FROM kunjungan WHERE jam_checkout IS NULL", fetch="one"
    )["n"]

    # Total bulan ini
    bulan_ini = query(
        "SELECT COUNT(*) AS n FROM kunjungan WHERE YEAR(jam_masuk)=YEAR(CURDATE()) AND MONTH(jam_masuk)=MONTH(CURDATE())",
        fetch="one",
    )["n"]

    total = query("SELECT COUNT(*) AS n FROM kunjungan", fetch="one")["n"]

    # Per klasifikasi
    per_klas = query(
        "SELECT klasifikasi, COUNT(*) AS n FROM kunjungan GROUP BY klasifikasi", fetch="all"
    )

    # Per staf (bertemu siapa) — top 8
    per_staf = query(
        """SELECT COALESCE(staf_nama,'(Tidak dipilih)') AS nama, COUNT(*) AS n
           FROM kunjungan GROUP BY staf_nama ORDER BY n DESC LIMIT 8""",
        fetch="all",
    )

    # Tren 7 hari terakhir
    tren = query(
        """SELECT DATE(jam_masuk) AS tgl, COUNT(*) AS n
           FROM kunjungan
           WHERE jam_masuk >= DATE_SUB(CURDATE(), INTERVAL 6 DAY)
           GROUP BY DATE(jam_masuk) ORDER BY tgl""",
        fetch="all",
    )
    for t in tren:
        t["tgl"] = t["tgl"].isoformat()

    # Tren 6 bulan terakhir
    bulanan = query(
        """SELECT DATE_FORMAT(jam_masuk,'%Y-%m') AS bln, COUNT(*) AS n
           FROM kunjungan
           WHERE jam_masuk >= DATE_SUB(CURDATE(), INTERVAL 5 MONTH)
           GROUP BY DATE_FORMAT(jam_masuk,'%Y-%m') ORDER BY bln""",
        fetch="all",
    )

    # Jam tersibuk (distribusi per jam 0-23)
    per_jam = query(
        """SELECT HOUR(jam_masuk) AS jam, COUNT(*) AS n
           FROM kunjungan GROUP BY HOUR(jam_masuk)""",
        fetch="all",
    )
    jam_map = {int(r["jam"]): r["n"] for r in per_jam}
    # hanya jam operasional umum 6..20 agar grafik ringkas
    jam_sibuk = [{"jam": h, "n": jam_map.get(h, 0)} for h in range(6, 21)]

    # Hari tersibuk (1=Minggu ... 7=Sabtu di MySQL DAYOFWEEK)
    per_hari = query(
        """SELECT DAYOFWEEK(jam_masuk) AS dow, COUNT(*) AS n
           FROM kunjungan GROUP BY DAYOFWEEK(jam_masuk)""",
        fetch="all",
    )
    hari_map = {int(r["dow"]): r["n"] for r in per_hari}
    nama_hari = ["Min", "Sen", "Sel", "Rab", "Kam", "Jum", "Sab"]
    hari_sibuk = [{"hari": nama_hari[i], "n": hari_map.get(i + 1, 0)} for i in range(7)]

    # Rata-rata durasi kunjungan (menit) untuk yang sudah checkout
    durasi_row = query(
        """SELECT AVG(TIMESTAMPDIFF(MINUTE, jam_masuk, jam_checkout)) AS rata
           FROM kunjungan WHERE jam_checkout IS NOT NULL""",
        fetch="one",
    )
    rata_durasi = int(durasi_row["rata"]) if durasi_row and durasi_row["rata"] else 0

    # Per jenis kunjungan
    per_jenis = query(
        "SELECT jenis, COUNT(*) AS n FROM kunjungan GROUP BY jenis",
        fetch="all",
    )

    return jsonify({
        "hari_ini": hari_ini,
        "aktif": aktif,
        "bulan_ini": bulan_ini,
        "total": total,
        "per_klasifikasi": per_klas,
        "per_staf": per_staf,
        "per_jenis": per_jenis,
        "tren_harian": tren,
        "tren_bulanan": bulanan,
        "jam_sibuk": jam_sibuk,
        "hari_sibuk": hari_sibuk,
        "rata_durasi": rata_durasi,
    })


# =====================================================
# API: STAF
# =====================================================
@app.route("/api/staf", methods=["GET"])
def api_staf_list():
    rows = query("SELECT * FROM staf ORDER BY aktif DESC, nama", fetch="all")
    return jsonify(rows)


@app.route("/api/staf", methods=["POST"])
def api_staf_tambah():
    data = request.json or {}
    nama = (data.get("nama") or "").strip()
    jabatan = (data.get("jabatan") or "").strip()
    if not nama:
        return jsonify({"ok": False, "pesan": "Nama staf wajib diisi."}), 400
    new_id = query("INSERT INTO staf (nama, jabatan) VALUES (%s,%s)", (nama, jabatan))
    return jsonify({"ok": True, "id": new_id})


@app.route("/api/staf/<int:staf_id>", methods=["PUT"])
def api_staf_edit(staf_id):
    data = request.json or {}
    nama = (data.get("nama") or "").strip()
    jabatan = (data.get("jabatan") or "").strip()
    aktif = 1 if data.get("aktif", True) else 0
    query("UPDATE staf SET nama=%s, jabatan=%s, aktif=%s WHERE id=%s",
          (nama, jabatan, aktif, staf_id))
    return jsonify({"ok": True})


@app.route("/api/staf/<int:staf_id>", methods=["DELETE"])
def api_staf_hapus(staf_id):
    # Nonaktifkan saja agar riwayat tetap aman (staf_nama sudah tersalin di kunjungan)
    query("UPDATE staf SET aktif=0 WHERE id=%s", (staf_id,))
    return jsonify({"ok": True})


# Serve foto
@app.route("/foto/<path:filename>")
def foto(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


# =====================================================
# API: BACKUP DATABASE (manual dari aplikasi)
# =====================================================
@app.route("/api/backup", methods=["POST"])
def api_backup():
    """Jalankan backup database secara manual dari tombol di aplikasi."""
    try:
        import backup as backup_mod
        hasil = backup_mod.buat_backup()
        if hasil:
            backup_mod.bersihkan_lama()
            return jsonify({"ok": True, "pesan": "Backup berhasil dibuat.",
                            "file": os.path.basename(hasil)})
        return jsonify({"ok": False,
                        "pesan": "Backup gagal. Pastikan mysqldump (XAMPP) tersedia."}), 500
    except Exception as e:
        return jsonify({"ok": False, "pesan": f"Backup gagal: {e}"}), 500


@app.route("/api/backup/list")
def api_backup_list():
    """Daftar file backup yang tersimpan."""
    import glob
    files = sorted(glob.glob(os.path.join("backups", "bukutamu_*.sql")), reverse=True)
    hasil = []
    for f in files[:20]:
        hasil.append({
            "nama": os.path.basename(f),
            "ukuran_kb": round(os.path.getsize(f) / 1024, 1),
            "waktu": datetime.fromtimestamp(os.path.getmtime(f)).strftime("%d/%m/%Y %H:%M"),
        })
    return jsonify(hasil)


if __name__ == "__main__":
    print("=" * 50)
    print("  Buku Tamu Digital PeTIK")
    print(f"  Buka di browser: http://localhost:{APP_PORT}")
    print("=" * 50)
    app.run(debug=True, host="0.0.0.0", port=APP_PORT)
